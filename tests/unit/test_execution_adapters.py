"""Tests for engine.execution.adapters — Paper + Live broker adapters."""

from __future__ import annotations

from typing import Any

import pytest

from engine.execution._base import (
    BrokerUnavailableError,
    OrderRequest,
    OrderStatus,
)
from engine.execution.adapters import LiveBrokerAdapter, PaperBrokerAdapter


def _req(**overrides: Any) -> OrderRequest:
    base: dict[str, Any] = {
        "client_order_id": "co-1",
        "broker": "paper",
        "ticker": "AAPL",
        "side": "BUY",
        "quantity": 10,
        "order_type": "limit",
        "limit_price": 100.0,
    }
    base.update(overrides)
    return OrderRequest(**base)


# --------------------------------------------------------------------------
# PaperBrokerAdapter
# --------------------------------------------------------------------------


def test_paper_immediate_fill() -> None:
    resp = PaperBrokerAdapter().place_order(_req())
    assert resp.status is OrderStatus.FILLED
    assert resp.fill_price == 100.0
    assert resp.fill_quantity == 10


def test_paper_immediate_fill_applies_slippage() -> None:
    resp = PaperBrokerAdapter(slippage=0.01).place_order(_req())
    assert resp.fill_price == pytest.approx(101.0)
    assert resp.slippage == pytest.approx(0.01)


def test_paper_manual_mode_leaves_order_accepted() -> None:
    adapter = PaperBrokerAdapter(fill_mode="manual")
    resp = adapter.place_order(_req())
    assert resp.status is OrderStatus.ACCEPTED
    filled = adapter.fill(resp.broker_order_id, price=99.0)
    assert filled.status is OrderStatus.FILLED
    assert filled.fill_price == 99.0


def test_paper_rejects_configured_tickers() -> None:
    adapter = PaperBrokerAdapter(reject_tickers=("BADCO",))
    resp = adapter.place_order(_req(ticker="BADCO"))
    assert resp.status is OrderStatus.REJECTED


def test_paper_immediate_market_order_without_price_is_rejected() -> None:
    resp = PaperBrokerAdapter().place_order(
        _req(order_type="market", limit_price=None)
    )
    assert resp.status is OrderStatus.REJECTED
    assert "reference price" in resp.note


def test_paper_cancel_working_order() -> None:
    adapter = PaperBrokerAdapter(fill_mode="manual")
    resp = adapter.place_order(_req())
    cancelled = adapter.cancel_order(resp.broker_order_id)
    assert cancelled.status is OrderStatus.CANCELLED


def test_paper_cancel_filled_order_is_noop() -> None:
    adapter = PaperBrokerAdapter()  # immediate fill
    resp = adapter.place_order(_req())
    assert adapter.cancel_order(resp.broker_order_id).status is OrderStatus.FILLED


def test_paper_fill_on_terminal_order_is_noop() -> None:
    adapter = PaperBrokerAdapter()  # immediate fill
    resp = adapter.place_order(_req())
    assert adapter.fill(resp.broker_order_id).status is OrderStatus.FILLED


def test_paper_unknown_order_id_raises() -> None:
    adapter = PaperBrokerAdapter()
    with pytest.raises(BrokerUnavailableError, match="unknown order"):
        adapter.get_order("nope")
    with pytest.raises(BrokerUnavailableError):
        adapter.fill("nope")


def test_paper_rejects_bad_fill_mode() -> None:
    with pytest.raises(ValueError, match="fill_mode must be"):
        PaperBrokerAdapter(fill_mode="teleport")


# --------------------------------------------------------------------------
# LiveBrokerAdapter
# --------------------------------------------------------------------------


def _ok_transport(action: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "broker_order_id": "live-9",
        "client_order_id": payload.get("client_order_id", "co-1"),
        "ticker": payload.get("ticker", "AAPL"),
        "status": "ACCEPTED",
        "fill_quantity": 0,
    }


def test_live_adapter_places_and_parses() -> None:
    adapter = LiveBrokerAdapter("alpaca", transport=_ok_transport)
    resp = adapter.place_order(_req(broker="alpaca"))
    assert resp.broker == "alpaca"
    assert resp.broker_order_id == "live-9"
    assert resp.status is OrderStatus.ACCEPTED


def test_live_adapter_cancel_and_get() -> None:
    adapter = LiveBrokerAdapter("alpaca", transport=_ok_transport)
    assert adapter.cancel_order("live-9").broker == "alpaca"
    assert adapter.get_order("live-9").broker == "alpaca"


def test_live_adapter_maps_transport_exception() -> None:
    def boom(_action: str, _payload: dict[str, Any]) -> dict[str, Any]:
        raise ConnectionError("socket closed")

    adapter = LiveBrokerAdapter("kis", transport=boom)
    with pytest.raises(BrokerUnavailableError, match="transport error"):
        adapter.place_order(_req(broker="kis"))


def test_live_adapter_propagates_broker_unavailable() -> None:
    def boom(_action: str, _payload: dict[str, Any]) -> dict[str, Any]:
        raise BrokerUnavailableError("explicit outage")

    adapter = LiveBrokerAdapter("kis", transport=boom)
    with pytest.raises(BrokerUnavailableError, match="explicit outage"):
        adapter.place_order(_req(broker="kis"))


def test_live_adapter_uses_custom_parse_fn() -> None:
    from engine.execution._base import BrokerOrderResponse

    def parse(raw: dict[str, Any], broker: str) -> BrokerOrderResponse:
        return BrokerOrderResponse(
            broker=broker, client_order_id="x", broker_order_id="custom",
            ticker="Z", status=OrderStatus.FILLED,
        )

    adapter = LiveBrokerAdapter("ibkr", transport=_ok_transport, parse_fn=parse)
    assert adapter.place_order(_req(broker="ibkr")).broker_order_id == "custom"
