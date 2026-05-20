"""Append-only JSONL decision journal.

The journal is written by many agents (any subagent may append, the
orchestrator commits state transitions, hooks emit events).

Atomicity guarantees:
    - In-process multi-thread safety is provided by a per-instance ``RLock``.
      This is required on Windows where ``O_APPEND`` semantics are weaker
      than POSIX and concurrent writes from the same process can interleave.
    - Cross-process append is guaranteed only on POSIX via ``O_APPEND`` for
      lines below PIPE_BUF (typically 4096 bytes). For multi-process
      Windows scenarios, callers should serialize externally.

Each event line is a single JSON object plus newline. Schema (minimum)::

    {
        "ts": "2026-05-19T15:30:00.123456+00:00",
        "event": "order_placed",
        "workflow_id": "kr-us-eod-2026q2",
        "task_id": "order-router-kr",
        "agent": "kr-order-router",
        ...
    }

Files rotate daily by UTC date: `journal/YYYY-MM-DD.jsonl`.
"""

from __future__ import annotations

import json
import os
import threading
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

from engine._errors import JournalError

MAX_ATOMIC_BYTES = 4096
"""POSIX guarantees writes <= PIPE_BUF (typically 4096) are atomic.

We refuse lines exceeding this to preserve append-atomicity invariant.
Callers must externalize large blobs to `outputs/` and reference by path.
"""


class Journal:
    """Append-only JSONL writer with date-rotated files.

    Args:
        directory: Directory to write `YYYY-MM-DD.jsonl` files into.
        max_line_bytes: Hard cap on the serialized line size (default 4096).
    """

    def __init__(
        self,
        directory: Path,
        *,
        max_line_bytes: int = MAX_ATOMIC_BYTES,
    ) -> None:
        self.directory = directory
        self.max_line_bytes = max_line_bytes
        self.directory.mkdir(parents=True, exist_ok=True)
        # In-process serialization: protects multi-thread append on Windows
        # where O_APPEND atomicity is weaker than POSIX.
        self._lock = threading.RLock()

    # ------------------------------------------------------------------ API

    def append(self, event: dict[str, Any]) -> None:
        """Append a single event to today's journal file.

        Automatically stamps `ts` (UTC ISO 8601) if absent.

        Args:
            event: A JSON-serializable dict.

        Raises:
            JournalError: If the serialized line exceeds ``max_line_bytes``
                or the event is not JSON-serializable.
        """
        payload = dict(event)
        payload.setdefault("ts", datetime.now(UTC).isoformat())

        try:
            line = json.dumps(payload, ensure_ascii=False, sort_keys=True)
        except (TypeError, ValueError) as e:
            raise JournalError(
                f"Event not JSON-serializable: {e}",
                context={"event_keys": list(payload.keys())},
            ) from e

        encoded = (line + "\n").encode("utf-8")
        if len(encoded) > self.max_line_bytes:
            raise JournalError(
                f"Event line {len(encoded)}B exceeds atomic-write limit "
                f"{self.max_line_bytes}B; externalize large fields to outputs/",
                context={"event_keys": list(payload.keys()), "size": len(encoded)},
            )

        target = self._path_for(payload["ts"])
        # In-process lock guards multi-thread interleaving. Cross-process
        # atomicity relies on O_APPEND (POSIX) for short writes; Windows
        # cross-process callers should serialize externally.
        with self._lock, target.open("ab") as f:
            f.write(encoded)
            f.flush()
            os.fsync(f.fileno())

    def read_day(self, day: date) -> list[dict[str, Any]]:
        """Read all events recorded on the given UTC date."""
        path = self.directory / f"{day.isoformat()}.jsonl"
        if not path.exists():
            return []
        events: list[dict[str, Any]] = []
        with path.open("r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                events.append(json.loads(line))
        return events

    def path_for_day(self, day: date) -> Path:
        """Return the journal file path for the given UTC date."""
        return self.directory / f"{day.isoformat()}.jsonl"

    # -------------------------------------------------------------- Internals

    def _path_for(self, iso_ts: str) -> Path:
        """Resolve the file path corresponding to an ISO timestamp."""
        try:
            day = datetime.fromisoformat(iso_ts).date()
        except ValueError:
            day = datetime.now(UTC).date()
        return self.directory / f"{day.isoformat()}.jsonl"
