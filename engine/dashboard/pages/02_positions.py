"""Positions page — current open positions per market."""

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
    st.header("Positions")

    rows = api.positions()
    if not rows:
        st.info("열려있는 포지션이 없습니다 (또는 positions-*.yaml 산출 전).")
        return
    st.table(
        [
            {
                "ticker": r.ticker,
                "market": r.market,
                "quantity": r.quantity,
                "avg_cost": r.avg_cost,
                "current": r.current_price if r.current_price is not None else "—",
                "unrealized_pnl": r.unrealized_pnl if r.unrealized_pnl is not None else "—",
                "paper": "✓" if r.paper else "",
            }
            for r in rows
        ]
    )


main()
