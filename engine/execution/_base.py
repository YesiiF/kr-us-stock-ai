"""Foundation for the F-3 execution layer.

The execution layer places orders with brokers. It is the highest-blast-radius
layer (BR 5) and the only one that can move real money, so every invariant
here is a safety invariant:

* An order is placed only after a recorded HITL approval — placing a new
  order is one of the three HITL absolutes.
* The kill switch must be ``ARMED`` (never ``TRIGGERED``) and the broker
  circuit must allow the call.
* Idempotency is enforced through the dedup SQLite layer; an
  ``InFlightUnknown`` is escalated to HITL and **never** auto-retried
  (the Knight Capital failure mode).

Error hierarchy (rooted at ``engine._errors.EngineError``)::

    ExecutionError
        PreflightError
            KillSwitchEngagedError   (kill switch not ARMED)
            CircuitOpenError         (broker circuit OPEN)
            HitlNotApprovedError     (no recorded HITL approval)
        BrokerRejectionError         (broker rejected the order)
        BrokerUnavailableError       (broker unreachable / transport error)

``InFlightUnknownError`` (from ``engine._errors``) is reused verbatim.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

from engine._errors import EngineError

#: The only kill-switch state under which orders may be placed.
KILL_SWITCH_ARMED = "ARMED"


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class ExecutionError(EngineError):
    """Base class for every execution-layer failure."""


class PreflightError(ExecutionError):
    """A pre-flight safety check failed; the order was never sent."""


class KillSwitchEngagedError(PreflightError):
    """Raised when the kill switch is not ``ARMED``."""


class CircuitOpenError(PreflightError):
    """Raised when the broker circuit breaker is OPEN."""


class HitlNotApprovedError(PreflightError):
    """Raised when no recorded HITL approval exists for the order."""


class BrokerRejectionError(ExecutionError):
    """Raised when the broker explicitly rejected the order.

    A rejection is terminal (insufficient funds, market closed, ...): it is
    journaled and surfaced, never auto-retried.
    """


class BrokerUnavailableError(ExecutionError):
    """Raised when the broker could not be reached (transport failure)."""


# --------------------------------------------------------------------------
# Order types
# --------------------------------------------------------------------------


class OrderStatus(StrEnum):
    """Lifecycle status of a broker order."""

    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    PARTIAL = "PARTIAL"
    FILLED = "FILLED"
    REJECTED = "REJECTED"
    CANCELLED = "CANCELLED"


#: Statuses in which an order can no longer change.
TERMINAL_STATUSES = frozenset(
    {OrderStatus.FILLED, OrderStatus.REJECTED, OrderStatus.CANCELLED}
)


@dataclass(frozen=True)
class OrderRequest:
    """An order to place with a broker.

    Attributes:
        client_order_id: Caller-assigned idempotency key (also used for
            broker-native idempotency, e.g. Alpaca's ``client_order_id``).
        broker: Broker identifier (kis / kiwoom / ls / alpaca / ibkr).
        ticker: Instrument symbol.
        side: ``BUY`` or ``SELL``.
        quantity: Share count (> 0).
        order_type: ``limit`` or ``market``.
        limit_price: Required for ``limit`` orders.
        stop_loss_price: Optional protective stop reference.
        take_profit_price: Optional target reference.
        paper: Whether this routes to a paper account (default True).
    """

    client_order_id: str
    broker: str
    ticker: str
    side: str
    quantity: int
    order_type: str = "limit"
    limit_price: float | None = None
    stop_loss_price: float | None = None
    take_profit_price: float | None = None
    paper: bool = True

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError(f"quantity must be > 0, got {self.quantity}")
        if self.side not in ("BUY", "SELL"):
            raise ValueError(f"side must be BUY or SELL, got {self.side!r}")
        if self.order_type == "limit" and (
            self.limit_price is None or self.limit_price <= 0
        ):
            raise ValueError("limit orders require a positive limit_price")


@dataclass
class BrokerOrderResponse:
    """A broker's response to an order action."""

    broker: str
    client_order_id: str
    broker_order_id: str
    ticker: str
    status: OrderStatus
    fill_price: float | None = None
    fill_quantity: int = 0
    slippage: float | None = None
    placed_at: str = ""
    note: str = ""

    def __post_init__(self) -> None:
        if not self.placed_at:
            self.placed_at = datetime.now(UTC).isoformat()

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``*-order-response-{id}.json`` document."""
        return {
            "broker": self.broker,
            "client_order_id": self.client_order_id,
            "broker_order_id": self.broker_order_id,
            "ticker": self.ticker,
            "status": str(self.status),
            "fill_price": self.fill_price,
            "fill_quantity": self.fill_quantity,
            "slippage": self.slippage,
            "placed_at": self.placed_at,
            "note": self.note,
        }


# --------------------------------------------------------------------------
# Broker adapter
# --------------------------------------------------------------------------


class BrokerAdapter(ABC):
    """Abstraction over a broker connection.

    ``PaperBrokerAdapter`` is a deterministic local simulator (offline TDD
    and the operator's keyless paper mode); ``LiveBrokerAdapter`` wraps a
    real broker through an injectable transport.
    """

    #: Broker identifier recorded on every response.
    name: str = "unnamed"

    @abstractmethod
    def place_order(self, request: OrderRequest) -> BrokerOrderResponse:
        """Place an order and return the broker's response.

        Raises:
            BrokerRejectionError: If the broker explicitly rejected the order.
            BrokerUnavailableError: If the broker could not be reached.
        """

    @abstractmethod
    def cancel_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Cancel a working order."""

    @abstractmethod
    def get_order(self, broker_order_id: str) -> BrokerOrderResponse:
        """Return the current state of an order."""


# --------------------------------------------------------------------------
# Pre-flight
# --------------------------------------------------------------------------


def is_hitl_approved(hitl_dir: Path, request_id: str) -> bool:
    """Return ``True`` if a recorded HITL approval exists for ``request_id``.

    An approval is the file ``{hitl_dir}/approved/{request_id}.json`` written
    by :class:`engine.hitl_resolver.HitlResolver`.
    """
    return (hitl_dir / "approved" / f"{request_id}.json").is_file()


def assert_preflight(
    *,
    broker: str,
    kill_switch_state: str,
    circuit_allows: bool,
    hitl_approved: bool,
) -> None:
    """Raise the matching :class:`PreflightError` if any safety gate fails.

    Args:
        broker: Broker identifier (for error context).
        kill_switch_state: Current kill-switch state.
        circuit_allows: Whether the broker circuit permits the call.
        hitl_approved: Whether a HITL approval has been recorded.

    Raises:
        KillSwitchEngagedError: If the kill switch is not ARMED.
        CircuitOpenError: If the broker circuit is OPEN.
        HitlNotApprovedError: If no HITL approval is recorded.
    """
    if kill_switch_state != KILL_SWITCH_ARMED:
        raise KillSwitchEngagedError(
            f"kill switch is {kill_switch_state!r}, not {KILL_SWITCH_ARMED!r}",
            context={"broker": broker, "kill_switch_state": kill_switch_state},
        )
    if not circuit_allows:
        raise CircuitOpenError(
            f"broker circuit for {broker!r} is OPEN",
            context={"broker": broker},
        )
    if not hitl_approved:
        raise HitlNotApprovedError(
            f"no recorded HITL approval for {broker!r} order",
            context={"broker": broker},
        )


def compute_slippage(reference_price: float, fill_price: float) -> float:
    """Return fractional slippage of ``fill_price`` against ``reference_price``.

    Positive means the fill was worse than the reference for a buyer.
    """
    if reference_price <= 0:
        return 0.0
    return (fill_price - reference_price) / reference_price
