"""Tests for engine.tdd.test_harness."""

from __future__ import annotations

from pathlib import Path

import pytest

from engine.tdd import (
    PACS_WEIGHTS,
    PytestResult,
    TestHarness,
    pacs_score_from_inputs,
)
from engine.tdd.test_harness import (
    MERGE_THRESHOLD,
    _parse_pytest_summary,
    _score_tests_from_pytest,
)


def test_pacs_weights_sum_to_one() -> None:
    assert abs(sum(PACS_WEIGHTS.values()) - 1.0) < 1e-9


def test_pacs_score_perfect_is_100() -> None:
    s = pacs_score_from_inputs(
        pa1_correctness=3,
        pa2_safety=3,
        pa4_style=3,
        pa5_docs=3,
        pa6_maintainability=3,
        pa7_locality=3,
        pa3_tests_override=3,
    )
    assert s.total == 100.0
    assert s.passes_merge_threshold is True


def test_pacs_score_zero_is_zero() -> None:
    s = pacs_score_from_inputs(
        pa1_correctness=0,
        pa2_safety=0,
        pa4_style=0,
        pa5_docs=0,
        pa6_maintainability=0,
        pa7_locality=0,
        pa3_tests_override=0,
    )
    assert s.total == 0.0
    assert s.passes_merge_threshold is False


def test_pacs_score_rejects_out_of_range() -> None:
    with pytest.raises(ValueError, match="must be in 0..3"):
        pacs_score_from_inputs(
            pa1_correctness=5,
            pa2_safety=3,
            pa4_style=3,
            pa5_docs=3,
            pa6_maintainability=3,
            pa7_locality=3,
            pa3_tests_override=3,
        )


def test_pacs_score_pa3_from_pytest_result_full_pass_high() -> None:
    result = PytestResult(
        returncode=0,
        passed=35,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=3.5,
        raw_output="35 passed in 3.5s",
    )
    s = pacs_score_from_inputs(
        pa1_correctness=3,
        pa2_safety=3,
        pa4_style=3,
        pa5_docs=3,
        pa6_maintainability=3,
        pa7_locality=3,
        pytest_result=result,
    )
    assert s.dimensions["PA3"] == 3


def test_pacs_score_pa3_from_pytest_result_with_failures_zero() -> None:
    result = PytestResult(
        returncode=1,
        passed=20,
        failed=2,
        errors=0,
        skipped=0,
        duration_seconds=1.0,
        raw_output="",
    )
    s = pacs_score_from_inputs(
        pa1_correctness=3,
        pa2_safety=3,
        pa4_style=3,
        pa5_docs=3,
        pa6_maintainability=3,
        pa7_locality=3,
        pytest_result=result,
    )
    assert s.dimensions["PA3"] == 0


def test_pacs_score_threshold_at_80() -> None:
    # Borderline: PA1=3 PA2=3 PA3=2 PA4=2 PA5=2 PA6=2 PA7=2 →
    # 3*0.2 + 3*0.2 + 2*0.15 + 2*0.1 + 2*0.1 + 2*0.15 + 2*0.1 = 0.6+0.6+0.3+0.2+0.2+0.3+0.2 = 2.4
    # 2.4 * 100/3 = 80.0
    s = pacs_score_from_inputs(
        pa1_correctness=3,
        pa2_safety=3,
        pa3_tests_override=2,
        pa4_style=2,
        pa5_docs=2,
        pa6_maintainability=2,
        pa7_locality=2,
    )
    assert s.total == 80.0
    assert s.passes_merge_threshold is True


def test_pacs_score_as_dict_round_trips() -> None:
    s = pacs_score_from_inputs(
        pa1_correctness=2,
        pa2_safety=2,
        pa4_style=2,
        pa5_docs=2,
        pa6_maintainability=2,
        pa7_locality=2,
        pa3_tests_override=2,
    )
    d = s.as_dict()
    assert d["total"] == s.total
    assert d["dimensions"]["PA1"] == 2
    assert d["passes_threshold"] is False  # 2 across all = 66.67


def test_pytest_result_pass_rate() -> None:
    r = PytestResult(
        returncode=0,
        passed=8,
        failed=2,
        errors=0,
        skipped=0,
        duration_seconds=1.0,
        raw_output="",
    )
    assert r.pass_rate == 0.8


def test_pytest_result_pass_rate_empty() -> None:
    r = PytestResult(
        returncode=5,  # pytest no-tests-collected exit code
        passed=0,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=0.1,
        raw_output="",
    )
    assert r.pass_rate == 0.0


def test_pytest_result_total_counts_all_categories() -> None:
    r = PytestResult(
        returncode=0,
        passed=10,
        failed=2,
        errors=1,
        skipped=3,
        duration_seconds=1.0,
        raw_output="",
    )
    assert r.total == 16


# --------------------------------------------------------- summary parsing


def test_parse_summary_full() -> None:
    out = "============= 35 passed in 3.50s ============="
    p, f, e, s, d = _parse_pytest_summary(out)
    assert (p, f, e, s) == (35, 0, 0, 0)
    assert d == 3.5


