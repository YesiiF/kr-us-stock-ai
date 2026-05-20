"""Journal page — append-only decision log viewer."""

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
    st.header("Journal")
    days = st.slider("기간 (일)", 1, 30, 7)
    limit = st.slider("최대 표시", 50, 5000, 500, step=50)
    events = api.historical_journal(days=days)[:limit]
    if not events:
        st.info("결정 로그가 없습니다.")
        return
    st.caption(f"{len(events)}개 이벤트 (최근 {days}일)")
    st.table(
        [
            {"ts": e.ts, "event": e.event, **e.payload}
            for e in events
        ]
    )


main()
