"""Tests for engine.execution.bracket — BracketSimulator FSM."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine.execution._base import ExecutionError, HitlNotApprovedError, OrderRequest
from engine.execution.adapters import PaperBrokerAdapter
from engine.execution.bracket import BracketSimulator, BracketState


def _main(**overrides: object) -> OrderRequest:
    base: dict[str, object] = {
        "client_order_id": "co-main",
        "broker": "kis",
        "ticker": "005930",
        "side": "BUY",
        "quantity": 10,
        "limit_price": 79500.0,
    }
    base.update(overrides)
    return OrderRequest(**base)  # type: ignore[arg-type]


def _to_brackets(adapter: PaperBrokerAdapter) -> BracketSimulator:
    """Drive a manual-mode simulator to the BRACKETS_PLACED state."""
    sim = BracketSimulator(adapter)
    sim.start(_main(), tp_price=86000.0, sl_price=72000.0)
    assert sim.state is BracketState.MAIN_PLACED
    adapter.fill(sim.main.broker_order_id)  # type: ignore[union-attr]
    assert sim.advance() is BracketState.BRACKETS_PLACED
    return sim


# --------------------------------------------------------------------------
# Main order outcomes
# --------------------------------------------------------------------------


def test_start_with_immediate_fill_enters_main_filled() -> None:
    sim = BracketSimulator(PaperBrokerAdapter("kis"))
    assert sim.start(_main(), tp_price=86000, sl_price=72000) is BracketState.MAIN_FILLED


def test_start_with_rejected_main_enters_main_rejected() -> None:
    adapter = PaperBrokerAdapter("kis", reject_tickers=("005930",))
    sim = BracketSimulator(adapter)
    assert sim.start(_main(), tp_price=86000, sl_price=72000) is BracketState.MAIN_REJECTED


def test_start_twice_is_rejected() -> None:
    sim = BracketSimulator(PaperBrokerAdapter("kis"))
    sim.start(_main(), tp_price=86000, sl_price=72000)
    with pytest.raises(ExecutionError, match="already started"):
        sim.start(_main(), tp_price=86000, sl_price=72000)


def test_manual_main_fill_advances_to_brackets() -> None:
    sim = _to_brackets(PaperBrokerAdapter("kis", fill_mode="manual"))
    assert sim.tp is not None
    assert sim.sl is not None


# --------------------------------------------------------------------------
# Bracket leg fills
# --------------------------------------------------------------------------


def test_take_profit_fill_closes_and_cancels_stop() -> None:
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = _to_brackets(adapter)
    adapter.fill(sim.tp.broker_order_id, price=86000.0)  # type: ignore[union-attr]
    assert sim.advance() is BracketState.CLOSED
    assert sim.exit_reason == "TP"
    assert sim.exit_price == 86000.0
    # The stop-loss leg was cancelled.
    assert adapter.get_order(sim.sl.broker_order_id).status.value == "CANCELLED"  # type: ignore[union-attr]


def test_stop_loss_fill_closes_and_cancels_take_profit() -> None:
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = _to_brackets(adapter)
    adapter.fill(sim.sl.broker_order_id, price=72000.0)  # type: ignore[union-attr]
    assert sim.advance() is BracketState.CLOSED
    assert sim.exit_reason == "SL"
    assert adapter.get_order(sim.tp.broker_order_id).status.value == "CANCELLED"  # type: ignore[union-attr]


def test_advance_on_terminal_state_is_noop() -> None:
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = _to_brackets(adapter)
    adapter.fill(sim.tp.broker_order_id)  # type: ignore[union-attr]
    sim.advance()
    assert sim.advance() is BracketState.CLOSED  # idempotent


# --------------------------------------------------------------------------
# EOD
# --------------------------------------------------------------------------


def test_eod_close_cancels_unfilled_brackets_and_alerts() -> None:
    sim = _to_brackets(PaperBrokerAdapter("kis", fill_mode="manual"))
    assert sim.eod_close() is BracketState.BOTH_CANCELLED
    assert sim.alert is True
    assert sim.exit_reason == "EOD_CANCEL"


def test_eod_close_cancels_unfilled_main() -> None:
    sim = BracketSimulator(PaperBrokerAdapter("kis", fill_mode="manual"))
    sim.start(_main(), tp_price=86000, sl_price=72000)
    assert sim.eod_close() is BracketState.BOTH_CANCELLED
    assert sim.alert is True


# --------------------------------------------------------------------------
# Stop-loss change — HITL absolute
# --------------------------------------------------------------------------


def test_change_stop_loss_requires_hitl_approval() -> None:
    sim = _to_brackets(PaperBrokerAdapter("kis", fill_mode="manual"))
    with pytest.raises(HitlNotApprovedError, match="HITL approval"):
        sim.change_stop_loss(70000.0, hitl_approved=False)


def test_change_stop_loss_with_approval_replaces_leg() -> None:
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = _to_brackets(adapter)
    old_sl_id = sim.sl.broker_order_id  # type: ignore[union-attr]
    sim.change_stop_loss(70000.0, hitl_approved=True)
    assert sim.sl.broker_order_id != old_sl_id  # type: ignore[union-attr]
    assert adapter.get_order(old_sl_id).status.value == "CANCELLED"


def test_change_stop_loss_in_wrong_state_is_rejected() -> None:
    sim = BracketSimulator(PaperBrokerAdapter("kis", fill_mode="manual"))
    sim.start(_main(), tp_price=86000, sl_price=72000)  # MAIN_PLACED
    with pytest.raises(ExecutionError, match="cannot change stop-loss"):
        sim.change_stop_loss(70000.0, hitl_approved=True)


# --------------------------------------------------------------------------
# Result artifact
# --------------------------------------------------------------------------


def test_write_result_emits_bracket_yaml(tmp_path: Path) -> None:
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = _to_brackets(adapter)
    adapter.fill(sim.tp.broker_order_id, price=86000.0)  # type: ignore[union-attr]
    sim.advance()
    path = sim.write_result(tmp_path / "outputs")
    assert path.name.startswith("kr-bracket-")
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc["state"] == "CLOSED"
    assert doc["exit_reason"] == "TP"
