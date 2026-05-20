"""Tests for engine.saga."""

from __future__ import annotations

import pytest

from engine._errors import EngineError, SagaCompensationError
from engine.saga import Saga


def test_all_forward_succeed_returns_completed_outcomes() -> None:
    log: list[str] = []
    saga = Saga()
    saga.add(
        name="a",
        forward=lambda: log.append("fa"),
        compensation=lambda: log.append("ca"),
    )
    saga.add(
        name="b",
        forward=lambda: log.append("fb"),
        compensation=lambda: log.append("cb"),
    )
    outcomes = saga.execute()
    assert [o.status for o in outcomes] == ["completed", "completed"]
    assert log == ["fa", "fb"]


def test_forward_failure_compensates_in_reverse() -> None:
    log: list[str] = []

    def bad_forward() -> None:
        log.append("fb-fail")
        raise RuntimeError("boom")

    saga = Saga()
    saga.add(
        name="a",
        forward=lambda: log.append("fa"),
        compensation=lambda: log.append("ca"),
    )
    saga.add(
        name="b",
        forward=bad_forward,
        compensation=lambda: log.append("cb"),
    )
    saga.add(
        name="c",
        forward=lambda: log.append("fc"),
        compensation=lambda: log.append("cc"),
    )

    with pytest.raises(EngineError) as excinfo:
        saga.execute()

    # Forward: a then b (b fails). Compensation: a (reverse of completed).
    assert log == ["fa", "fb-fail", "ca"]
    statuses = {o.name: o.status for o in saga.outcomes}
    assert statuses["a"] == "compensated"
    assert statuses["b"] == "failed-forward"
    assert statuses["c"] == "skipped"
    # Original RuntimeError is preserved in cause chain.
    assert isinstance(excinfo.value.__cause__, RuntimeError)


def test_engine_error_in_forward_is_reraised_directly() -> None:
    saga = Saga()
    saga.add(
        name="a",
        forward=lambda: (_ for _ in ()).throw(EngineError("explicit")),
        compensation=lambda: None,
    )
    with pytest.raises(EngineError, match="explicit"):
        saga.execute()


def test_compensation_failure_raises_saga_compensation_error() -> None:
    log: list[str] = []

    def good_forward() -> None:
        log.append("fa")

    def bad_compensation() -> None:
        log.append("ca-fail")
        raise OSError("disk full")

    def bad_forward() -> None:
        raise RuntimeError("boom")

    saga = Saga()
    saga.add(name="a", forward=good_forward, compensation=bad_compensation)
    saga.add(name="b", forward=bad_forward, compensation=lambda: None)

    with pytest.raises(SagaCompensationError) as excinfo:
        saga.execute()

    assert log == ["fa", "ca-fail"]
    assert "a" in excinfo.value.context["compensation_failures"]
    assert excinfo.value.context["failed_forward"] == "b"
    # The outcomes record the compensation error on step a.
    statuses = {o.name: o for o in saga.outcomes}
    assert statuses["a"].compensation_error is not None
    assert statuses["b"].status == "failed-forward"


def test_no_steps_executes_cleanly() -> None:
    saga = Saga()
    assert saga.execute() == []


def test_outcomes_initialized_before_execute() -> None:
    saga = Saga()
    saga.add(name="a", forward=lambda: None, compensation=lambda: None)
    assert saga.outcomes == []


def test_chained_add_returns_self() -> None:
    saga = Saga()
    result = saga.add(
        name="a", forward=lambda: None, compensation=lambda: None
    )
    assert result is saga
