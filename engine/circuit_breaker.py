"""Per-broker / per-API circuit breaker.

Reads broker call outcomes from `.workflow/metrics.sqlite` (populated by
the `broker_circuit_breaker.py` hook) and decides whether the circuit is
``CLOSED`` (normal), ``OPEN`` (block calls), or ``HALF_OPEN`` (probe).

Thresholds (per workflow.md §7.2 / ADR-008):
    - Consecutive failures ≥ 3, OR
    - error_rate over the last 5 minutes > 30%

Transitions:
    - CLOSED → OPEN when either threshold is breached.
    - OPEN → HALF_OPEN after ``open_seconds`` (default 1800 = 30 min).
    - HALF_OPEN → CLOSED after a successful probe call.
    - HALF_OPEN → OPEN on a failed probe call.

This module is **read-mostly** on `broker_calls`; it does not insert
broker outcomes (that's the hook's job). It DOES write its current
state into `circuit_state` (a small SQLite table that survives restarts).
"""

from __future__ import annotations

import sqlite3
import time
from enum import StrEnum
from pathlib import Path

from engine._errors import EngineError


class CircuitState(StrEnum):
    """Three-state circuit breaker."""

    CLOSED = "CLOSED"
    HALF_OPEN = "HALF_OPEN"
    OPEN = "OPEN"


_DEFAULT_CONSECUTIVE_FAILURE_THRESHOLD = 3
_DEFAULT_ERROR_RATE_THRESHOLD = 0.30
_DEFAULT_ERROR_RATE_WINDOW_SECONDS = 300.0  # 5 minutes
_DEFAULT_OPEN_SECONDS = 1800.0  # 30 minutes


