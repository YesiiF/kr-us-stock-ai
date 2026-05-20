"""Tests for engine.ops.replay_runner + engine.ops.dr_drill."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine.ops._base import OpsError
from engine.ops.dr_drill import DrMockDrillRunner, StageResult
from engine.ops.replay_runner import (
    ReplayCriteria,
    ReplayRunner,
    ScenarioResult,
)


def _good(scenario: str) -> ScenarioResult:
    return ScenarioResult(
        scenario=scenario, schema_rate=0.995, paper_backtest_gap=0.3,
        sharpe=1.2, max_drawdown=0.12, kill_switch_freq=1.0,
    )


# --------------------------------------------------------------------------
# ReplayRunner
# --------------------------------------------------------------------------


def test_replay_all_scenarios_pass() -> None:
    results = [_good(s) for s in ("GFC_2008_09", "COVID_2020_02")]
    summary = ReplayRunner().evaluate("2026-Q2", results)
    assert summary.all_pass is True
    assert summary.demotion_recommended is False


def test_replay_failing_scenario_recommends_demotion() -> None:
    results = [
        _good("GFC_2008_09"),
        ScenarioResult("COVID_2020_02", 0.90, 0.3, 1.2, 0.12, 1.0),  # schema < 99%
    ]
    summary = ReplayRunner().evaluate("2026-Q2", results)
    assert summary.all_pass is False
    assert summary.demotion_recommended is True
    failed = next(v for v in summary.verdicts if v.scenario == "COVID_2020_02")
    assert any("schema_rate" in f for f in failed.failures)


def test_replay_flags_each_failing_criterion() -> None:
    bad = ScenarioResult("BEAR_2022", 0.99, 0.9, -0.1, 0.40, 9.0)
    verdict = ReplayRunner().evaluate("2026-Q2", [bad]).verdicts[0]
    joined = " ".join(verdict.failures)
    assert "paper_backtest_gap" in joined
    assert "sharpe" in joined
    assert "max_drawdown" in joined
    assert "kill_switch_freq" in joined


def test_replay_empty_results_is_not_a_pass() -> None:
    summary = ReplayRunner().evaluate("2026-Q2", [])
    assert summary.all_pass is False


def test_replay_run_writes_scenario_and_summary_files(tmp_path: Path) -> None:
    results = [_good("GFC_2008_09"), _good("COVID_2020_02")]
    summary_path = ReplayRunner().run("2026-Q2", results, tmp_path / "outputs")
    assert summary_path.name == "summary.yaml"
    assert summary_path.parent.name == "replay-2026-Q2"
    assert (summary_path.parent / "GFC_2008_09.yaml").exists()
    doc = yaml.safe_load(summary_path.read_text(encoding="utf-8"))
    assert doc["all_pass"] is True


def test_replay_custom_criteria_applied() -> None:
    # A scenario that passes default sharpe baseline 0 but fails a raised one.
    result = ScenarioResult("BEAR_2022", 0.99, 0.3, 0.5, 0.10, 1.0)
    crit = ReplayCriteria(sharpe_baseline=1.0)
    assert ReplayRunner().evaluate("q", [result], crit).all_pass is False


# --------------------------------------------------------------------------
# DrMockDrillRunner
# --------------------------------------------------------------------------


def _stages(durations: list[float], *, all_pass: bool = True) -> list[StageResult]:
    return [
        StageResult(i + 1, f"stage_{i + 1}", d, "PASS" if all_pass else "FAIL")
        for i, d in enumerate(durations)
    ]


def test_dr_drill_passes_within_targets() -> None:
    report = DrMockDrillRunner().evaluate(
        "2026-Q2", _stages([250, 260, 240, 280, 300, 290]),
        actual_rpo_seconds=280,
    )
    assert report.passed is True
    assert report.actual_rto_seconds == 1620


def test_dr_drill_fails_when_rto_exceeds_target() -> None:
    report = DrMockDrillRunner().evaluate(
        "2026-Q2", _stages([400, 400, 400, 400, 400, 400]),  # 2400 > 1800
        actual_rpo_seconds=280,
    )
    assert report.passed is False


def test_dr_drill_fails_on_rpo_breach_or_stage_failure() -> None:
    over_rpo = DrMockDrillRunner().evaluate(
        "2026-Q2", _stages([100] * 6), actual_rpo_seconds=600,
    )
    assert over_rpo.passed is False
    stage_fail = DrMockDrillRunner().evaluate(
        "2026-Q2", _stages([100] * 6, all_pass=False), actual_rpo_seconds=100,
    )
    assert stage_fail.passed is False


def test_dr_drill_rejects_empty_stages() -> None:
    with pytest.raises(OpsError, match="at least one stage"):
        DrMockDrillRunner().evaluate("2026-Q2", [], actual_rpo_seconds=100)


def test_dr_drill_run_writes_yaml(tmp_path: Path) -> None:
    path = DrMockDrillRunner().run(
        "2026-Q2", _stages([200] * 6), tmp_path / "outputs", actual_rpo_seconds=250,
    )
    assert path.name == "dr-drill-2026-Q2.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc["pass"] is True
    assert len(doc["stages"]) == 6
