"""Tests for engine.run_verification."""

from __future__ import annotations

import json
from pathlib import Path

from engine.contracts import (
    Contract,
    HitlSpec,
    JudgeSpec,
    LintSpec,
    RuleSpec,
    SchemaSpec,
    SmokeSpec,
    VerificationSpec,
)
from engine.contracts.loader import _VerificationsMap
from engine.run_verification import (
    VerificationRunner,
    run_v0_lint,
    run_v1_schema,
    run_v2_rules,
    run_v4_judge_gate,
    run_v5_hitl,
)


def _outputs(workflow_root: Path) -> Path:
    out = workflow_root / "outputs"
    out.mkdir(parents=True, exist_ok=True)
    return out


# --------------------------------------------------------------- V0 lint


def test_v0_passes_on_valid_yaml(workflow_dir: Path) -> None:
    _outputs(workflow_dir) / "a.yaml"
    (_outputs(workflow_dir) / "a.yaml").write_text("k: 1\n", encoding="utf-8")
    res = run_v0_lint(
        [LintSpec(kind="yaml", path_glob="outputs/*.yaml")], workflow_dir
    )
    assert res.layer == "V0"
    assert res.passed is True


def test_v0_fails_on_invalid_yaml(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "bad.yaml").write_text(
        "k: : bad: : :", encoding="utf-8"
    )
    res = run_v0_lint(
        [LintSpec(kind="yaml", path_glob="outputs/*.yaml")], workflow_dir
    )
    assert res.passed is False
    assert "YAML parse error" in res.details[0]


def test_v0_fails_when_glob_matches_nothing(workflow_dir: Path) -> None:
    _outputs(workflow_dir)
    res = run_v0_lint(
        [LintSpec(kind="yaml", path_glob="outputs/missing-*.yaml")], workflow_dir
    )
    assert res.passed is False


def test_v0_lints_json_and_python(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    (out / "a.json").write_text('{"k": 1}', encoding="utf-8")
    (out / "b.py").write_text("x = 1\n", encoding="utf-8")
    res = run_v0_lint(
        [
            LintSpec(kind="json", path_glob="outputs/*.json"),
            LintSpec(kind="python", path_glob="outputs/*.py"),
        ],
        workflow_dir,
    )
    assert res.passed is True


def test_v0_lints_jsonl_line_by_line(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    (out / "good.jsonl").write_text(
        '{"event": "a"}\n{"event": "b"}\n\n', encoding="utf-8"
    )
    res = run_v0_lint([LintSpec(kind="jsonl", path_glob="outputs/*.jsonl")], workflow_dir)
    assert res.passed is True


def test_v0_jsonl_reports_offending_line(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    (out / "bad.jsonl").write_text('{"event": "a"}\n{ broken\n', encoding="utf-8")
    res = run_v0_lint([LintSpec(kind="jsonl", path_glob="outputs/*.jsonl")], workflow_dir)
    assert res.passed is False
    assert "line 2" in res.details[0]


# --------------------------------------------------------------- V1 schema


def test_v1_passes_when_doc_matches_schema(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    schema = {"type": "object", "required": ["q"], "properties": {"q": {"type": "integer"}}}
    schema_path = workflow_dir / "contracts" / "s.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text(json.dumps(schema), encoding="utf-8")
    (out / "doc.yaml").write_text("q: 1\n", encoding="utf-8")
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/s.schema.json",
            target_path_glob="outputs/doc.yaml",
        ),
        workflow_dir,
    )
    assert res.passed is True


def test_v1_fails_when_doc_violates_schema(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    schema = {"type": "object", "required": ["q"], "properties": {"q": {"type": "integer"}}}
    schema_path = workflow_dir / "contracts" / "s.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text(json.dumps(schema), encoding="utf-8")
    (out / "doc.yaml").write_text("q: 'not-an-int'\n", encoding="utf-8")
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/s.schema.json",
            target_path_glob="outputs/doc.yaml",
        ),
        workflow_dir,
    )
    assert res.passed is False


def test_v1_fails_when_schema_missing(workflow_dir: Path) -> None:
    _outputs(workflow_dir)
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/missing.schema.json",
            target_path_glob="outputs/*.yaml",
        ),
        workflow_dir,
    )
    assert res.passed is False


