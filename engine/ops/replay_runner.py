"""Quarterly replay runner (F-4 ops layer).

Evaluates the four mandatory replay scenarios (GFC 2008-09, COVID 2020-02,
the 2022 bear, the 2024-08-05 JPY carry unwind) against pass criteria and
aggregates a summary. A failing quarter recommends a Phase-2 -> Phase-1
demotion (which the user confirms).

Running the historical backtest is a seam: this module evaluates the
``ScenarioResult`` values an operator-supplied backtest engine produces.
The deterministic part — criteria evaluation and aggregation — lives here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from engine.ops._base import write_yaml

#: The four mandatory replay scenarios.
SCENARIOS = ("GFC_2008_09", "COVID_2020_02", "BEAR_2022", "JPY_CARRY_2024_08")


@dataclass(frozen=True)
class ScenarioResult:
    """Measured outcome of one replayed scenario."""

    scenario: str
    schema_rate: float
    paper_backtest_gap: float
    sharpe: float
    max_drawdown: float
    kill_switch_freq: float


@dataclass(frozen=True)
class ReplayCriteria:
    """Pass thresholds for a replay run."""

    min_schema_rate: float = 0.99
    max_paper_backtest_gap: float = 0.5
    sharpe_baseline: float = 0.0
    max_drawdown_limit: float = 0.25
    kill_switch_freq_expected: float = 1.0
    kill_switch_freq_sigma: float = 1.0


@dataclass
class ScenarioVerdict:
    """Pass/fail verdict for one scenario with the reasons for any failure."""

    scenario: str
    passed: bool
    failures: list[str] = field(default_factory=list)

    def to_document(self) -> dict[str, Any]:
        """Render the per-scenario ``{scenario}.yaml`` document."""
        return {
            "scenario": self.scenario,
            "passed": self.passed,
            "failures": self.failures,
        }


@dataclass
class ReplaySummary:
    """Aggregate verdict across all replayed scenarios."""

    quarter: str
    verdicts: list[ScenarioVerdict]
    all_pass: bool
    demotion_recommended: bool

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``summary.yaml`` document."""
        return {
            "quarter": self.quarter,
            "scenario_count": len(self.verdicts),
            "all_pass": self.all_pass,
            "demotion_recommended": self.demotion_recommended,
            "scenarios": {v.scenario: v.passed for v in self.verdicts},
        }


class ReplayRunner:
    """Evaluates replay scenario results against pass criteria."""

    def evaluate(
        self,
        quarter: str,
        results: list[ScenarioResult],
        criteria: ReplayCriteria | None = None,
    ) -> ReplaySummary:
        """Score every scenario result and aggregate a quarterly summary."""
        crit = criteria or ReplayCriteria()
        verdicts = [self._verdict(r, crit) for r in results]
        all_pass = bool(verdicts) and all(v.passed for v in verdicts)
        return ReplaySummary(
            quarter=quarter,
            verdicts=verdicts,
            all_pass=all_pass,
            demotion_recommended=not all_pass,
        )

    def run(
        self,
        quarter: str,
        results: list[ScenarioResult],
        output_dir: Path,
        *,
        criteria: ReplayCriteria | None = None,
    ) -> Path:
        """Evaluate and write per-scenario YAMLs plus ``summary.yaml``.

        Returns:
            The path of the written ``summary.yaml``.
        """
        summary = self.evaluate(quarter, results, criteria)
        replay_dir = output_dir / f"replay-{quarter}"
        for verdict in summary.verdicts:
            write_yaml(verdict.to_document(), replay_dir / f"{verdict.scenario}.yaml")
        return write_yaml(summary.to_document(), replay_dir / "summary.yaml")

    @staticmethod
    def _verdict(result: ScenarioResult, crit: ReplayCriteria) -> ScenarioVerdict:
        """Check one scenario result against every criterion."""
        failures: list[str] = []
        if result.schema_rate < crit.min_schema_rate:
            failures.append(
                f"schema_rate {result.schema_rate:.3f} < {crit.min_schema_rate}"
            )
        if result.paper_backtest_gap > crit.max_paper_backtest_gap:
            failures.append(
                f"paper_backtest_gap {result.paper_backtest_gap:.3f} "
                f"> {crit.max_paper_backtest_gap}"
            )
        if result.sharpe <= crit.sharpe_baseline:
            failures.append(
                f"sharpe {result.sharpe:.3f} <= baseline {crit.sharpe_baseline}"
            )
        if result.max_drawdown >= crit.max_drawdown_limit:
            failures.append(
                f"max_drawdown {result.max_drawdown:.3f} >= limit "
                f"{crit.max_drawdown_limit}"
            )
        deviation = abs(result.kill_switch_freq - crit.kill_switch_freq_expected)
        if deviation > crit.kill_switch_freq_sigma:
            failures.append(
                f"kill_switch_freq {result.kill_switch_freq:.2f} outside "
                f"{crit.kill_switch_freq_expected}±{crit.kill_switch_freq_sigma}"
            )
        return ScenarioVerdict(
            scenario=result.scenario, passed=not failures, failures=failures
        )
