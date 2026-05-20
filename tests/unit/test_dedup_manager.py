"""Tests for engine.dedup_manager.DedupManager."""

from __future__ import annotations

import time
from pathlib import Path

import pytest

from engine._errors import DedupError, InFlightUnknownError
from engine.dedup_manager import (
    DEDUP_WINDOW_SECONDS,
    DedupManager,
    compute_dedup_key,
)


def test_compute_dedup_key_is_deterministic() -> None:
    k1 = compute_dedup_key("kis", "wf-1", "task-1", 1)
    k2 = compute_dedup_key("kis", "wf-1", "task-1", 1)
    assert k1 == k2
    assert len(k1) == 16


def test_compute_dedup_key_differs_by_attempt() -> None:
    k1 = compute_dedup_key("kis", "wf-1", "task-1", 1)
    k2 = compute_dedup_key("kis", "wf-1", "task-1", 2)
    assert k1 != k2


def test_compute_dedup_key_differs_by_broker() -> None:
    k_kis = compute_dedup_key("kis", "wf-1", "task-1", 1)
    k_alp = compute_dedup_key("alpaca", "wf-1", "task-1", 1)
    assert k_kis != k_alp


def test_check_and_record_returns_new_on_first_call(workflow_dir: Path) -> None:
    with DedupManager(workflow_dir / "dedup.sqlite") as d:
        is_new, cached = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new is True
        assert cached is None


def test_check_and_record_returns_cached_on_repeat_after_save(
    workflow_dir: Path,
) -> None:
    with DedupManager(workflow_dir / "dedup.sqlite") as d:
        # First call: fresh.
        is_new1, _ = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new1 is True
        d.save_response(
            broker="kis",
            workflow_id="wf-1",
            task_id="task-1",
            response={"order_id": "abc", "fill_price": 50000},
        )
        # Second call (within window): returns cached.
        is_new2, cached = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new2 is False
        assert cached == {"order_id": "abc", "fill_price": 50000}


def test_check_and_record_raises_inflightunknown_when_response_null(
    workflow_dir: Path,
) -> None:
    """Knight Capital avoidance: NULL response within window -> HITL escalation."""
    with DedupManager(workflow_dir / "dedup.sqlite") as d:
        # First call records the row with NULL response (simulates process death).
        is_new, _ = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new is True
        # save_response intentionally NOT called.
        # Second call within window: NULL response -> raise.
        with pytest.raises(InFlightUnknownError) as excinfo:
            d.check_and_record(broker="kis", workflow_id="wf-1", task_id="task-1")
        assert excinfo.value.broker == "kis"
        assert len(excinfo.value.dedup_key) == 16


def test_check_and_record_outside_window_is_fresh(workflow_dir: Path) -> None:
    """After the window elapses, the same key is considered fresh again."""
    with DedupManager(
        workflow_dir / "dedup.sqlite", window_seconds=0.1
    ) as d:
        is_new1, _ = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new1 is True
        time.sleep(0.15)  # Exit window.
        # Outside window: previous row exists but is no longer considered.
        is_new2, _ = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new2 is True


def test_save_response_fails_for_unknown_key(workflow_dir: Path) -> None:
    with DedupManager(workflow_dir / "dedup.sqlite") as d, pytest.raises(DedupError):
        d.save_response(
            broker="kis",
            workflow_id="wf-1",
            task_id="task-1",
            response={"order_id": "abc"},
        )


def test_save_response_fails_when_already_set(workflow_dir: Path) -> None:
    """save_response is idempotent-safe: cannot overwrite a recorded response."""
    with DedupManager(workflow_dir / "dedup.sqlite") as d:
        d.check_and_record(broker="kis", workflow_id="wf-1", task_id="task-1")
        d.save_response(
            broker="kis",
            workflow_id="wf-1",
            task_id="task-1",
            response={"order_id": "first"},
        )
        with pytest.raises(DedupError):
            d.save_response(
                broker="kis",
                workflow_id="wf-1",
                task_id="task-1",
                response={"order_id": "second"},
            )


def test_get_response_returns_none_for_unknown(workflow_dir: Path) -> None:
    with DedupManager(workflow_dir / "dedup.sqlite") as d:
        assert (
            d.get_response(broker="kis", workflow_id="wf-x", task_id="task-x")
            is None
        )


def test_purge_older_than_removes_old_rows(workflow_dir: Path) -> None:
    with DedupManager(
        workflow_dir / "dedup.sqlite", window_seconds=0.05
    ) as d:
        d.check_and_record(broker="kis", workflow_id="wf-1", task_id="task-1")
        d.save_response(
            broker="kis",
            workflow_id="wf-1",
            task_id="task-1",
            response={"ok": True},
        )
        time.sleep(0.1)
        removed = d.purge_older_than(age_seconds=0.05)
        assert removed == 1
        # After purge, the key is fresh again.
        is_new, _ = d.check_and_record(
            broker="kis", workflow_id="wf-1", task_id="task-1"
        )
        assert is_new is True


def test_default_window_seconds_is_five(workflow_dir: Path) -> None:
    assert DEDUP_WINDOW_SECONDS == 5.0
    d = DedupManager(workflow_dir / "dedup.sqlite")
    try:
        assert d.window_seconds == 5.0
    finally:
        d.close()
