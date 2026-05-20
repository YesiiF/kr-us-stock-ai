"""Onboarding screen — the very first user-facing surface after `/start`.

When the user's intent is under-specified (verb but no subject, or no
verb at all), the router falls back to onboarding: a short list of
product modes with one-line descriptions. The screen is **routing logic
output**, not just UI: it explicitly enumerates the set of next-step
choices the user may take, ordered by `PRODUCT_MODE_REGISTRY`.

The onboarding output is **deterministic** and built from
`PRODUCT_MODE_REGISTRY` alone. By construction, infrastructure modes
are absent — `ProductMode` doesn't include them.
"""

from __future__ import annotations

from dataclasses import dataclass

from engine.router.product_modes import (
    PRODUCT_MODE_REGISTRY,
    ProductMode,
    ProductModeSpec,
)


@dataclass(frozen=True)
class OnboardingOption:
    """One choice shown on the onboarding screen."""

    mode: ProductMode
    label_ko: str
    description_ko: str
    confirmation_required: bool
    requires_workflow_running: bool


@dataclass(frozen=True)
class Onboarding:
    """The full onboarding payload returned by the router."""

    title_ko: str
    intro_ko: str
    options: tuple[OnboardingOption, ...]

    @staticmethod
    def default() -> Onboarding:
        return Onboarding(
            title_ko="실행 모드를 선택하세요",
            intro_ko=(
                "각 항목은 선택 시 즉시 트리거 파일을 발급해 워크플로우를 진입시킵니다. "
                "확정적이지 않다면 '대시보드 열기' 로 시작해도 좋습니다."
            ),
            options=tuple(_make_option(spec) for spec in PRODUCT_MODE_REGISTRY),
        )

    def find(self, mode: ProductMode) -> OnboardingOption:
        """Return the option for a mode (KeyError-equivalent if absent)."""
        for opt in self.options:
            if opt.mode is mode:
                return opt
        # Should never happen — PRODUCT_MODE_REGISTRY is exhaustive.
        raise KeyError(mode)


def _make_option(spec: ProductModeSpec) -> OnboardingOption:
    return OnboardingOption(
        mode=spec.mode,
        label_ko=spec.label_ko,
        description_ko=spec.description_ko,
        confirmation_required=spec.confirmation_required,
        requires_workflow_running=spec.requires_workflow_running,
    )
