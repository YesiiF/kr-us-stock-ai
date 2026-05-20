"""Tests for engine.ops.promotion_gate — PromotionGateChecker."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine.ops._base import OpsError
from engine.ops.promotion_gate import PromotionGateChecker, PromotionInputs

# --------------------------------------------------------------------------
# Phase 1 -> 2
# --------------------------------------------------------------------------


def test_phase_1_eligible_when_all_criteria_pass() -> None:
    report = PromotionGateChecker().check(
        1,
        PromotionInputs(paper_days=92, schema_rate=0.994, paper_backtest_gap=0.32),
    )
    assert report.next_phase == 2
    assert report.eligible is True
    assert report.criteria["all_pass"] is True


def test_phase_1_blocked_when_paper_window_too_short() -> None:
    report = PromotionGateChecker().check(
        1,
        PromotionInputs(paper_days=40, schema_rate=0.994, paper_backtest_gap=0.32),
    )
    assert report.eligible is False
    assert report.criteria["paper_days"]["passed"] is False


# --------------------------------------------------------------------------
# Phase 2 -> 3
# --------------------------------------------------------------------------


def test_phase_2_eligible_when_all_criteria_pass() -> None:
    report = PromotionGateChecker().check(
        2,
        PromotionInputs(
            live_paper_divergence=0.18, calibration_ece=0.07, latest_replay_pass=True
        ),
    )
    assert report.next_phase == 3
    assert report.eligible is True


def test_phase_2_blocked_when_replay_failed() -> None:
    report = PromotionGateChecker().check(
        2,
        PromotionInputs(
            live_paper_divergence=0.18, calibration_ece=0.07, latest_replay_pass=False
        ),
    )
    assert report.eligible is False
    assert report.criteria["latest_replay_pass"]["passed"] is False


# --------------------------------------------------------------------------
# Phase 3 + errors
# --------------------------------------------------------------------------


def test_phase_3_is_terminal() -> None:
    report = PromotionGateChecker().check(3, PromotionInputs())
    assert report.next_phase is None
    assert report.eligible is False


def test_invalid_phase_rejected() -> None:
    with pytest.raises(OpsError, match="must be 1, 2, or 3"):
        PromotionGateChecker().check(7, PromotionInputs())


def test_run_writes_promotion_yaml(tmp_path: Path) -> None:
    path = PromotionGateChecker().run(
        1,
        PromotionInputs(paper_days=92, schema_rate=0.994, paper_backtest_gap=0.32),
        tmp_path / "outputs",
        date="2026-05-19",
    )
    assert path.name == "promotion-2026-05-19.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc["current_phase"] == 1
    assert doc["eligible"] is True
    assert "confirm" in doc["notes"]
