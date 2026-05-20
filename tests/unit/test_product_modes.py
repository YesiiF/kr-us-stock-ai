"""Tests for engine.router.product_modes."""

from __future__ import annotations

import dataclasses

import pytest

from engine.router.product_modes import (
    PRODUCT_MODE_REGISTRY,
    ProductMode,
    ProductModeSpec,
    spec_for,
)


def test_registry_is_exhaustive_for_enum() -> None:
    """Every ProductMode enum value must have a registry entry, no extras."""
    enum_values = set(ProductMode)
    registry_values = {s.mode for s in PRODUCT_MODE_REGISTRY}
    assert enum_values == registry_values


def test_registry_order_stable() -> None:
    """The registry must be a tuple (immutable order)."""
    assert isinstance(PRODUCT_MODE_REGISTRY, tuple)
    # Dashboard is conventionally first for the onboarding screen.
    assert PRODUCT_MODE_REGISTRY[0].mode is ProductMode.DASHBOARD


def test_spec_for_returns_correct_spec() -> None:
    s = spec_for(ProductMode.PAPER_TRADE_START)
    assert s.mode is ProductMode.PAPER_TRADE_START
    assert s.trigger_skill.startswith("/04-paper")


def test_specs_have_korean_label_and_description() -> None:
    """Every spec must have a non-empty Korean label and description."""
    for spec in PRODUCT_MODE_REGISTRY:
        assert spec.label_ko.strip()
        assert spec.description_ko.strip()
        # The label must be a reasonable length.
        assert len(spec.label_ko) <= 30


def test_dangerous_modes_require_confirmation() -> None:
    dangerous = {
        ProductMode.LIVE_PROMOTE,
        ProductMode.KILL_SWITCH_TEST,
        ProductMode.SECRET_ROTATE,
    }
    for spec in PRODUCT_MODE_REGISTRY:
        if spec.mode in dangerous:
            assert spec.confirmation_required is True
        else:
            assert spec.confirmation_required is False


def test_no_infrastructure_leakage_anywhere() -> None:
    """No registry field may mention 'infrastructure', 'rebuild', '재빌드'."""
    bad = ("infrastructure", "rebuild", "재빌드", "재구축", "regenerate")
    for spec in PRODUCT_MODE_REGISTRY:
        blob = " ".join(
            [
                spec.mode.value,
                spec.label_ko,
                spec.description_ko,
                spec.trigger_skill,
                *spec.aliases_ko,
                *spec.aliases_en,
            ]
        ).lower()
        for token in bad:
            assert token.lower() not in blob, (
                f"{spec.mode.value} accidentally mentions {token!r}"
            )


def test_no_enum_member_implies_infrastructure() -> None:
    """ProductMode enum value names must not imply infrastructure rebuild."""
    bad = ("INFRA", "REBUILD", "REGENERATE", "BOOTSTRAP", "INSTALL")
    for m in ProductMode:
        for tok in bad:
            assert tok not in m.name


def test_trigger_skills_are_unique() -> None:
    skills = [s.trigger_skill for s in PRODUCT_MODE_REGISTRY]
    assert len(skills) == len(set(skills))


def test_specs_are_frozen() -> None:
    """ProductModeSpec dataclass is frozen — attempts to mutate raise."""
    spec = PRODUCT_MODE_REGISTRY[0]
    with pytest.raises(dataclasses.FrozenInstanceError):
        spec.label_ko = "altered"  # type: ignore[misc]


def test_spec_for_is_total() -> None:
    """spec_for must succeed for every ProductMode."""
    for m in ProductMode:
        s = spec_for(m)
        assert isinstance(s, ProductModeSpec)
