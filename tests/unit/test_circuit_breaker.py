"""Tests for engine.circuit_breaker."""

from __future__ import annotations

import sqlite3
import time
from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.circuit_breaker import CircuitBreaker, CircuitState


def _ensure_broker_calls_table(db_path: Path) -> None:
    conn = sqlite3.connect(str(db_path), isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS broker_calls (
                ts REAL NOT NULL,
                broker TEXT NOT NULL,
                failed INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_broker_calls_ts ON broker_calls(ts);
            """
        )
    finally:
        conn.close()


def _record_calls(db_path: Path, broker: str, outcomes: list[bool]) -> None:
    conn = sqlite3.connect(str(db_path), isolation_level=None)
    try:
        now = time.time()
        # Insert in chronological order; older first.
        for i, failed in enumerate(outcomes):
            conn.execute(
                "INSERT INTO broker_calls (ts, broker, failed) VALUES (?, ?, ?)",
                (now - (len(outcomes) - 1 - i) * 0.001, broker, 1 if failed else 0),
            )
    finally:
        conn.close()


def test_initial_state_is_closed(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(db, broker="kis") as cb:
        assert cb.current_state() is CircuitState.CLOSED
        assert cb.should_allow_call() is True


def test_threshold_consecutive_failures_opens(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    _record_calls(db, "kis", [True, True, True])
    with CircuitBreaker(db, broker="kis") as cb:
        state, reason = cb.evaluate_thresholds()
        assert state is CircuitState.OPEN
        assert reason is not None
        assert "consecutive_failures" in reason
        assert cb.should_allow_call() is False


def test_threshold_error_rate_opens(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    # 6 failures + 4 successes = 60% > 30% threshold.
    _record_calls(db, "kis", [True] * 6 + [False] * 4)
    with CircuitBreaker(db, broker="kis") as cb:
        # evaluate_thresholds checks consecutive failures first; with the
        # success calls trailing, consecutive_failures = 0. Rate kicks in.
        state, reason = cb.evaluate_thresholds()
        assert state is CircuitState.OPEN
        assert reason is not None
        assert "error_rate" in reason


def test_consecutive_failure_counter_resets_on_success(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    # 2 failures buried by many successes: streak resets AND rate is under
    # the 30% threshold (2/12 ≈ 16.7%).
    _record_calls(db, "kis", [True, True] + [False] * 10)
    with CircuitBreaker(db, broker="kis") as cb:
        state, _reason = cb.evaluate_thresholds()
        assert state is CircuitState.CLOSED


def test_error_rate_requires_minimum_calls(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    # Only 2 calls (both failed) -> below the minimum 3 in window.
    _record_calls(db, "kis", [True, True])
    with CircuitBreaker(db, broker="kis") as cb:
        # Rate check is skipped; consecutive_failures=2 < 3 threshold.
        state, _reason = cb.evaluate_thresholds()
        assert state is CircuitState.CLOSED


def test_open_transitions_to_half_open_after_window(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(
        db,
        broker="kis",
        open_seconds=0.05,
    ) as cb:
        cb.force(CircuitState.OPEN, reason="test")
        time.sleep(0.1)
        assert cb.current_state() is CircuitState.HALF_OPEN


def test_probe_success_closes_half_open(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(db, broker="kis") as cb:
        cb.force(CircuitState.HALF_OPEN, reason="test")
        next_state = cb.record_probe(succeeded=True)
        assert next_state is CircuitState.CLOSED


def test_probe_failure_reopens_half_open(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(db, broker="kis") as cb:
        cb.force(CircuitState.HALF_OPEN, reason="test")
        next_state = cb.record_probe(succeeded=False)
        assert next_state is CircuitState.OPEN


def test_probe_in_closed_is_noop(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(db, broker="kis") as cb:
        assert cb.current_state() is CircuitState.CLOSED
        result = cb.record_probe(succeeded=True)
        # No transition out of CLOSED on a probe.
        assert result is CircuitState.CLOSED


def test_force_explicit_state(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with CircuitBreaker(db, broker="kis") as cb:
        cb.force(CircuitState.OPEN, reason="kill-switch")
        assert cb.current_state() is CircuitState.OPEN
        assert cb.should_allow_call() is False


def test_invalid_thresholds_raise(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    with pytest.raises(EngineError, match="error_rate_threshold"):
        CircuitBreaker(db, broker="kis", error_rate_threshold=1.5)
    with pytest.raises(EngineError, match="consecutive"):
        CircuitBreaker(db, broker="kis", consecutive_failure_threshold=0)


def test_broker_isolation(tmp_path: Path) -> None:
    """Opening KIS does not open Alpaca."""
    db = tmp_path / "metrics.sqlite"
    _ensure_broker_calls_table(db)
    _record_calls(db, "kis", [True, True, True])
    with (
        CircuitBreaker(db, broker="kis") as cb_kis,
        CircuitBreaker(db, broker="alpaca") as cb_alp,
    ):
        cb_kis.evaluate_thresholds()
        cb_alp.evaluate_thresholds()
        assert cb_kis.current_state() is CircuitState.OPEN
        assert cb_alp.current_state() is CircuitState.CLOSED
