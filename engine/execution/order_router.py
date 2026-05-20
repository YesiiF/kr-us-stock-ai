"""Order router for the F-3 execution layer.

Implements the Knight-Capital-avoidance sequence for placing broker orders:

1. Pre-flight — kill switch ARMED, broker circuit not OPEN, HITL approved.
2. ``DedupManager.check_and_record`` — a recorded-but-unanswered row raises
   ``InFlightUnknownError``, which propagates to the orchestrator for HITL
   escalation and is **never** auto-retried here.
3. Place via the broker adapter.
4. ``DedupManager.save_response`` — only on a definite broker outcome.
5. Journal an ``order_placed`` event.
6. Write the ``{market}-order-response-{id}.json`` artifact.

A transport failure leaves the dedup row unanswered on purpose: a same-attempt
retry inside the 5s window then escalates as ``InFlightUnknown``. Retry policy
(attempt increment) belongs to the orchestrator, not this router.
"""

from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

from engine.dedup_manager import DedupManager, compute_dedup_key
from engine.execution._base import (
    BrokerAdapter,
    BrokerOrderResponse,
    OrderRequest,
    OrderStatus,
    assert_preflight,
    is_hitl_approved,
)

#: UUID namespace for deterministic client_order_id derivation.
_CLIENT_ID_NS = uuid.UUID("6f1e7c2a-9b3d-4e8a-bf21-0a5d3c7e1b94")


@dataclass
class RouteOutcome:
    """The result of routing one order."""

    response: BrokerOrderResponse
    response_path: Path
    from_cache: bool
    dedup_key: str


def derive_client_order_id(
    workflow_id: str, ticker: str, side: str, quantity: int, limit_price: float | None
) -> str:
    """Return a deterministic ``client_order_id`` for an order.

    Stable across retries of the *same* order, so it doubles as the
    broker-native idempotency key (e.g. Alpaca's ``client_order_id``).
    """
    raw = f"{workflow_id}|{ticker}|{side}|{quantity}|{limit_price}"
    return f"co-{uuid.uuid5(_CLIENT_ID_NS, raw)}"


