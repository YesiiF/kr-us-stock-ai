"""Replay page — quarterly 4-scenario results summary."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st
import yaml


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


def _list_quarters(outputs_dir: Path) -> list[Path]:
    return sorted(outputs_dir.glob("replay-*"))


def main() -> None:
    outputs = _project_root() / "outputs"
    st.header("Replay")
    quarters = _list_quarters(outputs)
    if not quarters:
        st.info("아직 실행된 분기 replay 결과가 없습니다. (Phase 6 — `/06-replay-quarterly`)")
        return
    options = [q.name for q in quarters]
    selected = st.selectbox("분기 선택", options=options, index=len(options) - 1)
    summary_path = outputs / selected / "summary.yaml"
    if not summary_path.exists():
        st.warning(f"summary.yaml 이 {selected} 에 없습니다.")
        return
    try:
        data = yaml.safe_load(summary_path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        st.error(f"YAML parse error: {e}")
        return
    st.json(data)


main()
