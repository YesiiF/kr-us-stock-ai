"""Broker adapters for the F-3 execution layer.

``PaperBrokerAdapter`` is a deterministic, in-memory order simulator — it
backs the offline test suite and the operator's keyless paper-trading mode.
``LiveBrokerAdapter`` wraps a real broker (Alpaca / KIS via a stdio MCP
wrapper) through an *injectable transport*, so its request/response mapping
is unit-testable while only the operator-supplied transport touches a broker.
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from engine.execution._base import (
    TERMINAL_STATUSES,
    BrokerAdapter,
    BrokerOrderResponse,
    BrokerUnavailableError,
    OrderRequest,
    OrderStatus,
    compute_slippage,
)

# --------------------------------------------------------------------------
# Paper broker — deterministic simulator
# --------------------------------------------------------------------------


class PaperBrokerAdapter(BrokerAdapter):
    """Deterministic in-memory broker simulator.

    Args:
        name: Broker identifier recorded on responses.
        fill_mode: ``"immediate"`` fills on placement; ``"manual"`` leaves
            the order ``ACCEPTED`` until :meth:`fill` is called (used to
            script bracket-simulator state transitions).
        slippage: Fractional slippage applied to immediate fills (positive
            is worse for a buyer).
        reject_tickers: Tickers for which placement returns ``REJECTED``.
    """

    def __init__(
        self,
        name: str = "paper",
        *,
        fill_mode: str = "immediate",
        slippage: float = 0.0,
        reject_tickers: tuple[str, ...] = (),
    ) -> None:
        if fill_mode not in ("immediate", "manual"):
            raise ValueError(f"fill_mode must be immediate|manual, got {fill_mode!r}")
        self.name = name
        self.fill_mode = fill_mode
        self.slippage = slippage
        self.reject_tickers = set(reject_tickers)
        self._orders: dict[str, BrokerOrderResponse] = {}
        self._requests: dict[str, OrderRequest] = {}

    def place_order(self, request: OrderRequest) -> BrokerOrderResponse:
        """Simulate placing an order."""
        broker_order_id = f"{self.name}-{request.client_order_id}"
        if request.ticker in self.reject_tickers:
            response = self._response(
                request, broker_order_id, OrderStatus.REJECTED, note="reject_tickers"
            )
            self._store(broker_order_id, request, response)
            return response
        if self.fill_mode == "immediate":
            if request.limit_price is None:
                response = self._response(
                    request,
                    broker_order_id,
                    OrderStatus.REJECTED,
                    note="paper sim needs a reference price",
                )
            else:
                response = self._fill_response(request, broker_order_id)
        else:
            response = self._response(request, broker_order_id, OrderStatus.ACCEPTED)
        self._store(broker_order_id, request, response)
        return response

    def fill(
        self,
        broker_order_id: str,
        *,
        price: float | None = None,
        quantity: int | None = None,
    ) -> BrokerOrderResponse:
        """Manually fill a working order (``manual`` fill mode / brackets).

        Raises:
            BrokerUnavailableError: If the order id is unknown.
        """
        response = self._require(broker_order_id)
        request = self._requests[broker_order_id]
        if response.status in TERMINAL_STATUSES:
            return response
        fill_price = price if price is not None else (request.limit_price or 0.0)
        filled = self._fill_response(
            request, broker_order_id, fill_price=fill_price, quantity=quantity
        )
        self._orders[broker_order_id] = filled
        return filled

    def cancel_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Cancel a working order; terminal orders are returned unchanged."""
        response = self._require(broker_order_id)
        if response.status in TERMINAL_STATUSES:
            return response
        cancelled = BrokerOrderResponse(
            broker=response.broker,
            client_order_id=response.client_order_id,
            broker_order_id=broker_order_id,
            ticker=response.ticker,
            status=OrderStatus.CANCELLED,
            placed_at=response.placed_at,
            note="cancelled",
        )
        self._orders[broker_order_id] = cancelled
        return cancelled

    def get_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Return the current state of an order."""
        return self._require(broker_order_id)

    # ------------------------------------------------------------ internals

    def _require(self, broker_order_id: str) -> BrokerOrderResponse:
        if broker_order_id not in self._orders:
            raise BrokerUnavailableError(
                f"unknown order id {broker_order_id!r}",
                context={"broker": self.name},
            )
        return self._orders[broker_order_id]

    def _store(
        self, broker_order_id: str, request: OrderRequest, response: BrokerOrderResponse
    ) -> None:
        self._orders[broker_order_id] = response
        self._requests[broker_order_id] = request

    def _response(
        self,
        request: OrderRequest,
        broker_order_id: str,
        status: OrderStatus,
        *,
        note: str = "",
    ) -> BrokerOrderResponse:
        return BrokerOrderResponse(
            broker=self.name,
            client_order_id=request.client_order_id,
            broker_order_id=broker_order_id,
            ticker=request.ticker,
            status=status,
            note=note,
        )

    def _fill_response(
        self,
        request: OrderRequest,
        broker_order_id: str,
        *,
        fill_price: float | None = None,
        quantity: int | None = None,
    ) -> BrokerOrderResponse:
        reference = request.limit_price or fill_price or 0.0
        if fill_price is None:
            direction = 1.0 if request.side == "BUY" else -1.0
            fill_price = reference * (1.0 + direction * self.slippage)
        qty = quantity if quantity is not None else request.quantity
        return BrokerOrderResponse(
            broker=self.name,
            client_order_id=request.client_order_id,
            broker_order_id=broker_order_id,
            ticker=request.ticker,
            status=OrderStatus.FILLED,
            fill_price=fill_price,
            fill_quantity=qty,
            slippage=compute_slippage(reference, fill_price),
            note="paper fill",
        )


# --------------------------------------------------------------------------
# Live broker — injectable transport
# --------------------------------------------------------------------------

#: A transport executes one broker action: ``(action, payload) -> raw dict``.
BrokerTransport = Callable[[str, "dict[str, Any]"], "dict[str, Any]"]


def _parse_broker_response(raw: dict[str, Any], broker: str) -> BrokerOrderResponse:
    """Map a canonical raw broker dict to a :class:`BrokerOrderResponse`.

    The stdio MCP wrapper is expected to normalize vendor payloads to keys
    ``broker_order_id, client_order_id, ticker, status, fill_price,
    fill_quantity, slippage``. Operators with a non-canonical wrapper pass a
    custom ``parse_fn`` to :class:`LiveBrokerAdapter`.
    """
    return BrokerOrderResponse(
        broker=broker,
        client_order_id=str(raw.get("client_order_id", "")),
        broker_order_id=str(raw.get("broker_order_id", "")),
        ticker=str(raw.get("ticker", "")),
        status=OrderStatus(str(raw.get("status", "ACCEPTED"))),
        fill_price=raw.get("fill_price"),
        fill_quantity=int(raw.get("fill_quantity", 0)),
        slippage=raw.get("slippage"),
        placed_at=str(raw.get("placed_at", datetime.now(UTC).isoformat())),
        note=str(raw.get("note", "")),
    )


class LiveBrokerAdapter(BrokerAdapter):
    """Real-broker adapter driven by an injectable transport.

    The transport — a stdio MCP wrapper around Alpaca / KIS — is the only
    component that touches a broker. Request building and response parsing
    are pure and unit-testable with a fake transport.

    Args:
        name: Broker identifier (alpaca / kis / ibkr / kiwoom / ls).
        transport: Callable performing ``(action, payload) -> raw dict``.
        parse_fn: Optional override for response normalization.
    """

    def __init__(
        self,
        name: str,
        *,
        transport: BrokerTransport,
        parse_fn: Callable[[dict[str, Any], str], BrokerOrderResponse] | None = None,
    ) -> None:
        self.name = name
        self._transport = transport
        self._parse = parse_fn or _parse_broker_response

    def place_order(self, request: OrderRequest) -> BrokerOrderResponse:
        """Place an order through the transport."""
        payload = {
            "client_order_id": request.client_order_id,
            "ticker": request.ticker,
            "side": request.side,
            "quantity": request.quantity,
            "order_type": request.order_type,
            "limit_price": request.limit_price,
            "paper": request.paper,
        }
        return self._call("place_order", payload)

    def cancel_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Cancel an order through the transport."""
        return self._call("cancel_order", {"broker_order_id": broker_order_id})

    def get_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Query an order through the transport."""
        return self._call("get_order", {"broker_order_id": broker_order_id})

    def _call(self, action: str, payload: dict[str, Any]) -> BrokerOrderResponse:
        """Run one transport action, mapping failures to fetcher errors."""
        try:
            raw = self._transport(action, payload)
        except BrokerUnavailableError:
            raise
        except Exception as e:  # noqa: BLE001 — transport may raise anything
            raise BrokerUnavailableError(
                f"{self.name} transport error on {action}: {e}",
                context={"broker": self.name, "action": action},
            ) from e
        return self._parse(raw, self.name)