class CircuitBreaker:
    """Per-broker circuit breaker.

    Args:
        metrics_db: Path to `.workflow/metrics.sqlite`. The
            `broker_circuit_breaker.py` hook MUST have created the
            `broker_calls` table; this class creates `circuit_state`.
        broker: Broker identifier.
        consecutive_failure_threshold: Threshold for consecutive failures.
        error_rate_threshold: Threshold for windowed error rate (0.0-1.0).
        error_rate_window_seconds: Rolling window for the rate threshold.
        open_seconds: How long to stay OPEN before HALF_OPEN.
    """

    _SCHEMA = """
    CREATE TABLE IF NOT EXISTS circuit_state (
        broker TEXT PRIMARY KEY,
        state TEXT NOT NULL,
        transitioned_at REAL NOT NULL,
        reason TEXT
    );
    """

    def __init__(
        self,
        metrics_db: Path,
        *,
        broker: str,
        consecutive_failure_threshold: int = _DEFAULT_CONSECUTIVE_FAILURE_THRESHOLD,
        error_rate_threshold: float = _DEFAULT_ERROR_RATE_THRESHOLD,
        error_rate_window_seconds: float = _DEFAULT_ERROR_RATE_WINDOW_SECONDS,
        open_seconds: float = _DEFAULT_OPEN_SECONDS,
    ) -> None:
        if not 0.0 <= error_rate_threshold <= 1.0:
            raise EngineError(
                "error_rate_threshold must be in 0..1",
                context={"value": error_rate_threshold},
            )
        if consecutive_failure_threshold < 1:
            raise EngineError(
                "consecutive_failure_threshold must be >= 1",
                context={"value": consecutive_failure_threshold},
            )
        self.metrics_db = metrics_db
        self.broker = broker
        self.consecutive_failure_threshold = consecutive_failure_threshold
        self.error_rate_threshold = error_rate_threshold
        self.error_rate_window_seconds = error_rate_window_seconds
        self.open_seconds = open_seconds

        self.metrics_db.parent.mkdir(parents=True, exist_ok=True)
        self._conn = self._open()
        self._initialize()

    def _open(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            str(self.metrics_db),
            isolation_level=None,
            check_same_thread=False,
        )
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 2000;")
        return conn

    def _initialize(self) -> None:
        with self._conn:
            self._conn.executescript(self._SCHEMA)

    # ----------------------------------------------------------------- Helpers

    def _read_state_row(self) -> tuple[CircuitState, float, str | None] | None:
        row = self._conn.execute(
            "SELECT state, transitioned_at, reason FROM circuit_state WHERE broker = ?",
            (self.broker,),
        ).fetchone()
        if row is None:
            return None
        state = CircuitState(row[0])
        return (state, float(row[1]), row[2])

    def _write_state(self, state: CircuitState, *, reason: str | None) -> None:
        with self._conn:
            self._conn.execute(
                "INSERT OR REPLACE INTO circuit_state "
                "(broker, state, transitioned_at, reason) VALUES (?, ?, ?, ?)",
                (self.broker, state.value, time.time(), reason),
            )

    def _consecutive_failures(self) -> int:
        """Return the streak of trailing failures (most recent call backwards)."""
        try:
            cur = self._conn.execute(
                "SELECT failed FROM broker_calls WHERE broker = ? "
                "ORDER BY ts DESC LIMIT 100",
                (self.broker,),
            )
        except sqlite3.OperationalError:
            return 0
        streak = 0
        for (failed,) in cur:
            if failed:
                streak += 1
            else:
                break
        return streak

    def _error_rate_5m(self) -> float | None:
        """Return failure rate in the rolling window, or None if too few calls."""
        cutoff = time.time() - self.error_rate_window_seconds
        try:
            row = self._conn.execute(
                "SELECT COUNT(*), SUM(failed) FROM broker_calls "
                "WHERE broker = ? AND ts >= ?",
                (self.broker, cutoff),
            ).fetchone()
        except sqlite3.OperationalError:
            return None
        if not row:
            return None
        total, failures = row
        total = int(total or 0)
        failures = int(failures or 0)
        # Require at least 3 calls in the window before the rate matters.
        if total < 3:
            return None
        return failures / total

    # ------------------------------------------------------------------ Public

    def current_state(self) -> CircuitState:
        """Return the persisted state, transitioning OPEN→HALF_OPEN if due."""
        row = self._read_state_row()
        if row is None:
            self._write_state(CircuitState.CLOSED, reason="initial")
            return CircuitState.CLOSED

        state, transitioned_at, _reason = row
        if (
            state is CircuitState.OPEN
            and time.time() - transitioned_at >= self.open_seconds
        ):
            self._write_state(
                CircuitState.HALF_OPEN, reason="open_window_elapsed"
            )
            return CircuitState.HALF_OPEN
        return state

    def should_allow_call(self) -> bool:
        """Return True if a fresh broker call may proceed."""
        return self.current_state() is not CircuitState.OPEN

    def evaluate_thresholds(self) -> tuple[CircuitState, str | None]:
        """Decide CLOSED→OPEN based on metrics; persist if changed.

        Returns the (possibly new) state and a human-readable reason
        string when a transition happened.
        """
        state = self.current_state()
        if state is CircuitState.OPEN:
            return (CircuitState.OPEN, None)

        streak = self._consecutive_failures()
        if streak >= self.consecutive_failure_threshold:
            reason = f"consecutive_failures={streak}>=threshold"
            self._write_state(CircuitState.OPEN, reason=reason)
            return (CircuitState.OPEN, reason)

        rate = self._error_rate_5m()
        if rate is not None and rate > self.error_rate_threshold:
            reason = f"error_rate_5m={rate:.2f}>{self.error_rate_threshold:.2f}"
            self._write_state(CircuitState.OPEN, reason=reason)
            return (CircuitState.OPEN, reason)

        return (state, None)

    def record_probe(self, *, succeeded: bool) -> CircuitState:
        """Update state after a HALF_OPEN probe call. No-op in other states."""
        state = self.current_state()
        if state is not CircuitState.HALF_OPEN:
            return state
        if succeeded:
            self._write_state(CircuitState.CLOSED, reason="probe_succeeded")
            return CircuitState.CLOSED
        self._write_state(CircuitState.OPEN, reason="probe_failed")
        return CircuitState.OPEN

    def force(self, state: CircuitState, *, reason: str) -> None:
        """Override state explicitly (used by operators / kill switch)."""
        self._write_state(state, reason=reason)

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> CircuitBreaker:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()
