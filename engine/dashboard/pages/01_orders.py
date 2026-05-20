"""Orders page — pending / approved / rejected order overview."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from engine.dashboard.state_api import StateAPI


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


@st.cache_resource
def _api(p: str) -> StateAPI:
    return StateAPI(Path(p))


def main() -> None:
    api = _api(str(_project_root()))
    st.header("Orders")

    snap = api.snapshot()
    st.caption(f"새로고침: {snap.refreshed_at}")

    pending = [c for c in snap.pending_hitl if "order" in c.payload]
    if pending:
        st.subheader("HITL 승인 대기 주문")
        for card in pending:
            with st.expander(f"{card.request_id}"):
                st.json(card.payload)

    journal_orders = [
        e for e in snap.journal_tail.events
        if e.event in ("order_placed", "order_filled", "order_rejected")
    ]
    if journal_orders:
        st.subheader("최근 주문 이벤트")
        st.table(
            [
                {"ts": e.ts, "event": e.event, **e.payload}
                for e in journal_orders
            ]
        )
    else:
        st.info("아직 처리된 주문이 없습니다.")


main()
