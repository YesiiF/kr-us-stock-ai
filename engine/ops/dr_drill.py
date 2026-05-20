"""Disaster-recovery mock drill runner (F-4 ops layer).

Measures actual RPO/RTO against targets (RPO 5m, RTO 30m) across the six
recovery stages. Executing a stage (OS reboot, YubiKey activation, git
clone, keyring rebuild, smoke test, kill-switch release) is operator-driven;
this module records the measured ``StageResult`` values and evaluates them.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from engine.ops._base import OpsError, write_yaml

#: The six DR drill stages, in order (30-minute RTO target = 6 x 5 min).
DR_STAGES = (
    "os_reboot_sops_decode",
    "yubikey_activation",
    "git_clone",
    "os_keyring_rebuild",
    "smoke_test",
    "kill_switch_release",
)

#: Default recovery objectives (seconds).
DEFAULT_TARGET_RPO_SECONDS = 300
DEFAULT_TARGET_RTO_SECONDS = 1800


@dataclass(frozen=True)
class StageResult:
    """Measured outcome of one DR drill stage."""

    stage: int
    name: str
    duration_seconds: float
    status: str  # "PASS" or "FAIL"


@dataclass
class DrDrillReport:
    """The evaluated outcome of a DR mock drill."""

    quarter: str
    target_rpo_seconds: int
    target_rto_seconds: int
    actual_rpo_seconds: float
    actual_rto_seconds: float
    stages: list[StageResult]
    passed: bool

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``dr-drill-{quarter}.yaml`` document."""
        return {
            "quarter": self.quarter,
            "target_rpo_seconds": self.target_rpo_seconds,
            "target_rto_seconds": self.target_rto_seconds,
            "actual_rpo_seconds": round(self.actual_rpo_seconds, 2),
            "actual_rto_seconds": round(self.actual_rto_seconds, 2),
            "stages": [
                {
                    "stage": s.stage,
                    "name": s.name,
                    "duration_seconds": round(s.duration_seconds, 2),
                    "status": s.status,
                }
                for s in self.stages
            ],
            "pass": self.passed,
        }


class DrMockDrillRunner:
    """Evaluates a DR mock drill against RPO/RTO targets."""

    def evaluate(
        self,
        quarter: str,
        stages: list[StageResult],
        *,
        actual_rpo_seconds: float,
        target_rpo_seconds: int = DEFAULT_TARGET_RPO_SECONDS,
        target_rto_seconds: int = DEFAULT_TARGET_RTO_SECONDS,
    ) -> DrDrillReport:
        """Evaluate stage results into a :class:`DrDrillReport`.

        RTO is the sum of stage durations. The drill passes only when RTO
        and RPO are both within target *and* every stage passed.

        Raises:
            OpsError: If ``stages`` is empty.
        """
        if not stages:
            raise OpsError("DR drill needs at least one stage result")
        actual_rto = sum(s.duration_seconds for s in stages)
        all_stages_pass = all(s.status == "PASS" for s in stages)
        passed = (
            all_stages_pass
            and actual_rto <= target_rto_seconds
            and actual_rpo_seconds <= target_rpo_seconds
        )
        return DrDrillReport(
            quarter=quarter,
            target_rpo_seconds=target_rpo_seconds,
            target_rto_seconds=target_rto_seconds,
            actual_rpo_seconds=actual_rpo_seconds,
            actual_rto_seconds=actual_rto,
            stages=sorted(stages, key=lambda s: s.stage),
            passed=passed,
        )

    def run(
        self,
        quarter: str,
        stages: list[StageResult],
        output_dir: Path,
        *,
        actual_rpo_seconds: float,
        target_rpo_seconds: int = DEFAULT_TARGET_RPO_SECONDS,
        target_rto_seconds: int = DEFAULT_TARGET_RTO_SECONDS,
    ) -> Path:
        """Evaluate and write ``dr-drill-{quarter}.yaml``.

        Returns:
            The path of the written drill YAML.
        """
        report = self.evaluate(
            quarter,
            stages,
            actual_rpo_seconds=actual_rpo_seconds,
            target_rpo_seconds=target_rpo_seconds,
            target_rto_seconds=target_rto_seconds,
        )
        return write_yaml(report.to_document(), output_dir / f"dr-drill-{quarter}.yaml")
