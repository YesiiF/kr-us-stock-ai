"""pytest harness + pACS-style scoring.

pACS dimensions (from `code-quality-guide.md §7`)::

    PA1 Correctness     0.20
    PA2 Safety          0.20
    PA3 Tests           0.15
    PA4 Style           0.10
    PA5 Docs            0.10
    PA6 Maintainability 0.15
    PA7 Locality        0.10

Each dimension scored 0-3. Weighted sum × 33.33 → 0-100 score. Merge
threshold: 80.

This module provides a pure-function `pacs_score_from_inputs` so the
mapping is testable in isolation, plus a `TestHarness` for running
pytest and feeding the `PA3 Tests` dimension automatically.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

PacsDimension = Literal["PA1", "PA2", "PA3", "PA4", "PA5", "PA6", "PA7"]

PACS_WEIGHTS: dict[PacsDimension, float] = {
    "PA1": 0.20,
    "PA2": 0.20,
    "PA3": 0.15,
    "PA4": 0.10,
    "PA5": 0.10,
    "PA6": 0.15,
    "PA7": 0.10,
}

MERGE_THRESHOLD: float = 80.0


@dataclass(frozen=True)
class PytestResult:
    """Outcome of a pytest invocation."""

    returncode: int
    passed: int
    failed: int
    errors: int
    skipped: int
    duration_seconds: float
    raw_output: str

    @property
    def total(self) -> int:
        return self.passed + self.failed + self.errors + self.skipped

    @property
    def pass_rate(self) -> float:
        if self.total == 0:
            return 0.0
        return self.passed / self.total


@dataclass(frozen=True)
class PacsScore:
    """pACS score across the 7 dimensions."""

    dimensions: dict[PacsDimension, int]
    notes: dict[PacsDimension, str] = field(default_factory=dict)

    @property
    def weighted(self) -> float:
        return sum(
            self.dimensions[dim] * PACS_WEIGHTS[dim]
            for dim in PACS_WEIGHTS
        )

    @property
    def total(self) -> float:
        # Each dim 0-3, weighted sum max = 3, scale to 0-100.
        return round(self.weighted * 100.0 / 3.0, 2)

    @property
    def passes_merge_threshold(self) -> bool:
        return self.total >= MERGE_THRESHOLD

    def as_dict(self) -> dict[str, object]:
        return {
            "dimensions": dict(self.dimensions),
            "notes": dict(self.notes),
            "weighted": round(self.weighted, 4),
            "total": self.total,
            "passes_threshold": self.passes_merge_threshold,
            "merge_threshold": MERGE_THRESHOLD,
        }


# ----------------------------------------------------------- pytest runner


_DURATION_RE = re.compile(r"in ([\d.]+)s", re.IGNORECASE)
_PASSED_RE = re.compile(r"(\d+) passed", re.IGNORECASE)
_FAILED_RE = re.compile(r"(\d+) failed", re.IGNORECASE)
_ERROR_RE = re.compile(r"(\d+) error(?:s)?", re.IGNORECASE)
_SKIPPED_RE = re.compile(r"(\d+) skipped", re.IGNORECASE)


def _parse_pytest_summary(output: str) -> tuple[int, int, int, int, float]:
    """Parse pytest's final summary line.

    Returns (passed, failed, errors, skipped, duration_seconds).

    pytest's summary is something like::

        ============== 8 passed, 2 failed, 1 skipped in 1.20s ==============

    Counts in any order are supported via independent regex captures.
    """
    # Iterate from bottom (last non-empty line containing a duration token).
    for line in reversed(output.splitlines()):
        line = line.strip()
        if not line:
            continue
        m_dur = _DURATION_RE.search(line)
        if not m_dur:
            continue
        duration = float(m_dur.group(1))
        passed = int((m := _PASSED_RE.search(line)) and m.group(1) or 0)
        failed = int((m := _FAILED_RE.search(line)) and m.group(1) or 0)
        errors = int((m := _ERROR_RE.search(line)) and m.group(1) or 0)
        skipped = int((m := _SKIPPED_RE.search(line)) and m.group(1) or 0)
        if passed == 0 and failed == 0 and errors == 0 and skipped == 0:
            # Line has a duration but no counts; not a real summary line.
            continue
        return (passed, failed, errors, skipped, duration)
    return (0, 0, 0, 0, 0.0)


class TestHarness:
    """Programmatic pytest invocation + result parsing.

    Args:
        cwd: Working directory for pytest (typically project root).
    """

    def __init__(self, cwd: Path) -> None:
        self.cwd = cwd

    def run(
        self,
        *,
        path: str | None = None,
        marker: str | None = None,
        timeout_seconds: int = 600,
        extra_args: list[str] | None = None,
    ) -> PytestResult:
        """Run pytest with the given selectors and return the parsed result."""
        cmd: list[str] = [sys.executable, "-m", "pytest", "-q", "--no-cov"]
        if path:
            cmd.append(path)
        if marker:
            cmd.extend(["-m", marker])
        if extra_args:
            cmd.extend(extra_args)
        try:
            proc = subprocess.run(  # noqa: S603 (cmd is constructed from controlled inputs)
                cmd,
                cwd=self.cwd,
                capture_output=True,
                text=True,
                check=False,
                timeout=timeout_seconds,
            )
        except subprocess.TimeoutExpired:
            return PytestResult(
                returncode=124,
                passed=0,
                failed=0,
                errors=1,
                skipped=0,
                duration_seconds=float(timeout_seconds),
                raw_output="<timeout>",
            )
        passed, failed, errors, skipped, duration = _parse_pytest_summary(
            proc.stdout + "\n" + proc.stderr
        )
        return PytestResult(
            returncode=proc.returncode,
            passed=passed,
            failed=failed,
            errors=errors,
            skipped=skipped,
            duration_seconds=duration,
            raw_output=proc.stdout + proc.stderr,
        )


# ------------------------------------------------------------- pACS scoring


def _score_tests_from_pytest(result: PytestResult) -> int:
    """PA3 Tests score 0-3 derived from pytest pass rate."""
    if result.failed > 0 or result.errors > 0:
        return 0
    if result.passed == 0:
        return 0
    if result.passed < 10:
        return 1
    if result.passed < 30:
        return 2
    return 3


def pacs_score_from_inputs(
    *,
    pa1_correctness: int,
    pa2_safety: int,
    pa4_style: int,
    pa5_docs: int,
    pa6_maintainability: int,
    pa7_locality: int,
    pytest_result: PytestResult | None = None,
    pa3_tests_override: int | None = None,
    notes: dict[PacsDimension, str] | None = None,
) -> PacsScore:
    """Compute pACS score from human-assigned PA1/2/4/5/6/7 + pytest-derived PA3.

    Each input must be in 0-3. Out-of-range values raise ValueError so a
    miscount surfaces at score time.

    Args:
        pytest_result: If provided and ``pa3_tests_override`` is None, PA3 is
            derived from the pytest pass count.
        pa3_tests_override: Manual PA3 (0-3), used when ``pytest_result`` is
            None or the reviewer wants to override.
    """
    for name, val in [
        ("pa1_correctness", pa1_correctness),
        ("pa2_safety", pa2_safety),
        ("pa4_style", pa4_style),
        ("pa5_docs", pa5_docs),
        ("pa6_maintainability", pa6_maintainability),
        ("pa7_locality", pa7_locality),
    ]:
        if not 0 <= val <= 3:
            raise ValueError(f"{name} must be in 0..3, got {val}")

    if pa3_tests_override is not None:
        if not 0 <= pa3_tests_override <= 3:
            raise ValueError("pa3_tests_override must be in 0..3")
        pa3 = pa3_tests_override
    elif pytest_result is not None:
        pa3 = _score_tests_from_pytest(pytest_result)
    else:
        pa3 = 0

    return PacsScore(
        dimensions={
            "PA1": pa1_correctness,
            "PA2": pa2_safety,
            "PA3": pa3,
            "PA4": pa4_style,
            "PA5": pa5_docs,
            "PA6": pa6_maintainability,
            "PA7": pa7_locality,
        },
        notes=notes or {},
    )
