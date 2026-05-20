"""HITL Queue page — pending requests + approve / reject buttons."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st

from engine.dashboard.state_api import StateAPI
from engine.hitl_resolver import HitlChannel, HitlResolver


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


@st.cache_resource
def _api(p: str) -> StateAPI:
    return StateAPI(Path(p))


@st.cache_resource
def _resolver(p: str) -> HitlResolver:
    return HitlResolver(Path(p) / ".workflow" / "hitl")


def main() -> None:
    project_root = str(_project_root())
    api = _api(project_root)
    resolver = _resolver(project_root)

    st.header("HITL Queue")
    cards = api.pending_hitl_cards()
    if not cards:
        st.info("대기 중인 HITL 요청이 없습니다.")
        return

    for card in cards:
        with st.expander(
            f"{card.request_id} — 남은 시간 {card.timeout_remaining_seconds:.0f}s"
        ):
            st.json(card.payload)
            col1, col2 = st.columns(2)
            with col1:
                if st.button("Approve / 승인", key=f"approve-{card.request_id}"):
                    res = resolver.resolve(
                        card.request_id,
                        approve=True,
                        by=HitlChannel.DASHBOARD,
                    )
                    st.success(f"승인 처리: {res.status.value}")
                    st.rerun()
            with col2:
                if st.button("Reject / 거부", key=f"reject-{card.request_id}"):
                    res = resolver.resolve(
                        card.request_id,
                        approve=False,
                        by=HitlChannel.DASHBOARD,
                    )
                    st.warning(f"거부 처리: {res.status.value}")
                    st.rerun()


main()