# --------------------------------------------------------------- V2 rule


def test_v2_passes_on_numeric_gt(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "order.yaml").write_text(
        "quantity: 10\nprice: 50000\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="quantity",
                op="gt",
                value=0,
                target_path_glob="outputs/order.yaml",
            ),
            RuleSpec(
                field="price",
                op="gt",
                value=0,
                target_path_glob="outputs/order.yaml",
            ),
        ],
        workflow_dir,
    )
    assert res.passed is True


def test_v2_fails_on_violated_rule(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "order.yaml").write_text(
        "quantity: 0\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="quantity",
                op="gt",
                value=0,
                target_path_glob="outputs/order.yaml",
            ),
        ],
        workflow_dir,
    )
    assert res.passed is False


def test_v2_fails_on_missing_field(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "order.yaml").write_text(
        "price: 50000\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="quantity",
                op="gt",
                value=0,
                target_path_glob="outputs/order.yaml",
            ),
        ],
        workflow_dir,
    )
    assert res.passed is False
    assert "missing field" in res.details[0]


def test_v2_supports_in_and_regex(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "doc.yaml").write_text(
        "side: BUY\nticker: '005930'\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="side",
                op="in",
                value=["BUY", "SELL"],
                target_path_glob="outputs/doc.yaml",
            ),
            RuleSpec(
                field="ticker",
                op="regex",
                value=r"^\d{6}$",
                target_path_glob="outputs/doc.yaml",
            ),
        ],
        workflow_dir,
    )
    assert res.passed is True


def test_v2_dotted_path_resolves_nested(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "doc.yaml").write_text(
        "order:\n  quantity: 5\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="order.quantity",
                op="ge",
                value=1,
                target_path_glob="outputs/doc.yaml",
            ),
        ],
        workflow_dir,
    )
    assert res.passed is True


# --------------------------------------------------------------- V4 judge gate


def test_v4_gate_open_at_full_sampling() -> None:
    res = run_v4_judge_gate(JudgeSpec(sampling=1.0, family_count=3))
    assert res.passed is True
    assert res.skipped is False


def test_v4_gate_skipped_at_zero_sampling() -> None:
    res = run_v4_judge_gate(JudgeSpec(sampling=0.0, family_count=1))
    assert res.passed is True
    assert res.skipped is True


# --------------------------------------------------------------- V5 HITL


def _ensure_hitl_dirs(workflow_root: Path) -> None:
    for sub in ("pending", "approved", "rejected"):
        (workflow_root / "hitl" / sub).mkdir(parents=True, exist_ok=True)


def test_v5_skipped_when_not_required(workflow_dir: Path) -> None:
    _ensure_hitl_dirs(workflow_dir)
    res = run_v5_hitl(
        HitlSpec(required=False, timeout_seconds=600),
        workflow_dir,
        request_id=None,
    )
    assert res.passed is True
    assert res.skipped is True


def test_v5_fails_when_required_but_no_request_id(workflow_dir: Path) -> None:
    _ensure_hitl_dirs(workflow_dir)
    res = run_v5_hitl(
        HitlSpec(required=True), workflow_dir, request_id=None
    )
    assert res.passed is False


def test_v5_passes_when_approved_file_exists(workflow_dir: Path) -> None:
    _ensure_hitl_dirs(workflow_dir)
    (workflow_dir / "hitl" / "approved" / "req-1.json").write_text(
        "{}", encoding="utf-8"
    )
    res = run_v5_hitl(
        HitlSpec(required=True), workflow_dir, request_id="req-1"
    )
    assert res.passed is True


def test_v5_fails_when_rejected(workflow_dir: Path) -> None:
    _ensure_hitl_dirs(workflow_dir)
    (workflow_dir / "hitl" / "rejected" / "req-2.json").write_text(
        "{}", encoding="utf-8"
    )
    res = run_v5_hitl(
        HitlSpec(required=True), workflow_dir, request_id="req-2"
    )
    assert res.passed is False
    assert "rejected" in res.details[0]


