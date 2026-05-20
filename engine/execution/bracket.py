"""Bracket (TP/SL) simulator for the F-3 execution layer.

KIS / Kiwoom / LS lack native bracket orders, so this finite-state machine
synthesizes one: place the main order, wait for its fill, place the
take-profit and stop-loss legs, and on the first leg fill cancel the other.
An end-of-day still-open bracket cancels both legs and raises an alert.

State machine::

    IDLE -> MAIN_PLACED -> MAIN_FILLED -> BRACKETS_PLACED -> CLOSED
              |                              |
              MAIN_REJECTED                  (EOD) -> BOTH_CANCELLED

Changing the stop-loss after the main fills is one of the three HITL
absolutes: :meth:`BracketSimulator.change_stop_loss` refuses without a
recorded approval.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

from engine.execution._base import (
    BrokerAdapter,
    BrokerOrderResponse,
    ExecutionError,
    HitlNotApprovedError,
    OrderRequest,
    OrderStatus,
)


class BracketState(StrEnum):
    """States of the bracket finite-state machine."""

    IDLE = "IDLE"
    MAIN_PLACED = "MAIN_PLACED"
    MAIN_FILLED = "MAIN_FILLED"
    MAIN_REJECTED = "MAIN_REJECTED"
    BRACKETS_PLACED = "BRACKETS_PLACED"
    ONE_FILLED = "ONE_FILLED"
    CLOSED = "CLOSED"
    BOTH_CANCELLED = "BOTH_CANCELLED"


#: States from which the machine can no longer advance.
_TERMINAL_BRACKET = frozenset(
    {BracketState.MAIN_REJECTED, BracketState.CLOSED, BracketState.BOTH_CANCELLED}
)


@dataclass
class BracketResult:
    """The observable outcome of a bracket lifecycle."""

    main_order_id: str
    tp_order_id: str | None
    sl_order_id: str | None
    state: BracketState
    exit_price: float | None
    exit_reason: str
    alert: bool

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``kr-bracket-{main_order_id}.yaml`` document."""
        return {
            "main_order_id": self.main_order_id,
            "tp_order_id": self.tp_order_id,
            "sl_order_id": self.sl_order_id,
            "state": str(self.state),
            "exit_price": self.exit_price,
            "exit_reason": self.exit_reason,
            "alert": self.alert,
        }