class OrderRouter:
    """Routes orders to a broker with dedup, circuit, and HITL safety gates.

    Args:
        adapter: The broker adapter (paper simulator or live).
        dedup: The shared dedup SQLite manager.
        market: ``"kr"`` or ``"us"`` — drives the response filename.
        journal: Optional journal for ``order_placed`` events.
        circuit: Optional broker circuit breaker; when OPEN, placement is
            refused at pre-flight.
    """

    def __init__(
        self,
        adapter: BrokerAdapter,
        dedup: DedupManager,
        *,
        market: str,
        journal: Any | None = None,
        circuit: Any | None = None,
    ) -> None:
        self.adapter = adapter
        self.dedup = dedup
        self.market = market
        self.journal = journal
        self.circuit = circuit

    def route(
        self,
        request: OrderRequest,
        *,
        workflow_id: str,
        task_id: str,
        hitl_request_id: str,
        hitl_dir: Path,
        kill_switch_state: str,
        output_dir: Path,
        attempt: int = 1,
    ) -> RouteOutcome:
        """Route a single order through the full safety sequence.

        Raises:
            PreflightError: If any safety gate (kill switch / circuit / HITL)
                fails — the order is never sent.
            InFlightUnknownError: If a prior attempt recorded an unanswered
                dedup row; the caller MUST escalate to HITL, not retry.
            BrokerUnavailableError / BrokerRejectionError: From the adapter.
        """
        broker = self.adapter.name
        circuit_allows = self.circuit.should_allow_call() if self.circuit else True
        assert_preflight(
            broker=broker,
            kill_switch_state=kill_switch_state,
            circuit_allows=circuit_allows,
            hitl_approved=is_hitl_approved(hitl_dir, hitl_request_id),
        )

        dedup_key = compute_dedup_key(broker, workflow_id, task_id, attempt)
        # check_and_record raises InFlightUnknownError on an unanswered row.
        is_new, cached = self.dedup.check_and_record(
            broker=broker, workflow_id=workflow_id, task_id=task_id, attempt=attempt
        )

        if not is_new and cached is not None:
            response = _response_from_cache(cached)
            from_cache = True
        else:
            # A transport failure here intentionally leaves the dedup row
            # unanswered (no save_response) — a same-attempt retry then
            # escalates as InFlightUnknown rather than double-placing.
            response = self.adapter.place_order(request)
            self.dedup.save_response(
                broker=broker,
                workflow_id=workflow_id,
                task_id=task_id,
                attempt=attempt,
                response=response.to_document(),
            )
            from_cache = False
            self._journal_event(workflow_id, task_id, response)

        response_path = self._write_response(response, output_dir)
        return RouteOutcome(
            response=response,
            response_path=response_path,
            from_cache=from_cache,
            dedup_key=dedup_key,
        )

    def run(
        self,
        orders_path: Path,
        output_dir: Path,
        *,
        workflow_id: str,
        hitl_request_id: str,
        hitl_dir: Path,
        kill_switch_state: str,
        task_id: str = "order-router",
    ) -> list[RouteOutcome]:
        """Route every order in a risk-sizer ``orders-*.yaml`` artifact.

        Each order gets a deterministic ``client_order_id`` and a distinct
        per-order dedup ``task_id`` so orders never collide on a dedup key.
        """
        doc = yaml.safe_load(orders_path.read_text(encoding="utf-8"))
        outcomes: list[RouteOutcome] = []
        for order in doc.get("orders", []):
            client_order_id = derive_client_order_id(
                workflow_id,
                str(order["ticker"]),
                str(order.get("side", "BUY")),
                int(order["quantity"]),
                order.get("limit_price"),
            )
            request = OrderRequest(
                client_order_id=client_order_id,
                broker=self.adapter.name,
                ticker=str(order["ticker"]),
                side=str(order.get("side", "BUY")),
                quantity=int(order["quantity"]),
                order_type="limit",
                limit_price=order.get("limit_price"),
                stop_loss_price=order.get("stop_loss_price"),
                take_profit_price=order.get("take_profit_price"),
                paper=True,
            )
            outcomes.append(
                self.route(
                    request,
                    workflow_id=workflow_id,
                    task_id=f"{task_id}:{client_order_id}",
                    hitl_request_id=hitl_request_id,
                    hitl_dir=hitl_dir,
                    kill_switch_state=kill_switch_state,
                    output_dir=output_dir,
                )
            )
        return outcomes

    # ------------------------------------------------------------ internals

    def _write_response(
        self, response: BrokerOrderResponse, output_dir: Path
    ) -> Path:
        """Write the order-response JSON artifact."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = (
            output_dir
            / f"{self.market}-order-response-{response.client_order_id}.json"
        )
        path.write_text(
            json.dumps(response.to_document(), indent=2, sort_keys=True, ensure_ascii=False),
            encoding="utf-8",
        )
        return path

    def _journal_event(
        self, workflow_id: str, task_id: str, response: BrokerOrderResponse
    ) -> None:
        """Append a compact ``order_placed`` event to the journal, if present."""
        if self.journal is None:
            return
        self.journal.append(
            {
                "event": "order_placed",
                "workflow_id": workflow_id,
                "task_id": task_id,
                "broker": response.broker,
                "client_order_id": response.client_order_id,
                "broker_order_id": response.broker_order_id,
                "ticker": response.ticker,
                "status": str(response.status),
            }
        )


def _response_from_cache(cached: dict[str, Any]) -> BrokerOrderResponse:
    """Reconstruct a :class:`BrokerOrderResponse` from a cached dedup payload."""
    return BrokerOrderResponse(
        broker=str(cached.get("broker", "")),
        client_order_id=str(cached.get("client_order_id", "")),
        broker_order_id=str(cached.get("broker_order_id", "")),
        ticker=str(cached.get("ticker", "")),
        status=OrderStatus(str(cached.get("status", "ACCEPTED"))),
        fill_price=cached.get("fill_price"),
        fill_quantity=int(cached.get("fill_quantity", 0)),
        slippage=cached.get("slippage"),
        placed_at=str(cached.get("placed_at", "")),
        note=str(cached.get("note", "")),
    )


class KrOrderRouter(OrderRouter):
    """KR order router (KIS / Kiwoom / LS) — writes ``kr-order-response-*``."""

    def __init__(
        self,
        adapter: BrokerAdapter,
        dedup: DedupManager,
        *,
        journal: Any | None = None,
        circuit: Any | None = None,
    ) -> None:
        super().__init__(adapter, dedup, market="kr", journal=journal, circuit=circuit)


class UsOrderRouter(OrderRouter):
    """US order router (Alpaca / IBKR) — writes ``us-order-response-*``."""

    def __init__(
        self,
        adapter: BrokerAdapter,
        dedup: DedupManager,
        *,
        journal: Any | None = None,
        circuit: Any | None = None,
    ) -> None:
        super().__init__(adapter, dedup, market="us", journal=journal, circuit=circuit)
