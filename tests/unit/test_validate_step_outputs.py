"""Tests for engine.validate_step_outputs."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from engine._errors import EngineError
from engine.validate_step_outputs import StepOutputValidator


def _write_registry(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_validate_step_passes_when_required_output_exists(workflow_dir: Path) -> None:
    (workflow_dir / "outputs").mkdir()
    (workflow_dir / "outputs" / "kr-eod-2026-05-19.parquet").write_bytes(b"")
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "data-fetch-kr-eod": {
                    "phase": "research",
                    "agent": "kr-data-fetcher",
                    "outputs": [
                        {
                            "path_glob": "outputs/kr-eod-*.parquet",
                            "required": True,
                        },
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    r = v.validate_step("data-fetch-kr-eod")
    assert r.passed is True


def test_validate_step_fails_when_required_output_missing(workflow_dir: Path) -> None:
    (workflow_dir / "outputs").mkdir()
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "data-fetch-kr-eod": {
                    "phase": "research",
                    "agent": "kr-data-fetcher",
                    "outputs": [
                        {
                            "path_glob": "outputs/kr-eod-*.parquet",
                            "required": True,
                        },
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    r = v.validate_step("data-fetch-kr-eod")
    assert r.passed is False
    assert "no files matched" in r.outputs[0].issues[0]


def test_validate_step_optional_output_ok_when_missing(workflow_dir: Path) -> None:
    (workflow_dir / "outputs").mkdir()
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "data-fetch": {
                    "phase": "research",
                    "agent": "kr-data-fetcher",
                    "outputs": [
                        {
                            "path_glob": "outputs/optional-*.json",
                            "required": False,
                        },
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    r = v.validate_step("data-fetch")
    assert r.passed is True


def test_validate_step_schema_check(workflow_dir: Path) -> None:
    out = workflow_dir / "outputs"
    out.mkdir()
    (out / "meta.json").write_text(json.dumps({"q": 5}), encoding="utf-8")
    schemas = workflow_dir / "contracts"
    schemas.mkdir()
    (schemas / "meta.schema.json").write_text(
        json.dumps(
            {
                "type": "object",
                "required": ["q"],
                "properties": {"q": {"type": "integer"}},
            }
        ),
        encoding="utf-8",
    )
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "data-fetch": {
                    "phase": "research",
                    "agent": "x",
                    "outputs": [
                        {
                            "path_glob": "outputs/meta.json",
                            "required": True,
                            "schema": "contracts/meta.schema.json",
                        },
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    r = v.validate_step("data-fetch")
    assert r.passed is True


def test_validate_step_schema_fail(workflow_dir: Path) -> None:
    out = workflow_dir / "outputs"
    out.mkdir()
    (out / "meta.json").write_text(
        json.dumps({"q": "not-an-int"}), encoding="utf-8"
    )
    schemas = workflow_dir / "contracts"
    schemas.mkdir()
    (schemas / "meta.schema.json").write_text(
        json.dumps(
            {"type": "object", "properties": {"q": {"type": "integer"}}}
        ),
        encoding="utf-8",
    )
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "data-fetch": {
                    "phase": "research",
                    "agent": "x",
                    "outputs": [
                        {
                            "path_glob": "outputs/meta.json",
                            "required": True,
                            "schema": "contracts/meta.schema.json",
                        },
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    r = v.validate_step("data-fetch")
    assert r.passed is False


def test_validate_step_unknown_id_raises(workflow_dir: Path) -> None:
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(registry, {"steps": {}})
    v = StepOutputValidator(registry, workflow_dir)
    with pytest.raises(EngineError):
        v.validate_step("nope")


def test_validate_step_missing_registry_raises(workflow_dir: Path) -> None:
    registry = workflow_dir / "step-registry.yaml"
    v = StepOutputValidator(registry, workflow_dir)
    with pytest.raises(EngineError):
        v.validate_step("anything")


def test_validate_step_invalid_registry_schema_raises(workflow_dir: Path) -> None:
    registry = workflow_dir / "step-registry.yaml"
    _write_registry(
        registry,
        {
            "steps": {
                "x": {
                    "phase": "p",
                    "agent": "a",
                    "outputs": [
                        # Missing required `path_glob`.
                        {"required": True},
                    ],
                }
            }
        },
    )
    v = StepOutputValidator(registry, workflow_dir)
    with pytest.raises(EngineError):
        v.validate_step("x")