def test_v5_pending_is_not_passed(workflow_dir: Path) -> None:
    _ensure_hitl_dirs(workflow_dir)
    (workflow_dir / "hitl" / "pending" / "req-3.json").write_text(
        "{}", encoding="utf-8"
    )
    res = run_v5_hitl(
        HitlSpec(required=True), workflow_dir, request_id="req-3"
    )
    assert res.passed is False
    assert "still pending" in res.details[0]


# --------------------------------------------------------------- Runner composite


def _build_contract(
    *,
    v0: VerificationSpec | None = None,
    v1: VerificationSpec | None = None,
    v2: VerificationSpec | None = None,
    v3: VerificationSpec | None = None,
    v4: VerificationSpec | None = None,
    v5: VerificationSpec | None = None,
    br: int = 3,
) -> Contract:
    return Contract(
        task_id="task-test",
        br=br,
        verifications=_VerificationsMap(v0=v0, v1=v1, v2=v2, v3=v3, v4=v4, v5=v5),
    )


def test_runner_all_skipped_when_no_specs(workflow_dir: Path) -> None:
    contract = _build_contract()
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    assert result.passed is True
    assert all(lr.skipped for lr in result.layers)
    assert result.failed_layers == []


def test_runner_aggregates_failures(workflow_dir: Path) -> None:
    _outputs(workflow_dir)
    contract = _build_contract(
        v0=VerificationSpec(
            lint=[LintSpec(kind="yaml", path_glob="outputs/none-*.yaml")]
        )
    )
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    assert result.passed is False
    assert "V0" in result.failed_layers


def test_runner_v0_v2_pass_together(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "order.yaml").write_text(
        "quantity: 5\nprice: 100\n", encoding="utf-8"
    )
    contract = _build_contract(
        v0=VerificationSpec(
            lint=[LintSpec(kind="yaml", path_glob="outputs/order.yaml")]
        ),
        v2=VerificationSpec(
            rules=[
                RuleSpec(
                    field="quantity",
                    op="gt",
                    value=0,
                    target_path_glob="outputs/order.yaml",
                ),
            ]
        ),
    )
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    assert result.passed is True


def test_runner_v3_smoke_invokes_pytest(workflow_dir: Path) -> None:
    """V3 smoke runs pytest as a subprocess; if a passing test exists, it passes."""
    smoke_test = workflow_dir / "test_smoke_ok.py"
    smoke_test.write_text(
        "def test_ok():\n    assert 1 + 1 == 2\n", encoding="utf-8"
    )
    # Isolate pytest from the parent project's pyproject.
    (workflow_dir / "pyproject.toml").write_text(
        "[tool.pytest.ini_options]\nminversion='8.0'\n", encoding="utf-8"
    )
    contract = _build_contract(
        v3=VerificationSpec(
            smoke=[SmokeSpec(test_path="test_smoke_ok.py")]
        )
    )
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    v3_result = next(lr for lr in result.layers if lr.layer == "V3")
    assert v3_result.passed is True


def test_runner_v3_smoke_reports_pytest_failure(workflow_dir: Path) -> None:
    """V3 smoke must surface a failing pytest run as not-passed."""
    smoke_test = workflow_dir / "test_smoke_bad.py"
    smoke_test.write_text(
        "def test_bad():\n    assert False\n", encoding="utf-8"
    )
    (workflow_dir / "pyproject.toml").write_text(
        "[tool.pytest.ini_options]\nminversion='8.0'\n", encoding="utf-8"
    )
    contract = _build_contract(
        v3=VerificationSpec(
            smoke=[SmokeSpec(test_path="test_smoke_bad.py")]
        )
    )
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    v3_result = next(lr for lr in result.layers if lr.layer == "V3")
    assert v3_result.passed is False
    assert "pytest failed" in v3_result.details[0]


