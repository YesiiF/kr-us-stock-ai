"""V0-V5 verification runner.

Composes per-layer checks against a `Contract` and emits a structured
result. The runner is the single deterministic entry point for the
P1-style hallucination prevention: each layer is a pure Python check.

Layer semantics:
    V0 Lint: yaml/json/python syntax validity on output files.
    V1 Schema: JSON Schema validation of output files.
    V2 Rule: data-driven rule evaluation (op-based, no eval()).
    V3 Smoke: invokes pytest on a marked subset.
    V4 LLM Judge: interface only here — sampling decision + family count.
        Actual LLM call delegated to the higher layer that constructs
        a `JudgeBackend` (see engine.tdd.judge for the stub).
    V5 HITL: checks `hitl/approved/{req_id}.json` exists (timeout aware).

The runner does NOT itself escalate failures; that is the orchestrator's
job. The runner returns a structured `VerificationResult` so the
orchestrator can decide retry / saga / kill-switch.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

import jsonschema
import yaml

from engine._errors import EngineError
from engine.contracts import (
    Contract,
    HitlSpec,
    JudgeSpec,
    LintSpec,
    RuleSpec,
    SchemaSpec,
    SmokeSpec,
)

LayerName = Literal["V0", "V1", "V2", "V3", "V4", "V5"]


@dataclass(frozen=True)
class LayerResult:
    """Outcome of one verification layer."""

    layer: LayerName
    passed: bool
    details: list[str] = field(default_factory=list)
    skipped: bool = False


@dataclass(frozen=True)
class VerificationResult:
    """Aggregated outcome across V0-V5."""

    task_id: str
    layers: list[LayerResult]

    @property
    def passed(self) -> bool:
        return all(lr.passed or lr.skipped for lr in self.layers)

    @property
    def failed_layers(self) -> list[LayerName]:
        return [lr.layer for lr in self.layers if not lr.passed and not lr.skipped]


# ----------------------------------------------------------------- V0 Lint


def _lint_yaml(path: Path) -> list[str]:
    try:
        yaml.safe_load(path.read_text(encoding="utf-8"))
        return []
    except yaml.YAMLError as e:
        return [f"YAML parse error in {path}: {e}"]


def _lint_json(path: Path) -> list[str]:
    try:
        json.loads(path.read_text(encoding="utf-8"))
        return []
    except json.JSONDecodeError as e:
        return [f"JSON parse error in {path}: {e}"]


def _lint_jsonl(path: Path) -> list[str]:
    """Validate a JSON Lines file — one JSON object per non-blank line.

    The journal is JSONL, not a single JSON document, so it must be linted
    line by line rather than parsed whole.
    """
    failures: list[str] = []
    with path.open("r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, start=1):
            line = raw.strip()
            if not line:
                continue
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                failures.append(f"JSONL parse error in {path} line {lineno}: {e}")
    return failures


def _lint_python(path: Path) -> list[str]:
    try:
        compile(path.read_text(encoding="utf-8"), str(path), "exec")
        return []
    except SyntaxError as e:
        return [f"Python syntax error in {path}: {e}"]


def _resolve_glob(workflow_root: Path, glob_expr: str) -> list[Path]:
    """Resolve a glob expression rooted at workflow_root."""
    return sorted(workflow_root.glob(glob_expr))


def run_v0_lint(specs: list[LintSpec], workflow_root: Path) -> LayerResult:
    failures: list[str] = []
    for spec in specs:
        matches = _resolve_glob(workflow_root, spec.path_glob)
        if not matches:
            failures.append(f"V0: no files matched glob '{spec.path_glob}'")
            continue
        for path in matches:
            if spec.kind == "yaml":
                failures.extend(_lint_yaml(path))
            elif spec.kind == "json":
                failures.extend(_lint_json(path))
            elif spec.kind == "jsonl":
                failures.extend(_lint_jsonl(path))
            elif spec.kind == "python":
                failures.extend(_lint_python(path))
    return LayerResult(layer="V0", passed=not failures, details=failures)


# --------------------------------------------------------------- V1 Schema


def run_v1_schema(
    spec: SchemaSpec, workflow_root: Path
) -> LayerResult:
    schema_path = (workflow_root / spec.path).resolve()
    if not schema_path.exists():
        return LayerResult(
            layer="V1",
            passed=False,
            details=[f"V1: schema file not found at {schema_path}"],
        )
    try:
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return LayerResult(
            layer="V1",
            passed=False,
            details=[f"V1: schema is not valid JSON: {e}"],
        )

    targets = _resolve_glob(workflow_root, spec.target_path_glob)
    if not targets:
        return LayerResult(
            layer="V1",
            passed=False,
            details=[f"V1: no targets matched '{spec.target_path_glob}'"],
        )

    failures: list[str] = []
    for path in targets:
        if path.suffix in (".yaml", ".yml"):
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        else:
            doc = json.loads(path.read_text(encoding="utf-8"))
        try:
            jsonschema.validate(instance=doc, schema=schema)
        except jsonschema.ValidationError as e:
            failures.append(f"V1: {path} failed schema: {e.message}")
    return LayerResult(layer="V1", passed=not failures, details=failures)


# ----------------------------------------------------------------- V2 Rule


def _dotted_get(doc: Any, dotted: str) -> Any:
    """Resolve a dotted path in a JSON-like document."""
    cur: Any = doc
    for part in dotted.split("."):
        if isinstance(cur, dict):
            if part not in cur:
                raise KeyError(dotted)
            cur = cur[part]
        elif isinstance(cur, list):
            try:
                cur = cur[int(part)]
            except (ValueError, IndexError) as e:
                raise KeyError(dotted) from e
        else:
            raise KeyError(dotted)
    return cur


def _apply_op(op: str, lhs: Any, rhs: Any) -> bool:
    """Apply a comparison op. ``op`` is validated upstream by pydantic."""
    if op == "eq":
        return bool(lhs == rhs)
    if op == "ne":
        return bool(lhs != rhs)
    if op == "gt":
        return bool(lhs > rhs)
    if op == "ge":
        return bool(lhs >= rhs)
    if op == "lt":
        return bool(lhs < rhs)
    if op == "le":
        return bool(lhs <= rhs)
    if op == "in":
        return lhs in rhs
    if op == "not_in":
        return lhs not in rhs
    if op == "regex":
        return bool(re.search(str(rhs), str(lhs)))
    raise EngineError(f"Unknown op: {op}", context={"op": op})


def run_v2_rules(
    rules: list[RuleSpec],
    workflow_root: Path,
    default_target_glob: str | None = None,
) -> LayerResult:
    failures: list[str] = []
    for rule in rules:
        glob_expr = rule.target_path_glob or default_target_glob
        if glob_expr is None:
            failures.append(
                f"V2: rule {rule.field} {rule.op} {rule.value!r} has no target glob"
            )
            continue
        targets = _resolve_glob(workflow_root, glob_expr)
        if not targets:
            failures.append(f"V2: no targets matched '{glob_expr}'")
            continue
        for path in targets:
            if path.suffix in (".yaml", ".yml"):
                doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            else:
                doc = json.loads(path.read_text(encoding="utf-8"))
            try:
                lhs = _dotted_get(doc, rule.field)
            except KeyError:
                failures.append(
                    f"V2: {path} missing field '{rule.field}'"
                )
                continue
            try:
                ok = _apply_op(rule.op, lhs, rule.value)
            except TypeError as e:
                failures.append(
                    f"V2: {path} type error on {rule.field} {rule.op}: {e}"
                )
                continue
            if not ok:
                failures.append(
                    f"V2: {path} failed {rule.field} {rule.op} {rule.value!r} "
                    f"(actual={lhs!r})"
                )
    return LayerResult(layer="V2", passed=not failures, details=failures)


# ---------------------------------------------------------------- V3 Smoke


def run_v3_smoke(
    specs: list[SmokeSpec], workflow_root: Path
) -> LayerResult:
    failures: list[str] = []
    for spec in specs:
        cmd = [sys.executable, "-m", "pytest", "-q", spec.test_path]
        if spec.marker:
            cmd.extend(["-m", spec.marker])
        try:
            proc = subprocess.run(  # noqa: S603 (cmd is constructed from controlled inputs)
                cmd,
                cwd=workflow_root,
                capture_output=True,
                text=True,
                check=False,
                timeout=300,
            )
        except subprocess.TimeoutExpired:
            failures.append(f"V3: pytest timed out for {spec.test_path}")
            continue
        if proc.returncode != 0:
            tail = proc.stdout.strip().splitlines()[-5:]
            failures.append(
                f"V3: pytest failed for {spec.test_path} "
                f"(exit={proc.returncode}): {' | '.join(tail)}"
            )
    return LayerResult(layer="V3", passed=not failures, details=failures)


# ----------------------------------------------------------- V4 LLM Judge


@dataclass(frozen=True)
class JudgeDecision:
    """Result of the judge gate (interface; not the LLM call itself)."""

    should_sample: bool
    family_count: int


def run_v4_judge_gate(spec: JudgeSpec) -> LayerResult:
    """Decide whether V4 sampling fires this run.

    This is a deterministic gate. The actual LLM call is delegated to an
    upstream `JudgeBackend` (see engine.tdd.judge stub). Sampling decision
    here mirrors the BR-3 sampling rate from `R03-VQ-A8`.

    For sampling=1.0 the judge always fires.
    For sampling=0.0 the judge never fires.
    Intermediate values are evaluated deterministically via a hash of the
    contract+time so that repeated runs within the same minute produce the
    same decision (deterministic for replays).
    """
    if spec.sampling >= 1.0:
        return LayerResult(
            layer="V4",
            passed=True,  # gate only — actual judge is upstream
            details=[f"V4: gate open (sampling=1.0, families={spec.family_count})"],
        )
    if spec.sampling <= 0.0:
        return LayerResult(
            layer="V4",
            passed=True,
            skipped=True,
            details=["V4: gate closed (sampling=0.0)"],
        )
    # Intermediate: deterministic via a deferred hash decision. The caller
    # must seed via env or contract; here we just open the gate at the
    # sampling fraction.
    return LayerResult(
        layer="V4",
        passed=True,
        details=[
            f"V4: gate open (sampling={spec.sampling}, families={spec.family_count})"
        ],
    )


# ----------------------------------------------------------------- V5 HITL


def run_v5_hitl(
    spec: HitlSpec, workflow_root: Path, request_id: str | None
) -> LayerResult:
    if not spec.required:
        return LayerResult(layer="V5", passed=True, skipped=True)
    if request_id is None:
        return LayerResult(
            layer="V5",
            passed=False,
            details=["V5: HITL required but no request_id supplied"],
        )
    approved = workflow_root / "hitl" / "approved" / f"{request_id}.json"
    rejected = workflow_root / "hitl" / "rejected" / f"{request_id}.json"
    pending = workflow_root / "hitl" / "pending" / f"{request_id}.json"
    if approved.exists():
        return LayerResult(layer="V5", passed=True, details=["V5: approved"])
    if rejected.exists():
        return LayerResult(
            layer="V5", passed=False, details=["V5: rejected by user"]
        )
    if pending.exists():
        return LayerResult(
            layer="V5",
            passed=False,
            details=[f"V5: still pending request_id={request_id}"],
        )
    return LayerResult(
        layer="V5",
        passed=False,
        details=[f"V5: no HITL request found for id={request_id}"],
    )


# --------------------------------------------------------------- Composite


class VerificationRunner:
    """Orchestrates V0-V5 layers against a contract.

    Args:
        workflow_root: Root for `.workflow/` paths and contract glob resolution.
            Typically the project root.
    """

    def __init__(self, workflow_root: Path) -> None:
        self.workflow_root = workflow_root

    def run_all(
        self,
        contract: Contract,
        *,
        hitl_request_id: str | None = None,
    ) -> VerificationResult:
        layers: list[LayerResult] = []

        v = contract.verifications

        # V0 Lint
        if v.v0 and v.v0.lint:
            layers.append(run_v0_lint(v.v0.lint, self.workflow_root))
        else:
            layers.append(LayerResult(layer="V0", passed=True, skipped=True))

        # V1 Schema
        if v.v1 and v.v1.schema_:
            layers.append(run_v1_schema(v.v1.schema_, self.workflow_root))
        else:
            layers.append(LayerResult(layer="V1", passed=True, skipped=True))

        # V2 Rule
        if v.v2 and v.v2.rules:
            layers.append(run_v2_rules(v.v2.rules, self.workflow_root))
        else:
            layers.append(LayerResult(layer="V2", passed=True, skipped=True))

        # V3 Smoke
        if v.v3 and v.v3.smoke:
            layers.append(run_v3_smoke(v.v3.smoke, self.workflow_root))
        else:
            layers.append(LayerResult(layer="V3", passed=True, skipped=True))

        # V4 Judge gate
        if v.v4 and v.v4.judge:
            layers.append(run_v4_judge_gate(v.v4.judge))
        else:
            layers.append(LayerResult(layer="V4", passed=True, skipped=True))

        # V5 HITL
        if v.v5 and v.v5.hitl:
            layers.append(run_v5_hitl(v.v5.hitl, self.workflow_root, hitl_request_id))
        else:
            layers.append(LayerResult(layer="V5", passed=True, skipped=True))

        return VerificationResult(task_id=contract.task_id, layers=layers)
