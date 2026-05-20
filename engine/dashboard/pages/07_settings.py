"""Settings page — self-assessment 12-item form (PRD §2)."""

from __future__ import annotations

import os
from pathlib import Path

import streamlit as st
import yaml


def _project_root() -> Path:
    env = os.environ.get("CLAUDE_PROJECT_DIR")
    return Path(env).resolve() if env else Path.cwd().resolve()


SETTINGS_PATH_DEFAULT = "user_profile.yaml"


def _load_or_empty(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def main() -> None:
    project_root = _project_root()
    settings_path = project_root / SETTINGS_PATH_DEFAULT
    current = _load_or_empty(settings_path)

    st.header("Settings — 자가진단 12항")
    st.caption(
        "PRD §2 — 미답 시 default 가정 사용 (`Anthropic Max 20×`, `Windows 11`, "
        "`swing`, `<50 종목`, `L1 Suggest` 등). 답변 시 PRD/workflow 재조정 트리거."
    )

    with st.form("self-assessment"):
        anthropic_plan = st.selectbox(
            "Anthropic 플랜",
            ["Pro", "Max5", "Max20", "API", "혼합"],
            index=2 if not current.get("anthropic_plan") else None,
        )
        os_primary = st.selectbox(
            "주요 OS", ["Windows 11", "macOS", "Linux"], index=0
        )
        pc_uptime = st.selectbox(
            "PC 가용성", ["24h", "trading-hours", "business-hours"], index=1
        )
        frequency = st.selectbox(
            "거래 빈도", ["swing", "day", "midterm", "longterm", "mixed"], index=0
        )
        symbol_count = st.selectbox(
            "종목 수", ["<50", "50-100", "100+"], index=0
        )
        capital_range = st.selectbox(
            "자본 규모",
            ["under-5M", "5-10M", "10-50M", "50-100M", "100M+"],
            index=2,
        )
        autonomy_max = st.selectbox(
            "자율성 최대 단계", ["L0", "L1", "L2", "L3"], index=1
        )
        daily_loss_cap_pct = st.number_input(
            "일일 손실 한도 (%)",
            min_value=0.5,
            max_value=10.0,
            value=2.0,
            step=0.25,
        )
        disk_total_gb = st.number_input(
            "디스크 용량 (GB)",
            min_value=64, max_value=8192, value=512, step=64,
        )
        ram_gb = st.number_input(
            "RAM (GB)",
            min_value=8, max_value=256, value=16, step=8,
        )
        gpu_vram_gb = st.number_input(
            "GPU VRAM (GB) — 로컬 LLM 용",
            min_value=0, max_value=128, value=24, step=4,
        )
        markets = st.multiselect(
            "거래 시장", ["KR", "US"], default=["KR", "US"]
        )

        submitted = st.form_submit_button("저장")
        if submitted:
            new_settings = {
                "anthropic_plan": anthropic_plan,
                "os_primary": os_primary,
                "pc_uptime": pc_uptime,
                "frequency": frequency,
                "symbol_count": symbol_count,
                "capital_range": capital_range,
                "autonomy_max": autonomy_max,
                "daily_loss_cap_pct": daily_loss_cap_pct,
                "storage": {
                    "disk_total_gb": int(disk_total_gb),
                    "ram_gb": int(ram_gb),
                    "gpu_vram_gb": int(gpu_vram_gb),
                },
                "markets_intended": markets,
            }
            settings_path.write_text(
                yaml.safe_dump(new_settings, sort_keys=False, allow_unicode=True),
                encoding="utf-8",
            )
            st.success(f"저장 완료: {settings_path}")


main()
