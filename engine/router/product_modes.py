"""User-facing product modes.

This module deliberately defines only the modes that should be
**exposed** to the user via `/start`. Infrastructure-rebuild modes (engine
re-generation, agent regeneration, schema overhaul) are NOT defined here.

Structural separation, not filtered hiding: anything reading this module
sees exactly the product surface. Adding a new InfrastructureMode here
would itself be the bug — never do it.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class ProductMode(StrEnum):
    """Exhaustive list of user-facing product modes.

    The membership of this enum is the **single source of truth** for what
    `/start` may resolve to. New product modes go here; nothing else
    changes for the router to learn them.
    """

    DASHBOARD = "dashboard"
    PAPER_TRADE_START = "paper-trade-start"
    LIVE_PROMOTE = "live-promote"
    REPLAY_QUARTERLY = "replay-quarterly"
    COST_REPORT = "cost-report"
    PAPER_VS_LIVE_DIVERGENCE = "paper-vs-live-divergence"
    SECRET_ROTATE = "secret-rotate"  # noqa: S105 (mode identifier, not a credential)
    DR_MOCK_DRILL = "dr-mock-drill"
    KILL_SWITCH_TEST = "kill-switch-test"
    CURRENT_STATE = "current-state"


@dataclass(frozen=True)
class ProductModeSpec:
    """Metadata for one product mode.

    Attributes:
        mode: The enum value.
        label_ko: Korean user-facing label (≤ 30 chars).
        description_ko: One-line Korean description of the outcome.
        trigger_skill: The skill / command the orchestrator dispatches when
            this mode is chosen. The skill resolution itself is in
            agent-dispatch-map.yaml; this string is the value the router
            writes into the trigger file.
        requires_workflow_running: True if the mode assumes an already-
            initialized state.yaml (e.g. CURRENT_STATE). False if it can
            run from scratch.
        confirmation_required: True for destructive / irreversible modes
            (`KILL_SWITCH_TEST`, `LIVE_PROMOTE`, `SECRET_ROTATE`). The
            onboarding screen surfaces an extra "are you sure?" gate.
    """

    mode: ProductMode
    label_ko: str
    description_ko: str
    trigger_skill: str
    requires_workflow_running: bool = False
    confirmation_required: bool = False
    aliases_ko: tuple[str, ...] = field(default_factory=tuple)
    aliases_en: tuple[str, ...] = field(default_factory=tuple)


# Canonical registry — order matters: this is the user-facing menu order.
PRODUCT_MODE_REGISTRY: tuple[ProductModeSpec, ...] = (
    ProductModeSpec(
        mode=ProductMode.DASHBOARD,
        label_ko="대시보드 열기",
        description_ko="Streamlit 대시보드를 localhost:8501 에 띄웁니다.",
        trigger_skill="dashboard-start",
        aliases_ko=("대시보드", "보드", "UI", "스트림릿"),
        aliases_en=("dashboard", "ui", "streamlit"),
    ),
    ProductModeSpec(
        mode=ProductMode.PAPER_TRADE_START,
        label_ko="페이퍼 트레이딩 시작",
        description_ko="Phase 1 (Paper-Trading) 워크플로우 진입. 실거래 X.",
        trigger_skill="/04-paper-trade-start",
        aliases_ko=("페이퍼", "모의투자", "데모", "종이거래"),
        aliases_en=("paper", "demo", "simulation"),
    ),
    ProductModeSpec(
        mode=ProductMode.LIVE_PROMOTE,
        label_ko="라이브 승급 검토",
        description_ko="Phase 2 → 3 승급 기준 평가. HITL 명시 승인 필요.",
        trigger_skill="/05-live-promote",
        requires_workflow_running=True,
        confirmation_required=True,
        aliases_ko=("라이브", "실거래", "승급", "프로모션"),
        aliases_en=("live", "promote", "real"),
    ),
    ProductModeSpec(
        mode=ProductMode.REPLAY_QUARTERLY,
        label_ko="분기 리플레이",
        description_ko="4 시나리오 (GFC / COVID / 2022 / JPY) 분기 회귀 실행.",
        trigger_skill="/06-replay-quarterly",
        aliases_ko=("리플레이", "재현", "백테스트", "시나리오"),
        aliases_en=("replay", "backtest", "scenario"),
    ),
    ProductModeSpec(
        mode=ProductMode.COST_REPORT,
        label_ko="비용 리포트",
        description_ko="LLM + broker fee + data API 일/주/월 누적 비용.",
        trigger_skill="/11-cost-report",
        aliases_ko=("비용", "사용량", "리포트"),
        aliases_en=("cost", "usage", "report"),
    ),
    ProductModeSpec(
        mode=ProductMode.PAPER_VS_LIVE_DIVERGENCE,
        label_ko="페이퍼 ↔ 라이브 차이",
        description_ko="Paper 와 Live divergence 측정 (Phase 3 승급 게이트).",
        trigger_skill="/12-paper-vs-live-divergence",
        requires_workflow_running=True,
        # Multi-token aliases must appear in order before any single-token
        # alias they overlap with. Recognition sorts longest-first.
        aliases_ko=(
            "페이퍼 라이브 비교",
            "페이퍼 라이브",
            "paper live",
            "차이",
            "비교",
            "디버전스",
        ),
        aliases_en=("paper vs live", "divergence", "compare", "diff"),
    ),
    ProductModeSpec(
        mode=ProductMode.SECRET_ROTATE,
        label_ko="시크릿 회전",
        description_ko="분기 시크릿 rotation runbook (sops + OS keyring).",
        trigger_skill="/07-secret-rotate",
        confirmation_required=True,
        aliases_ko=("시크릿", "비밀키", "회전", "로테이션"),
        aliases_en=("secret", "rotation", "key", "credential"),
    ),
    ProductModeSpec(
        mode=ProductMode.DR_MOCK_DRILL,
        label_ko="재해 복구 모의 훈련",
        description_ko="RPO 5m / RTO 30m mock drill (분기 의무).",
        trigger_skill="/08-dr-mock-drill",
        aliases_ko=("재해", "복구", "훈련", "드릴"),
        aliases_en=("drill", "dr", "recovery", "disaster"),
    ),
    ProductModeSpec(
        mode=ProductMode.KILL_SWITCH_TEST,
        label_ko="킬 스위치 모의 (비파괴)",
        description_ko="Kill switch 발동 → 해제 사이클을 paper 환경에서 시연.",
        trigger_skill="/09-kill-switch-test",
        confirmation_required=True,
        aliases_ko=("킬스위치", "정지", "차단"),
        aliases_en=("kill", "halt", "stop", "switch"),
    ),
    ProductModeSpec(
        mode=ProductMode.CURRENT_STATE,
        label_ko="현재 상태 조회",
        description_ko="state.yaml 의 phase / state / trust / kill-switch 출력.",
        trigger_skill="current-state",
        requires_workflow_running=True,
        aliases_ko=("상태", "현재", "스테이트"),
        aliases_en=("status", "state", "where", "now"),
    ),
)


_BY_MODE: dict[ProductMode, ProductModeSpec] = {
    spec.mode: spec for spec in PRODUCT_MODE_REGISTRY
}


def spec_for(mode: ProductMode) -> ProductModeSpec:
    """Return the spec for a product mode."""
    return _BY_MODE[mode]
