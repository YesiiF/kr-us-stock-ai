"""KIS dedup SQLite WAL (5-second window).

Implements the Knight-Capital-avoidance pattern from `R03-SR-A7` /
`R04-BI-A4`:

    1. Before a broker call, compute the deterministic key:
       `sha256(broker|workflow_id|task_id|attempt)[:16]`.
    2. Insert the key into `dedup.sqlite` (WAL mode) within a 5-second window.
       - If insert succeeds: caller proceeds with broker call.
       - If a row already exists with a recent timestamp:
         * If `response_json` is NOT NULL: return cached response.
         * If `response_json` IS NULL: process died before recording response;
           raise `InFlightUnknownError` -> HITL escalation. Automatic retry
           forbidden.
    3. After the broker call returns, save the response into the same row.

The 5-second window is intentionally narrow; longer windows risk masking
genuine retries. Callers requiring longer dedup must use higher-level
idempotency at the workflow layer.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import time
from pathlib import Path
from typing import Any

from engine._errors import DedupError, InFlightUnknownError

DEDUP_WINDOW_SECONDS = 5.0
"""Window during which a duplicate key is considered a redundant retry."""


def compute_dedup_key(
    broker: str,
    workflow_id: str,
    task_id: str,
    attempt: int,
) -> str:
    """Return the 16-character deterministic dedup key.

    The key is `sha256(broker|workflow_id|task_id|attempt)[:16]`. It is
    deterministic across processes / hosts so that a retry from a different
    process maps to the same row.

    Args:
        broker: Broker identifier (kis, alpaca, ibkr, kiwoom, ls).
        workflow_id: Workflow instance identifier.
        task_id: Task identifier within the workflow.
        attempt: Retry attempt counter (1-based).

    Returns:
        16-character hexadecimal dedup key.
    """
    raw = f"{broker}|{workflow_id}|{task_id}|{attempt}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class DedupManager:
    """SQLite-backed idempotency layer for broker order placement.

    Args:
        db_path: Path to dedup.sqlite. Will be created if missing.
        window_seconds: Dedup window (default 5s, override mostly for testing).
    """

    _SCHEMA = """
    CREATE TABLE IF NOT EXISTS dedup (
        key TEXT PRIMARY KEY,
        created_at REAL NOT NULL,
        response_json TEXT,
        broker TEXT,
        workflow_id TEXT,
        task_id TEXT,
        attempt INTEGER
    );
    CREATE INDEX IF NOT EXISTS idx_created_at ON dedup(created_at);
    """

    def __init__(
        self,
        db_path: Path,
        *,
        window_seconds: float = DEDUP_WINDOW_SECONDS,
    ) -> None:
        self.db_path = db_path
        self.window_seconds = window_seconds
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = self._open()
        self._initialize()

    def _open(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.db_path,
            isolation_level=None,  # autocommit; we manage transactions
            check_same_thread=False,
        )
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = FULL;")  # trading SOT: safety > speed
        conn.execute("PRAGMA busy_timeout = 5000;")
        return conn

    def _initialize(self) -> None:
        with self._conn:
            self._conn.executescript(self._SCHEMA)

    # ------------------------------------------------------------------ API

    def check_and_record(
        self,
        *,
        broker: str,
        workflow_id: str,
        task_id: str,
        attempt: int = 1,
    ) -> tuple[bool, dict[str, Any] | None]:
        """Atomically check whether the call is fresh and record the attempt.

        Returns:
            A tuple ``(is_new, cached_response)``:
                - ``is_new=True``: The caller MUST proceed with the broker call
                  and then invoke `save_response`. ``cached_response`` is None.
                - ``is_new=False, cached_response is dict``: A previous call
                  with this key succeeded within the window; return the cached
                  response without re-calling the broker.

        Raises:
            InFlightUnknownError: When a row exists within the window but
                ``response_json`` is NULL (in-flight call whose process died
                before recording the response). The caller MUST NOT retry
                automatically; HITL escalation is mandatory.
        """
        key = compute_dedup_key(broker, workflow_id, task_id, attempt)
        now = time.time()
        cutoff = now - self.window_seconds

        with self._conn:
            row = self._conn.execute(
                "SELECT response_json, created_at FROM dedup "
                "WHERE key = ? AND created_at > ?",
                (key, cutoff),
            ).fetchone()

            if row is None:
                # No row within window; either no prior row at all, or a stale
                # row from outside the window. `INSERT OR REPLACE` handles both
                # cases atomically without a separate DELETE.
                self._conn.execute(
                    "INSERT OR REPLACE INTO dedup "
                    "(key, created_at, response_json, "
                    "broker, workflow_id, task_id, attempt) "
                    "VALUES (?, ?, NULL, ?, ?, ?, ?)",
                    (key, now, broker, workflow_id, task_id, attempt),
                )
                return (True, None)

            response_json, _created = row
            if response_json is None:
                raise InFlightUnknownError(key, broker)
            try:
                cached = json.loads(response_json)
            except json.JSONDecodeError as e:
                raise DedupError(
                    f"Corrupt dedup row for {key}: {e}",
                    context={"key": key, "broker": broker},
                ) from e
            return (False, cached)

    def save_response(
        self,
        *,
        broker: str,
        workflow_id: str,
        task_id: str,
        attempt: int = 1,
        response: dict[str, Any],
    ) -> None:
        """Persist the broker response into the dedup row.

        Must be called after a successful broker invocation that was preceded
        by `check_and_record` returning `(True, None)`.

        Raises:
            DedupError: If no row exists for the key (caller violated protocol).
        """
        key = compute_dedup_key(broker, workflow_id, task_id, attempt)
        payload = json.dumps(response, ensure_ascii=False, sort_keys=True)
        with self._conn:
            cur = self._conn.execute(
                "UPDATE dedup SET response_json = ? WHERE key = ? AND response_json IS NULL",
                (payload, key),
            )
            if cur.rowcount == 0:
                raise DedupError(
                    f"save_response called for unknown / already-set key {key}",
                    context={"key": key, "broker": broker},
                )

    def get_response(
        self,
        *,
        broker: str,
        workflow_id: str,
        task_id: str,
        attempt: int = 1,
    ) -> dict[str, Any] | None:
        """Return the cached response for a key, or None if absent."""
        key = compute_dedup_key(broker, workflow_id, task_id, attempt)
        with self._conn:
            row = self._conn.execute(
                "SELECT response_json FROM dedup WHERE key = ?",
                (key,),
            ).fetchone()
        if row is None or row[0] is None:
            return None
        return json.loads(row[0])  # type: ignore[no-any-return]

    def purge_older_than(self, *, age_seconds: float) -> int:
        """Delete rows older than ``age_seconds``; return rows deleted.

        Used by periodic maintenance jobs. The window check itself does NOT
        depend on this (it uses created_at directly), so purging is purely
        for disk hygiene.
        """
        cutoff = time.time() - age_seconds
        with self._conn:
            cur = self._conn.execute(
                "DELETE FROM dedup WHERE created_at <= ?",
                (cutoff,),
            )
            return int(cur.rowcount)

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        self._conn.close()

    def __enter__(self) -> DedupManager:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
