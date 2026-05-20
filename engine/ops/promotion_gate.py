"""Phase-promotion gate checker (F-4 ops layer).

Evaluates whether the current phase may be promoted:

* Phase 1 -> 2: >= 90 paper days, schema rate >= 99%, paper-backtest gap <= 0.5.
* Phase 2 -> 3: live-paper divergence <= 25% (8w MA), calibration ECE <= 0.10
  (4w), and the latest quarterly replay passed.

Promotion is **never** automatic — eligibility is reported; the user must
confirm the promotion on the dashboard.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engine.ops._base import OpsError, write_yaml


@dataclass(frozen=True)
class PromotionInputs:
    """Measured inputs for a promotion check.

    Phase 1->2 uses ``paper_days`` / ``schema_rate`` / ``paper_backtest_gap``;
    Phase 2->3 uses ``live_paper_divergence`` / ``calibration_ece`` /
    ``latest_replay_pass``.
    """

    paper_days: int = 0
    schema_rate: float = 0.0
    paper_backtest_gap: float = 1.0
    live_paper_divergence: float = 1.0
    calibration_ece: float = 1.0
    latest_replay_pass: bool = False


@dataclass
class PromotionReport:
    """The outcome of a promotion-gate check."""

    current_phase: int
    next_phase: int | None
    eligible: bool
    criteria: dict[str, Any]
    notes: str

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``promotion-{date}.yaml`` document."""
        return {
            "current_phase": self.current_phase,
            "next_phase": self.next_phase,
            "eligible": self.eligible,
            "criteria": self.criteria,
            "notes": self.notes,
        }


class PromotionGateChecker:
    """Evaluates phase-promotion eligibility."""

    def check(self, current_phase: int, inputs: PromotionInputs) -> PromotionReport:
        """Evaluate promotion eligibility for ``current_phase``.

        Raises:
            OpsError: If ``current_phase`` is not 1, 2, or 3.
        """
        if current_phase not in (1, 2, 3):
            raise OpsError(
                f"current_phase must be 1, 2, or 3; got {current_phase}",
                context={"current_phase": current_phase},
            )
        if current_phase == 3:
            return PromotionReport(
                current_phase=3,
                next_phase=None,
                eligible=False,
                criteria={"all_pass": False},
                notes="Phase 3 is the terminal phase; no further promotion.",
            )
        if current_phase == 1:
            checks = self._phase_1_to_2(inputs)
            next_phase = 2
        else:
            checks = self._phase_2_to_3(inputs)
            next_phase = 3
        all_pass = all(c["passed"] for c in checks.values())
        criteria: dict[str, Any] = dict(checks)
        criteria["all_pass"] = all_pass
        notes = (
            "All criteria pass; user must confirm promotion via the dashboard."
            if all_pass
            else "One or more criteria failed; promotion blocked."
        )
        return PromotionReport(
            current_phase=current_phase,
            next_phase=next_phase,
            eligible=all_pass,
            criteria=criteria,
            notes=notes,
        )

    def run(
        self,
        current_phase: int,
        inputs: PromotionInputs,
        output_dir: Path,
        *,
        date: str,
    ) -> Path:
        """Evaluate and write ``promotion-{date}.yaml``.

        Returns:
            The path of the written promotion YAML.
        """
        report = self.check(current_phase, inputs)
        return write_yaml(report.to_document(), output_dir / f"promotion-{date}.yaml")

    @staticmethod
    def _phase_1_to_2(inputs: PromotionInputs) -> dict[str, dict[str, Any]]:
        """Build the Phase 1 -> 2 criterion checks."""
        return {
            "paper_days": _ge(inputs.paper_days, 90),
            "schema_rate": _ge(inputs.schema_rate, 0.99),
            "paper_backtest_gap": _le(inputs.paper_backtest_gap, 0.5),
        }

    @staticmethod
    def _phase_2_to_3(inputs: PromotionInputs) -> dict[str, dict[str, Any]]:
        """Build the Phase 2 -> 3 criterion checks."""
        return {
            "live_paper_divergence": _le(inputs.live_paper_divergence, 0.25),
            "calibration_ece": _le(inputs.calibration_ece, 0.10),
            "latest_replay_pass": {
                "value": inputs.latest_replay_pass,
                "threshold": True,
                "passed": inputs.latest_replay_pass is True,
            },
        }


def _ge(value: float, threshold: float) -> dict[str, Any]:
    """Build a `value >= threshold` criterion record."""
    return {"value": value, "threshold": threshold, "passed": value >= threshold}


def _le(value: float, threshold: float) -> dict[str, Any]:
    """Build a `value <= threshold` criterion record."""
    return {"value": value, "threshold": threshold, "passed": value <= threshold}