def test_parse_summary_with_failures_and_skips() -> None:
    out = "= 8 passed, 2 failed, 1 skipped in 1.20s ="
    p, f, e, s, _d = _parse_pytest_summary(out)
    assert (p, f, e, s) == (8, 2, 0, 1)


def test_parse_summary_with_errors() -> None:
    out = "= 5 passed, 1 error in 0.50s ="
    p, f, e, s, _d = _parse_pytest_summary(out)
    assert (p, f, e, s) == (5, 0, 1, 0)


def test_parse_summary_empty_returns_zeros() -> None:
    p, f, e, s, d = _parse_pytest_summary("no pytest output at all")
    assert (p, f, e, s, d) == (0, 0, 0, 0, 0.0)


# --------------------------------------------------------- PA3 thresholds


def test_score_tests_zero_when_failures() -> None:
    r = PytestResult(
        returncode=1,
        passed=50,
        failed=1,
        errors=0,
        skipped=0,
        duration_seconds=1.0,
        raw_output="",
    )
    assert _score_tests_from_pytest(r) == 0


def test_score_tests_zero_when_no_tests() -> None:
    r = PytestResult(
        returncode=5,
        passed=0,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=0.1,
        raw_output="",
    )
    assert _score_tests_from_pytest(r) == 0


def test_score_tests_one_when_under_ten() -> None:
    r = PytestResult(
        returncode=0,
        passed=5,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=0.5,
        raw_output="",
    )
    assert _score_tests_from_pytest(r) == 1


def test_score_tests_two_when_under_thirty() -> None:
    r = PytestResult(
        returncode=0,
        passed=20,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=1.0,
        raw_output="",
    )
    assert _score_tests_from_pytest(r) == 2


def test_score_tests_three_when_at_least_thirty() -> None:
    r = PytestResult(
        returncode=0,
        passed=30,
        failed=0,
        errors=0,
        skipped=0,
        duration_seconds=2.0,
        raw_output="",
    )
    assert _score_tests_from_pytest(r) == 3


# --------------------------------------------------------- pa3 override range


def test_pacs_score_rejects_pa3_override_out_of_range() -> None:
    with pytest.raises(ValueError, match="pa3_tests_override"):
        pacs_score_from_inputs(
            pa1_correctness=3,
            pa2_safety=3,
            pa4_style=3,
            pa5_docs=3,
            pa6_maintainability=3,
            pa7_locality=3,
            pa3_tests_override=99,
        )


def test_pacs_score_pa3_defaults_to_zero_when_no_input() -> None:
    s = pacs_score_from_inputs(
        pa1_correctness=3,
        pa2_safety=3,
        pa4_style=3,
        pa5_docs=3,
        pa6_maintainability=3,
        pa7_locality=3,
    )
    assert s.dimensions["PA3"] == 0


def test_merge_threshold_constant() -> None:
    assert MERGE_THRESHOLD == 80.0


# --------------------------------------------------------- TestHarness run


def test_harness_runs_passing_test(tmp_path: Path) -> None:
    test_file = tmp_path / "test_smoke_pass.py"
    test_file.write_text(
        "def test_ok():\n    assert True\n", encoding="utf-8"
    )
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        "[tool.pytest.ini_options]\nminversion='8.0'\n",
        encoding="utf-8",
    )

    harness = TestHarness(cwd=tmp_path)
    result = harness.run(path="test_smoke_pass.py")
    # Parsing returns at least passed=1; returncode may be 0.
    assert result.returncode == 0
    assert result.passed == 1
    assert result.failed == 0


def test_harness_runs_failing_test(tmp_path: Path) -> None:
    test_file = tmp_path / "test_smoke_fail.py"
    test_file.write_text(
        "def test_bad():\n    assert False\n", encoding="utf-8"
    )
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        "[tool.pytest.ini_options]\nminversion='8.0'\n",
        encoding="utf-8",
    )

    harness = TestHarness(cwd=tmp_path)
    result = harness.run(path="test_smoke_fail.py")
    assert result.returncode != 0
    assert result.failed >= 1


def test_harness_timeout_returns_error(tmp_path: Path) -> None:
    test_file = tmp_path / "test_slow.py"
    test_file.write_text(
        "import time\ndef test_slow():\n    time.sleep(60)\n",
        encoding="utf-8",
    )
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        "[tool.pytest.ini_options]\nminversion='8.0'\n",
        encoding="utf-8",
    )

    harness = TestHarness(cwd=tmp_path)
    result = harness.run(path="test_slow.py", timeout_seconds=1)
    assert result.returncode == 124
    assert result.errors == 1
    assert result.raw_output == "<timeout>"


def test_pacs_score_as_dict_has_expected_keys() -> None:
    s = pacs_score_from_inputs(
        pa1_correctness=2,
        pa2_safety=2,
        pa4_style=2,
        pa5_docs=2,
        pa6_maintainability=2,
        pa7_locality=2,
        pa3_tests_override=2,
        notes={"PA1": "covered by tests"},
    )
    d = s.as_dict()
    assert set(d) == {
        "dimensions",
        "notes",
        "weighted",
        "total",
        "passes_threshold",
        "merge_threshold",
    }
    assert d["merge_threshold"] == MERGE_THRESHOLD
    assert d["notes"]["PA1"] == "covered by tests"