class BracketSimulator:
    """Drives a bracket lifecycle over a :class:`BrokerAdapter`.

    The caller advances the machine: :meth:`start`, then :meth:`advance`
    (poll/transition) until a terminal state, or :meth:`eod_close`.
    """

    def __init__(self, adapter: BrokerAdapter, *, journal: Any | None = None) -> None:
        self.adapter = adapter
        self.journal = journal
        self.state: BracketState = BracketState.IDLE
        self.main: BrokerOrderResponse | None = None
        self.tp: BrokerOrderResponse | None = None
        self.sl: BrokerOrderResponse | None = None
        self._tp_price: float = 0.0
        self._sl_price: float = 0.0
        self._fill_quantity: int = 0
        self._sl_revision: int = 0
        self.exit_price: float | None = None
        self.exit_reason: str = ""
        self.alert: bool = False

    def start(
        self, main_request: OrderRequest, *, tp_price: float, sl_price: float
    ) -> BracketState:
        """Place the main order and enter the machine.

        Raises:
            ExecutionError: If called more than once.
        """
        if self.state is not BracketState.IDLE:
            raise ExecutionError(f"bracket already started (state {self.state})")
        self._tp_price = tp_price
        self._sl_price = sl_price
        self.main = self.adapter.place_order(main_request)
        self._journal("bracket_main_placed", self.main)
        if self.main.status is OrderStatus.REJECTED:
            self.state = BracketState.MAIN_REJECTED
        elif self.main.status is OrderStatus.FILLED:
            self.state = BracketState.MAIN_FILLED
            self._fill_quantity = self.main.fill_quantity
        else:
            self.state = BracketState.MAIN_PLACED
        return self.state

    def advance(self) -> BracketState:
        """Poll the working orders and perform the next transition."""
        if self.state in _TERMINAL_BRACKET:
            return self.state
        if self.state is BracketState.MAIN_PLACED:
            self._poll_main()
        if self.state is BracketState.MAIN_FILLED:
            self._place_brackets()
        elif self.state is BracketState.BRACKETS_PLACED:
            self._poll_brackets()
        return self.state

    def eod_close(self) -> BracketState:
        """Cancel still-working orders at end of day and raise an alert."""
        if self.state in _TERMINAL_BRACKET:
            return self.state
        if self.state is BracketState.BRACKETS_PLACED:
            self._cancel(self.tp)
            self._cancel(self.sl)
        elif self.state is BracketState.MAIN_PLACED:
            self._cancel(self.main)
        self.state = BracketState.BOTH_CANCELLED
        self.exit_reason = "EOD_CANCEL"
        self.alert = True
        self._journal("bracket_eod_cancelled", self.main)
        return self.state

    def change_stop_loss(self, new_price: float, *, hitl_approved: bool) -> None:
        """Move the stop-loss leg — an HITL absolute.

        Raises:
            HitlNotApprovedError: If no HITL approval is supplied.
            ExecutionError: If the brackets are not currently working.
        """
        if not hitl_approved:
            raise HitlNotApprovedError(
                "stop-loss change requires HITL approval (3 absolutes)",
                context={"new_price": new_price},
            )
        if self.state is not BracketState.BRACKETS_PLACED or self.sl is None:
            raise ExecutionError(
                f"cannot change stop-loss in state {self.state}"
            )
        self._cancel(self.sl)
        self._sl_price = new_price
        self._sl_revision += 1
        # A distinct leg id so the replacement never collides with the
        # cancelled stop-loss order on the broker side.
        self.sl = self.adapter.place_order(
            self._leg_request(f"sl-r{self._sl_revision}", new_price)
        )
        self._journal("bracket_sl_changed", self.sl)

    def result(self) -> BracketResult:
        """Return the current observable :class:`BracketResult`."""
        return BracketResult(
            main_order_id=self.main.broker_order_id if self.main else "",
            tp_order_id=self.tp.broker_order_id if self.tp else None,
            sl_order_id=self.sl.broker_order_id if self.sl else None,
            state=self.state,
            exit_price=self.exit_price,
            exit_reason=self.exit_reason,
            alert=self.alert,
        )

    def write_result(self, output_dir: Path) -> Path:
        """Write the ``kr-bracket-{main_order_id}.yaml`` artifact."""
        import yaml  # type: ignore[import-untyped]

        result = self.result()
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"kr-bracket-{result.main_order_id}.yaml"
        path.write_text(
            yaml.safe_dump(result.to_document(), sort_keys=True, allow_unicode=True),
            encoding="utf-8",
        )
        return path

    # ------------------------------------------------------------ internals

    def _poll_main(self) -> None:
        """Refresh the main order and transition on a definite outcome."""
        assert self.main is not None
        current = self.adapter.get_order(self.main.broker_order_id)
        self.main = current
        if current.status is OrderStatus.FILLED:
            self.state = BracketState.MAIN_FILLED
            self._fill_quantity = current.fill_quantity
        elif current.status is OrderStatus.REJECTED:
            self.state = BracketState.MAIN_REJECTED

    def _place_brackets(self) -> None:
        """Place the TP and SL legs after the main fill."""
        self.tp = self.adapter.place_order(self._leg_request("tp", self._tp_price))
        self.sl = self.adapter.place_order(self._leg_request("sl", self._sl_price))
        self.state = BracketState.BRACKETS_PLACED
        self._journal("bracket_legs_placed", self.tp)

    def _poll_brackets(self) -> None:
        """Refresh TP/SL; on the first fill cancel the other leg."""
        assert self.tp is not None
        assert self.sl is not None
        tp = self.adapter.get_order(self.tp.broker_order_id)
        sl = self.adapter.get_order(self.sl.broker_order_id)
        self.tp, self.sl = tp, sl
        if tp.status is OrderStatus.FILLED:
            self.state = BracketState.ONE_FILLED
            self.exit_price = tp.fill_price
            self.exit_reason = "TP"
            self._cancel(sl)
            self.state = BracketState.CLOSED
            self._journal("bracket_closed", tp)
        elif sl.status is OrderStatus.FILLED:
            self.state = BracketState.ONE_FILLED
            self.exit_price = sl.fill_price
            self.exit_reason = "SL"
            self._cancel(tp)
            self.state = BracketState.CLOSED
            self._journal("bracket_closed", sl)

    def _leg_request(self, leg: str, price: float) -> OrderRequest:
        """Build a SELL order request for the TP or SL leg."""
        assert self.main is not None
        return OrderRequest(
            client_order_id=f"{self.main.client_order_id}-{leg}",
            broker=self.adapter.name,
            ticker=self.main.ticker,
            side="SELL",
            quantity=self._fill_quantity or 1,
            order_type="limit",
            limit_price=price,
            paper=True,
        )

    def _cancel(self, order: BrokerOrderResponse | None) -> None:
        """Cancel a leg if it is still working."""
        if order is not None and order.status not in (
            OrderStatus.FILLED,
            OrderStatus.CANCELLED,
            OrderStatus.REJECTED,
        ):
            self.adapter.cancel_order(order.broker_order_id)

    def _journal(self, event: str, order: BrokerOrderResponse | None) -> None:
        """Append a compact bracket event to the journal, if present."""
        if self.journal is None or order is None:
            return
        self.journal.append(
            {
                "event": event,
                "state": str(self.state),
                "broker": order.broker,
                "broker_order_id": order.broker_order_id,
                "ticker": order.ticker,
            }
        )
