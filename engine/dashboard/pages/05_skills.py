"""Skills page — 35-entry button grid for L2/L3/L4 skills.

Clicking a button writes a trigger file `.workflow/triggers/{ts}-{skill}.json`
that the L1 daemon picks up. The dashboard never spawns Claude Code
directly; it only emits trigger files.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from pathlib import Path

import streamlit as st


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


_CATEGORIES: dict[str, list[str]] = {
    "Data": [
        "kr-data-fetcher", "us-data-fetcher",
        "kr-fundamentals-fetcher", "us-fundamentals-fetcher",
        "kr-macro-fetcher", "us-macro-fetcher",
    ],
    "Analysis": [
        "thesis-synthesizer", "risk-sizer",
        "regime-classifier", "multi-judge",
    ],
    "Trading": [
        "paper-trader",
        "kr-bracket-simulator",
        "/04-paper-trade-start",
    ],
    "Replay": [
        "/06-replay-quarterly",
        "replay-runner",
    ],
    "Operations": [
        "/07-secret-rotate",
        "/08-dr-mock-drill",
        "/09-kill-switch-test",
        "/12-paper-vs-live-divergence",
    ],
    "Reports": [
        "journal-committer", "cost-tracker",
        "/11-cost-report", "dashboard-html-generator",
    ],
    "System": [
        "/install", "/maintenance",
        "/02-prd-finalize", "/05-live-promote",
    ],
}

# Dangerous skills require explicit confirmation — never dispatched by button alone.
_REQUIRES_CONFIRMATION = {
    "kr-order-router",
    "us-order-router",
    "/09-kill-switch-test",
}


def _emit_trigger(project_root: Path, skill: str) -> Path:
    triggers = project_root / ".workflow" / "triggers"
    triggers.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%dT%H-%M-%S")
    safe = skill.replace("/", "_").lstrip("_")
    name = f"{ts}-{safe}-{uuid.uuid4().hex[:8]}.json"
    path = triggers / name
    body = {
        "skill": skill,
        "requested_at": time.time(),
        "requested_by": "dashboard",
        "session_id": uuid.uuid4().hex,
    }
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(body, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)
    return path


def main() -> None:
    project_root = _project_root()
    st.header("Skills")
    st.caption(
        "버튼 클릭 → `.workflow/triggers/` 트리거 파일 생성 → L1 daemon 이 1초 polling 으로 픽업."
    )
    search = st.text_input("스킬 검색", value="")

    for category, skills in _CATEGORIES.items():
        filtered = [s for s in skills if not search or search.lower() in s.lower()]
        if not filtered:
            continue
        st.subheader(category)
        cols = st.columns(3)
        for i, skill in enumerate(filtered):
            with cols[i % 3]:
                label = f"⚠ {skill}" if skill in _REQUIRES_CONFIRMATION else skill
                if st.button(label, key=f"btn-{category}-{skill}"):
                    if skill in _REQUIRES_CONFIRMATION:
                        st.error(
                            f"`{skill}` 은 HITL 절대 대상. 대시보드 버튼만으로 실행 불가."
                        )
                    else:
                        path = _emit_trigger(project_root, skill)
                        st.success(f"트리거 발급: `{path.name}`")


main()
