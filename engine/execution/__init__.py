"""F-3 execution layer — order routing and bracket simulation.

Places broker orders (BR 5) under the Knight-Capital-avoidance sequence:
pre-flight safety gates, dedup idempotency, and HITL approval. Brokers are
reached through :class:`~engine.execution.adapters.BrokerAdapter` — a
deterministic ``PaperBrokerAdapter`` for offline / keyless paper trading,
or a ``LiveBrokerAdapter`` wrapping a real broker via an injected transport.
See :mod:`engine.execution._base` for the safety design.
"""

from __future__ import annotations

from engine.execution._base import (
    KILL_SWITCH_ARMED,
    TERMINAL_STATUSES,
    BrokerAdapter,
    BrokerOrderResponse,
    BrokerRejectionError,
    BrokerUnavailableError,
    CircuitOpenError,
    ExecutionError,
    HitlNotApprovedError,
    KillSwitchEngagedError,
    OrderRequest,
    OrderStatus,
    PreflightError,
    assert_preflight,
    compute_slippage,
    is_hitl_approved,
)
from engine.execution.adapters import (
    LiveBrokerAdapter,
    PaperBrokerAdapter,
)
from engine.execution.bracket import (
    BracketResult,
    BracketSimulator,
    BracketState,
)
from engine.execution.order_router import (
    KrOrderRouter,
    OrderRouter,
    RouteOutcome,
    UsOrderRouter,
    derive_client_order_id,
)

__all__ = [
    # base
    "ExecutionError",
    "PreflightError",
    "KillSwitchEngagedError",
    "CircuitOpenError",
    "HitlNotApprovedError",
    "BrokerRejectionError",
    "BrokerUnavailableError",
    "OrderStatus",
    "OrderRequest",
    "BrokerOrderResponse",
    "BrokerAdapter",
    "TERMINAL_STATUSES",
    "KILL_SWITCH_ARMED",
    "assert_preflight",
    "is_hitl_approved",
    "compute_slippage",
    # adapters
    "PaperBrokerAdapter",
    "LiveBrokerAdapter",
    # order router
    "OrderRouter",
    "KrOrderRouter",
    "UsOrderRouter",
    "RouteOutcome",
    "derive_client_order_id",
    # bracket
    "BracketSimulator",
    "BracketState",
    "BracketResult",
]