def test_runner_v3_smoke_marker_pass_through(workflow_dir: Path) -> None:
    """V3 smoke passes marker filter to pytest."""
    smoke_test = workflow_dir / "test_smoke_marker.py"
    smoke_test.write_text(
        "import pytest\n\n"
        "@pytest.mark.smoke\n"
        "def test_ok():\n    assert True\n",
        encoding="utf-8",
    )
    (workflow_dir / "pyproject.toml").write_text(
        "[tool.pytest.ini_options]\n"
        "minversion='8.0'\n"
        "markers = ['smoke: smoke tests']\n",
        encoding="utf-8",
    )
    contract = _build_contract(
        v3=VerificationSpec(
            smoke=[SmokeSpec(test_path="test_smoke_marker.py", marker="smoke")]
        )
    )
    runner = VerificationRunner(workflow_dir)
    result = runner.run_all(contract)
    v3_result = next(lr for lr in result.layers if lr.layer == "V3")
    assert v3_result.passed is True


# --------------------------------------------------------------- additional edges


def test_v2_no_target_glob_fails(workflow_dir: Path) -> None:
    res = run_v2_rules(
        [RuleSpec(field="x", op="gt", value=0)], workflow_dir
    )
    assert res.passed is False
    assert "has no target glob" in res.details[0]


def test_v2_no_matching_targets_fails(workflow_dir: Path) -> None:
    _outputs(workflow_dir)
    res = run_v2_rules(
        [
            RuleSpec(
                field="x",
                op="gt",
                value=0,
                target_path_glob="outputs/missing-*.yaml",
            )
        ],
        workflow_dir,
    )
    assert res.passed is False
    assert "no targets matched" in res.details[0]


def test_v2_type_error_on_str_compare_to_int(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "doc.yaml").write_text(
        "quantity: 'abc'\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="quantity",
                op="gt",
                value=0,
                target_path_glob="outputs/doc.yaml",
            )
        ],
        workflow_dir,
    )
    assert res.passed is False


def test_v2_dotted_list_index_resolves(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "doc.yaml").write_text(
        "items:\n  - 10\n  - 20\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="items.0",
                op="eq",
                value=10,
                target_path_glob="outputs/doc.yaml",
            )
        ],
        workflow_dir,
    )
    assert res.passed is True


def test_v2_dotted_list_oob_fails_gracefully(workflow_dir: Path) -> None:
    (_outputs(workflow_dir) / "doc.yaml").write_text(
        "items:\n  - 10\n", encoding="utf-8"
    )
    res = run_v2_rules(
        [
            RuleSpec(
                field="items.5",
                op="eq",
                value=10,
                target_path_glob="outputs/doc.yaml",
            )
        ],
        workflow_dir,
    )
    assert res.passed is False


def test_v1_schema_invalid_json_fails(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    schema_path = workflow_dir / "contracts" / "s.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text("{ not valid json", encoding="utf-8")
    (out / "doc.yaml").write_text("k: 1\n", encoding="utf-8")
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/s.schema.json",
            target_path_glob="outputs/doc.yaml",
        ),
        workflow_dir,
    )
    assert res.passed is False
    assert "schema is not valid JSON" in res.details[0]


def test_v1_no_targets_fails(workflow_dir: Path) -> None:
    schema_path = workflow_dir / "contracts" / "s.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text(json.dumps({"type": "object"}), encoding="utf-8")
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/s.schema.json",
            target_path_glob="outputs/no-such-*.yaml",
        ),
        workflow_dir,
    )
    assert res.passed is False
    assert "no targets matched" in res.details[0]


def test_v1_schema_with_json_target(workflow_dir: Path) -> None:
    out = _outputs(workflow_dir)
    schema = {"type": "object", "required": ["q"], "properties": {"q": {"type": "integer"}}}
    schema_path = workflow_dir / "contracts" / "s.schema.json"
    schema_path.parent.mkdir(parents=True, exist_ok=True)
    schema_path.write_text(json.dumps(schema), encoding="utf-8")
    (out / "doc.json").write_text(json.dumps({"q": 1}), encoding="utf-8")
    res = run_v1_schema(
        SchemaSpec(
            path="contracts/s.schema.json",
            target_path_glob="outputs/doc.json",
        ),
        workflow_dir,
    )
    assert res.passed is True
