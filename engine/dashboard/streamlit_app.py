"""Streamlit dashboard entry point.

Launch via::

    streamlit run engine/dashboard/streamlit_app.py

The app is multi-page; sub-pages live under `engine/dashboard/pages/`
and Streamlit auto-discovers them. This module owns:

    - StateAPI instantiation (cached via `st.cache_resource`).
    - Sidebar (workflow id, refresh control, kill-switch state, links).
    - Home page content (the default page).

Anchors:
    - localhost bind only (set in `.streamlit/config.toml`).
    - Read-only on SOT except for atomic HITL pending → approved/rejected
      rename via `engine.hitl_resolver.HitlResolver.resolve`.
    - No user-facing English strings without going through @translator.

NOTE: This file imports Streamlit at module top, which is only available
when the optional `dashboard` extra is installed (`pip install -e
'.[dashboard]'`). Unit tests cover the state-api/daemon logic and skip
Streamlit when it is unavailable.
"""

from __future__ import annotations

import os
from pathlib import Path

try:
    import streamlit as st
except ImportError as e:  # pragma: no cover
    raise SystemExit(
        "streamlit is not installed. Install with: pip install -e '.[dashboard]'"
    ) from e

from engine.dashboard.state_api import StateAPI


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


@st.cache_resource
def _get_state_api(project_root_str: str) -> StateAPI:
    return StateAPI(Path(project_root_str))


def _sidebar(api: StateAPI) -> None:
    state = api.workflow_state()
    with st.sidebar:
        st.title("KR + US 주식 AI 투자")
        st.caption("로컬 Claude Code 기반 자동화")

        st.subheader("워크플로우 상태")
        st.markdown(f"**Workflow**: `{state.workflow_id or '—'}`")
        st.markdown(f"**Phase**: `{state.current_phase or '—'}`")
        st.markdown(f"**State**: `{state.current_state or '—'}`")
        st.markdown(f"**Trust**: `{state.trust_level or '—'}`")

        if state.kill_switch_state == "ARMED":
            st.success("Kill-switch: ARMED (정상)")
        elif state.kill_switch_state == "TRIGGERED":
            st.error("⚠ Kill-switch: TRIGGERED — 모든 주문 차단")
        else:
            st.warning(f"Kill-switch: {state.kill_switch_state}")

        st.divider()
        st.caption(f"새로고침: {api.snapshot().refreshed_at}")


def _home(api: StateAPI) -> None:
    snap = api.snapshot()
    st.header("Home")

    cols = st.columns(3)
    with cols[0]:
        if snap.pnl is not None:
            st.metric(
                "오늘 PnL",
                f"{snap.pnl.total_pnl:+.2%}",
                f"실현 {snap.pnl.realized_pnl:+.2%} / 미실현 {snap.pnl.unrealized_pnl:+.2%}",
            )
        else:
            st.metric("오늘 PnL", "—")
    with cols[1]:
        st.metric("HITL 대기", f"{len(snap.pending_hitl)}건")
    with cols[2]:
        open_count = sum(1 for c in snap.broker_circuits if c.state == "OPEN")
        st.metric("Broker circuit OPEN", f"{open_count}/{len(snap.broker_circuits)}")

    st.subheader("HITL 대기열")
    if not snap.pending_hitl:
        st.info("대기 중인 HITL 요청이 없습니다.")
    else:
        for card in snap.pending_hitl:
            with st.expander(
                f"{card.request_id} — 남은 시간 {card.timeout_remaining_seconds:.0f}s"
            ):
                st.json(card.payload)
                cap = st.columns(2)
                with cap[0]:
                    st.button(
                        f"Approve / 승인 — {card.request_id}",
                        key=f"approve-{card.request_id}",
                    )
                with cap[1]:
                    st.button(
                        f"Reject / 거부 — {card.request_id}",
                        key=f"reject-{card.request_id}",
                    )

    st.subheader("Broker 상태")
    if snap.broker_circuits:
        st.table(
            [
                {
                    "broker": c.broker,
                    "state": c.state,
                    "failed_5m": c.failed_calls_5m,
                    "total_5m": c.total_calls_5m,
                    "reason": c.reason or "",
                }
                for c in snap.broker_circuits
            ]
        )
    else:
        st.info("Broker 통계가 아직 누적되지 않았습니다.")

    st.subheader("최근 결정 로그")
    if snap.journal_tail.events:
        st.table(
            [
                {"ts": e.ts, "event": e.event}
                for e in snap.journal_tail.events
            ]
        )
    else:
        st.info("오늘 결정 로그가 없습니다.")


def main() -> None:
    st.set_page_config(
        page_title="KR+US 주식 AI 투자",
        page_icon="📈",
        layout="wide",
    )
    api = _get_state_api(str(_project_root()))
    _sidebar(api)
    _home(api)


if __name__ == "__main__":
    main()
