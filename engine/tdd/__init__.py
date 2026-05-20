"""Test harness with pACS-style scoring.

The TDD subpackage exposes a programmatic interface to:
    - Run pytest on a target path / marker.
    - Parse the result (pass count, fail count, duration).
    - Compute a pACS-style score across 7 dimensions (see
      `code-quality-guide.md §7`).
"""

from __future__ import annotations

from engine.tdd.test_harness import (
    PACS_WEIGHTS,
    PacsDimension,
    PacsScore,
    PytestResult,
    TestHarness,
    pacs_score_from_inputs,
)

__all__ = [
    "PACS_WEIGHTS",
    "PacsDimension",
    "PacsScore",
    "PytestResult",
    "TestHarness",
    "pacs_score_from_inputs",
]
