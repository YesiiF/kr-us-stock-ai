"""L0 Dashboard layer — Streamlit UI + read-only SOT access.

Architecture:
    streamlit_app.py        Entry point (sidebar navigation, page registry).
    state_api.py            Read-only SOT access + view-model builders.
    pages/*.py              Streamlit multi-page modules (Home, Orders, ...).
    components/             Shared widgets (chart helpers, HITL card).

L0 is **read-only on SOT** except for one carve-out: atomic
`hitl/pending/req-X.json -> approved/` or `rejected/` rename. That carve-out
lives in `engine.hitl_resolver.HitlResolver.resolve` (called from the
HITL page button handlers).
"""

from __future__ import annotations

from engine.dashboard.state_api import (
    BrokerCircuitView,
    DashboardSnapshot,
    HitlCard,
    JournalTail,
    PnLSummary,
    PositionRow,
    StateAPI,
    WorkflowStateView,
)

__all__ = [
    "BrokerCircuitView",
    "DashboardSnapshot",
    "HitlCard",
    "JournalTail",
    "PnLSummary",
    "PositionRow",
    "StateAPI",
    "WorkflowStateView",
]
