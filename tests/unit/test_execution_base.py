"""Tests for engine.execution._base — order types + pre-flight gates."""

from __future__ import annotations

from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.execution._base import (
    BrokerOrderResponse,
    CircuitOpenError,
    ExecutionError,
    HitlNotApprovedError,
    KillSwitchEngagedError,
    OrderRequest,
    OrderStatus,
    assert_preflight,
    compute_slippage,
    is_hitl_approved,
)

# --------------------------------------------------------------------------
# OrderRequest
# --------------------------------------------------------------------------


def test_order_request_accepts_valid_limit_order() -> None:
    req = OrderRequest(
        client_order_id="co-1", broker="kis", ticker="005930", side="BUY",
        quantity=10, order_type="limit", limit_price=79500,
    )
    assert req.quantity == 10
    assert req.paper is True


def test_order_request_rejects_non_positive_quantity() -> None:
    with pytest.raises(ValueError, match="quantity must be > 0"):
        OrderRequest(client_order_id="c", broker="kis", ticker="X", side="BUY", quantity=0)


def test_order_request_rejects_bad_side() -> None:
    with pytest.raises(ValueError, match="side must be"):
        OrderRequest(
            client_order_id="c", broker="kis", ticker="X", side="HOLD",
            quantity=1, limit_price=10,
        )


def test_order_request_rejects_limit_without_price() -> None:
    with pytest.raises(ValueError, match="limit orders require"):
        OrderRequest(
            client_order_id="c", broker="kis", ticker="X", side="BUY",
            quantity=1, order_type="limit",
        )


# --------------------------------------------------------------------------
# BrokerOrderResponse
# --------------------------------------------------------------------------


def test_broker_response_stamps_placed_at_and_serializes() -> None:
    resp = BrokerOrderResponse(
        broker="alpaca", client_order_id="co-1", broker_order_id="b-1",
        ticker="AAPL", status=OrderStatus.FILLED, fill_price=215.0, fill_quantity=5,
    )
    assert resp.placed_at != ""
    doc = resp.to_document()
    assert doc["status"] == "FILLED"
    assert doc["fill_quantity"] == 5


# --------------------------------------------------------------------------
# Pre-flight
# --------------------------------------------------------------------------


def test_preflight_passes_when_all_gates_clear() -> None:
    assert_preflight(
        broker="kis", kill_switch_state="ARMED", circuit_allows=True, hitl_approved=True
    )


def test_preflight_rejects_disarmed_kill_switch() -> None:
    with pytest.raises(KillSwitchEngagedError, match="TRIGGERED"):
        assert_preflight(
            broker="kis", kill_switch_state="TRIGGERED",
            circuit_allows=True, hitl_approved=True,
        )


def test_preflight_rejects_open_circuit() -> None:
    with pytest.raises(CircuitOpenError, match="circuit"):
        assert_preflight(
            broker="kis", kill_switch_state="ARMED",
            circuit_allows=False, hitl_approved=True,
        )


def test_preflight_rejects_missing_hitl_approval() -> None:
    with pytest.raises(HitlNotApprovedError, match="HITL approval"):
        assert_preflight(
            broker="kis", kill_switch_state="ARMED",
            circuit_allows=True, hitl_approved=False,
        )


def test_preflight_errors_are_execution_errors() -> None:
    assert issubclass(ExecutionError, EngineError)
    assert issubclass(KillSwitchEngagedError, ExecutionError)


# --------------------------------------------------------------------------
# HITL approval + slippage
# --------------------------------------------------------------------------


def test_is_hitl_approved_detects_approval_file(tmp_path: Path) -> None:
    (tmp_path / "approved").mkdir()
    assert is_hitl_approved(tmp_path, "req-1") is False
    (tmp_path / "approved" / "req-1.json").write_text("{}", encoding="utf-8")
    assert is_hitl_approved(tmp_path, "req-1") is True


def test_compute_slippage() -> None:
    assert compute_slippage(100.0, 100.5) == pytest.approx(0.005)
    assert compute_slippage(0.0, 50.0) == 0.0
