"""Contract YAML loader and pydantic data models.

A contract file looks like::

    # contracts/order-router-kr.contract.yaml
    task_id: order-router-kr
    br: 5
    verifications:
        v0:
            lint:
                - kind: yaml
                  path_glob: outputs/orders-kr-*.yaml
        v1:
            schema:
                path: contracts/order.schema.json
                target_path_glob: outputs/orders-kr-*.yaml
        v2:
            rules:
                - field: quantity
                  op: gt
                  value: 0
                - field: price
                  op: gt
                  value: 0
        v3:
            smoke:
                - test_path: tests/smoke/test_order_placement.py
        v4:
            judge:
                sampling: 1.0
                family_count: 3
        v5:
            hitl:
                required: true
                timeout_seconds: 600

Schema is enforced by pydantic. Unknown keys are rejected (model_config
`extra='forbid'`) to surface typos early.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine._errors import EngineError


class _Strict(BaseModel):
    """Base model: forbid unknown keys (surface typos)."""

    model_config = ConfigDict(extra="forbid", frozen=True)


class LintSpec(_Strict):
    """V0 lint specification.

    ``kind`` ``jsonl`` lints JSON Lines files line by line (the journal is
    JSONL, not a single JSON document).
    """

    kind: Literal["yaml", "json", "jsonl", "python"]
    path_glob: str


class SchemaSpec(_Strict):
    """V1 schema specification."""

    path: str
    target_path_glob: str


class RuleSpec(_Strict):
    """V2 rule specification.

    Rule semantics: ``field`` is a dotted JSON path into the output document.
    ``op`` is one of: eq, ne, gt, ge, lt, le, in, not_in, regex.
    ``value`` is the comparison target.
    """

    field: str
    op: Literal["eq", "ne", "gt", "ge", "lt", "le", "in", "not_in", "regex"]
    value: Any
    target_path_glob: str | None = None


class SmokeSpec(_Strict):
    """V3 smoke specification."""

    test_path: str
    marker: str | None = None


class JudgeSpec(_Strict):
    """V4 LLM judge specification (interface only; backend pluggable)."""

    sampling: float = Field(ge=0.0, le=1.0, default=1.0)
    family_count: int = Field(ge=1, default=1)
    rubric_path: str | None = None


class HitlSpec(_Strict):
    """V5 HITL specification."""

    required: bool
    timeout_seconds: int = Field(gt=0, default=600)
    channels: list[Literal[
        "dashboard", "cc-permission", "telegram", "win11toast", "smtp"
    ]] | None = None


class VerificationSpec(_Strict):
    """Per-layer verification specification.

    Each layer is optional; absence means the layer is skipped for this task.
    """

    lint: list[LintSpec] | None = None
    schema_: SchemaSpec | None = Field(default=None, alias="schema")
    rules: list[RuleSpec] | None = None
    smoke: list[SmokeSpec] | None = None
    judge: JudgeSpec | None = None
    hitl: HitlSpec | None = None


class _VerificationsMap(_Strict):
    """Internal: holds v0..v5 sub-specs."""

    v0: VerificationSpec | None = None
    v1: VerificationSpec | None = None
    v2: VerificationSpec | None = None
    v3: VerificationSpec | None = None
    v4: VerificationSpec | None = None
    v5: VerificationSpec | None = None


class Contract(_Strict):
    """Full contract for one task.

    Attributes:
        task_id: Task identifier (must match `step-registry.yaml`).
        br: Blast-radius level (1-5).
        verifications: Per-layer verification spec.
    """

    task_id: str
    br: int = Field(ge=1, le=5)
    verifications: _VerificationsMap


class ContractLoader:
    """Load and cache contract files from disk."""

    def __init__(self, contracts_dir: Path) -> None:
        self.contracts_dir = contracts_dir
        self._cache: dict[str, Contract] = {}

    def load(self, task_id: str) -> Contract:
        """Load the contract for `task_id`.

        Returns:
            Parsed Contract instance.

        Raises:
            EngineError: If the file is missing, unreadable, or invalid YAML.
        """
        if task_id in self._cache:
            return self._cache[task_id]

        path = self.contracts_dir / f"{task_id}.contract.yaml"
        if not path.exists():
            raise EngineError(
                f"Contract not found for task '{task_id}' at {path}",
                context={"task_id": task_id, "path": str(path)},
            )
        try:
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        except yaml.YAMLError as e:
            raise EngineError(
                f"Failed to parse contract YAML for '{task_id}': {e}",
                context={"task_id": task_id, "path": str(path)},
            ) from e

        if not isinstance(raw, dict):
            raise EngineError(
                f"Contract YAML for '{task_id}' must be a mapping",
                context={"task_id": task_id},
            )

        try:
            contract = Contract.model_validate(raw)
        except Exception as e:
            raise EngineError(
                f"Contract for '{task_id}' failed schema validation: {e}",
                context={"task_id": task_id},
            ) from e

        self._cache[task_id] = contract
        return contract

    def invalidate(self, task_id: str | None = None) -> None:
        """Drop cached contract(s). If `task_id` is None, drop all."""
        if task_id is None:
            self._cache.clear()
        else:
            self._cache.pop(task_id, None)
