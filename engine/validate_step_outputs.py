"""Step-output validator.

Reads `step-registry.yaml` and verifies that each declared output file
exists and (optionally) passes a JSON Schema. This is a fast pre-check
before running the full V0-V5 pipeline, used by the orchestrator at
phase boundaries.

step-registry.yaml schema (illustrative)::

    steps:
        data-fetch-kr-eod:
            phase: research
            agent: kr-data-fetcher
            outputs:
                - path_glob: outputs/kr-eod-*.parquet
                  required: true
                - path_glob: outputs/kr-eod-*.metadata.json
                  required: false
                  schema: contracts/kr-eod-metadata.schema.json
            verification_contract: contracts/data-fetch-kr-eod.contract.yaml
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import jsonschema
import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine._errors import EngineError


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class OutputSpec(_Strict):
    """One declared output for a step."""

    path_glob: str
    required: bool = True
    schema_: str | None = Field(default=None, alias="schema")


class StepSpec(_Strict):
    """One step entry in the registry."""

    phase: str
    agent: str
    outputs: list[OutputSpec] = Field(default_factory=list)
    verification_contract: str | None = None
    br: int = Field(ge=1, le=5, default=1)


class StepRegistry(_Strict):
    """Top-level step registry document."""

    steps: dict[str, StepSpec]


@dataclass(frozen=True)
class OutputValidation:
    """Per-output validation outcome."""

    path_glob: str
    matched_files: list[Path]
    required: bool
    passed: bool
    issues: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class StepValidation:
    """Aggregate validation outcome for a step."""

    step_id: str
    outputs: list[OutputValidation]

    @property
    def passed(self) -> bool:
        return all(o.passed for o in self.outputs)


class StepOutputValidator:
    """Validates step outputs against `step-registry.yaml`.

    Args:
        registry_path: Path to step-registry.yaml.
        workflow_root: Root for resolving glob patterns and schema paths.
    """

    def __init__(self, registry_path: Path, workflow_root: Path) -> None:
        self.registry_path = registry_path
        self.workflow_root = workflow_root
        self._registry: StepRegistry | None = None

    def _load(self) -> StepRegistry:
        if self._registry is not None:
            return self._registry
        if not self.registry_path.exists():
            raise EngineError(
                f"step-registry.yaml not found at {self.registry_path}",
                context={"path": str(self.registry_path)},
            )
        raw = yaml.safe_load(self.registry_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise EngineError("step-registry.yaml root must be a mapping")
        try:
            registry = StepRegistry.model_validate(raw)
        except Exception as e:
            raise EngineError(
                f"step-registry.yaml failed schema validation: {e}",
                context={"path": str(self.registry_path)},
            ) from e
        self._registry = registry
        return registry

    def get_step(self, step_id: str) -> StepSpec:
        registry = self._load()
        if step_id not in registry.steps:
            raise EngineError(
                f"Step '{step_id}' not in registry",
                context={"step_id": step_id, "known": list(registry.steps)},
            )
        return registry.steps[step_id]

    def validate_step(self, step_id: str) -> StepValidation:
        """Validate all declared outputs for a step."""
        step = self.get_step(step_id)
        outputs: list[OutputValidation] = []
        for out in step.outputs:
            outputs.append(self._validate_one_output(out))
        return StepValidation(step_id=step_id, outputs=outputs)

    def _validate_one_output(self, out: OutputSpec) -> OutputValidation:
        matched = sorted(self.workflow_root.glob(out.path_glob))
        issues: list[str] = []

        if not matched:
            if out.required:
                issues.append(f"no files matched '{out.path_glob}'")
                return OutputValidation(
                    path_glob=out.path_glob,
                    matched_files=[],
                    required=out.required,
                    passed=False,
                    issues=issues,
                )
            return OutputValidation(
                path_glob=out.path_glob,
                matched_files=[],
                required=out.required,
                passed=True,
                issues=[],
            )

        if out.schema_:
            schema_path = (self.workflow_root / out.schema_).resolve()
            if not schema_path.exists():
                issues.append(f"schema file missing: {schema_path}")
                return OutputValidation(
                    path_glob=out.path_glob,
                    matched_files=matched,
                    required=out.required,
                    passed=False,
                    issues=issues,
                )
            try:
                schema = json.loads(schema_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as e:
                issues.append(f"schema JSON invalid: {e}")
                return OutputValidation(
                    path_glob=out.path_glob,
                    matched_files=matched,
                    required=out.required,
                    passed=False,
                    issues=issues,
                )
            for path in matched:
                doc = self._load_document(path)
                if doc is None:
                    issues.append(f"could not load {path}")
                    continue
                try:
                    jsonschema.validate(instance=doc, schema=schema)
                except jsonschema.ValidationError as e:
                    issues.append(f"{path}: {e.message}")

        return OutputValidation(
            path_glob=out.path_glob,
            matched_files=matched,
            required=out.required,
            passed=not issues,
            issues=issues,
        )

    @staticmethod
    def _load_document(path: Path) -> object | None:
        text = path.read_text(encoding="utf-8")
        try:
            if path.suffix in (".yaml", ".yml"):
                return yaml.safe_load(text)
            if path.suffix == ".json":
                return json.loads(text)
        except (yaml.YAMLError, json.JSONDecodeError):
            return None
        # Unsupported extension: load as opaque text (skip schema check).
        return None
