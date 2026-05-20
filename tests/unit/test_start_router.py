"""Tests for engine.router.start_router."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine.router import (
    InfrastructureModeRequestedError,
    Onboarding,
    ProductMode,
    RouteAction,
    StartRouter,
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / ".workflow").mkdir()
    return tmp_path


# --------------------------------------------------------------- Dispatch path


def test_route_dispatches_clear_intent(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("페이퍼 트레이딩 시작")
    assert result.action is RouteAction.DISPATCH
    assert result.mode is ProductMode.PAPER_TRADE_START
    assert result.trigger_path is not None
    assert result.trigger_path.exists()
    body = json.loads(result.trigger_path.read_text(encoding="utf-8"))
    assert body["product_mode"] == ProductMode.PAPER_TRADE_START.value
    assert body["skill"].startswith("/04-paper")


def test_route_dispatches_status_query(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("status")
    assert result.action is RouteAction.DISPATCH
    assert result.mode is ProductMode.CURRENT_STATE


def test_route_dispatch_emits_atomic_trigger(project: Path) -> None:
    """No `.json.tmp` should linger after a dispatch."""
    router = StartRouter(project)
    router.route("dashboard")
    tmps = list((project / ".workflow" / "triggers").glob("*.tmp"))
    assert tmps == []


# --------------------------------------------------------------- Onboarding path


def test_route_under_specified_intent_falls_to_onboarding(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("시작하자")
    assert result.action is RouteAction.ONBOARDING
    assert result.onboarding is not None
    assert isinstance(result.onboarding, Onboarding)
    assert len(result.onboarding.options) == 10


def test_onboarding_includes_all_product_modes(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("start")
    assert result.onboarding is not None
    mode_set = {opt.mode for opt in result.onboarding.options}
    assert mode_set == set(ProductMode)


def test_onboarding_includes_no_infrastructure_label(project: Path) -> None:
    """Onboarding labels must not mention infrastructure / rebuild."""
    router = StartRouter(project)
    result = router.route("시작")
    assert result.onboarding is not None
    bad = ("infrastructure", "rebuild", "재빌드", "재구축", "regenerate")
    for opt in result.onboarding.options:
        blob = (opt.label_ko + " " + opt.description_ko).lower()
        for tok in bad:
            assert tok.lower() not in blob


def test_empty_command_falls_to_onboarding(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("")
    assert result.action is RouteAction.ONBOARDING


# --------------------------------------------------------------- Confirmation gate


def test_dangerous_mode_requires_confirmation(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("라이브 승급")
    assert result.action is RouteAction.NEEDS_CONFIRMATION
    assert result.mode is ProductMode.LIVE_PROMOTE
    assert result.trigger_path is None
    # No trigger file was emitted on the unconfirmed pass.
    assert list((project / ".workflow" / "triggers").glob("*.json")) == []


def test_dangerous_mode_with_confirmed_flag_dispatches(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("라이브 승급", confirmed=True)
    assert result.action is RouteAction.DISPATCH
    assert result.trigger_path is not None
    assert result.trigger_path.exists()


def test_kill_switch_test_requires_confirmation(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("kill switch test")
    assert result.action is RouteAction.NEEDS_CONFIRMATION


def test_secret_rotate_requires_confirmation(project: Path) -> None:
    router = StartRouter(project)
    result = router.route("secret rotate")
    assert result.action is RouteAction.NEEDS_CONFIRMATION


# --------------------------------------------------------------- Infrastructure refusal


@pytest.mark.parametrize(
    "command",
    [
        "infrastructure rebuild",
        "재빌드해줘",
        "engine 재구축",
        "regenerate agents",
        "rebuild the engine",
    ],
)
def test_infrastructure_command_raises(project: Path, command: str) -> None:
    router = StartRouter(project)
    with pytest.raises(InfrastructureModeRequestedError) as excinfo:
        router.route(command)
    assert "재빌드" in str(excinfo.value) or "Infrastructure" in str(excinfo.value)
    # And no trigger was emitted.
    assert list((project / ".workflow" / "triggers").glob("*.json")) == []


# --------------------------------------------------------------- Static helpers


def test_list_product_modes_matches_enum() -> None:
    modes = set(StartRouter.list_product_modes())
    assert modes == set(ProductMode)


def test_no_route_method_yields_infrastructure_mode(project: Path) -> None:
    """Even constructing every conceivable dispatch result, no infrastructure leaks."""
    router = StartRouter(project)
    for command in (
        "dashboard", "페이퍼 시작", "라이브 승급", "replay", "cost",
        "divergence", "secret rotate", "drill", "kill switch test",
        "status", "시작하자", "",
    ):
        try:
            result = router.route(command, confirmed=True)
        except InfrastructureModeRequestedError:
            continue
        if result.mode is not None:
            assert result.mode in set(ProductMode)


# --------------------------------------------------------------- Custom emitter (DI)


def test_custom_trigger_emitter_is_used(project: Path) -> None:
    captured: list[Path] = []

    def emitter(triggers_dir, spec):
        triggers_dir.mkdir(parents=True, exist_ok=True)
        p = triggers_dir / "fixed-name.json"
        p.write_text("{}", encoding="utf-8")
        captured.append(p)
        return p

    router = StartRouter(project, trigger_emitter=emitter)
    result = router.route("dashboard")
    assert result.trigger_path is not None
    assert result.trigger_path.name == "fixed-name.json"
    assert captured == [result.trigger_path]
