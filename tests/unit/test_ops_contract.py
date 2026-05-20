"""Integration: F-4 contracts verify real ops artifacts (V0/V1/V2)."""

from __future__ import annotations

import shutil
from pathlib import Path

from engine.contracts import ContractLoader
from engine.ops.cost_tracker import CostInputs, CostTracker
from engine.ops.dr_drill import DrMockDrillRunner, StageResult
from engine.ops.promotion_gate import PromotionGateChecker, PromotionInputs
from engine.ops.replay_runner import ReplayRunner, ScenarioResult
from engine.run_verification import VerificationRunner

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_SCHEMAS = (
    "cost.schema.json",
    "replay-summary.schema.json",
    "dr-drill.schema.json",
    "promotion.schema.json",
)


def _isolated_root(tmp_path: Path) -> Path:
    (tmp_path / "contracts").mkdir()
    for name in _SCHEMAS:
        shutil.copy(_PROJECT_ROOT / "contracts" / name, tmp_path / "contracts" / name)
    return tmp_path


def _good_scenario(name: str) -> ScenarioResult:
    return ScenarioResult(name, 0.995, 0.3, 1.2, 0.12, 1.0)


def test_f4_contracts_pass_against_real_artifacts(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    outputs = root / "outputs"
    loader = ContractLoader(_PROJECT_ROOT / "contracts")
    runner = VerificationRunner(root)

    # cost-tracker
    CostTracker().run(
        CostInputs(anthropic_input_tokens=100_000),
        outputs, date="2026-05-19",
    )
    cost = runner.run_all(loader.load("cost-tracker"))
    assert cost.passed, cost.failed_layers

    # replay-quarterly
    ReplayRunner().run(
        "2026-Q2",
        [_good_scenario("GFC_2008_09"), _good_scenario("COVID_2020_02")],
        outputs,
    )
    replay = runner.run_all(loader.load("replay-quarterly"))
    assert replay.passed, replay.failed_layers

    # dr-mock-drill
    DrMockDrillRunner().run(
        "2026-Q2",
        [StageResult(i + 1, f"stage_{i + 1}", 200.0, "PASS") for i in range(6)],
        outputs,
        actual_rpo_seconds=250.0,
    )
    drill = runner.run_all(loader.load("dr-mock-drill"))
    assert drill.passed, drill.failed_layers

    # phase-promotion-gate
    PromotionGateChecker().run(
        1,
        PromotionInputs(paper_days=92, schema_rate=0.994, paper_backtest_gap=0.32),
        outputs,
        date="2026-05-19",
    )
    promotion = runner.run_all(loader.load("phase-promotion-gate"))
    assert promotion.passed, promotion.failed_layers
