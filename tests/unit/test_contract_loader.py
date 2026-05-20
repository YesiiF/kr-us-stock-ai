"""Tests for engine.contracts.loader."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine._errors import EngineError
from engine.contracts import Contract, ContractLoader


def _write(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_load_returns_validated_contract(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    _write(
        contracts / "task-x.contract.yaml",
        {
            "task_id": "task-x",
            "br": 3,
            "verifications": {
                "v0": {
                    "lint": [{"kind": "yaml", "path_glob": "outputs/*.yaml"}],
                },
                "v1": {
                    "schema": {
                        "path": "contracts/x.schema.json",
                        "target_path_glob": "outputs/*.yaml",
                    },
                },
            },
        },
    )
    loader = ContractLoader(contracts)
    c = loader.load("task-x")
    assert isinstance(c, Contract)
    assert c.task_id == "task-x"
    assert c.br == 3
    assert c.verifications.v0 is not None
    assert c.verifications.v0.lint is not None
    assert c.verifications.v0.lint[0].kind == "yaml"


def test_load_caches_contract(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    _write(
        contracts / "task-y.contract.yaml",
        {"task_id": "task-y", "br": 1, "verifications": {}},
    )
    loader = ContractLoader(contracts)
    c1 = loader.load("task-y")
    c2 = loader.load("task-y")
    assert c1 is c2  # cached instance


def test_load_raises_when_missing(tmp_path: Path) -> None:
    loader = ContractLoader(tmp_path)
    with pytest.raises(EngineError) as excinfo:
        loader.load("missing")
    assert "Contract not found" in str(excinfo.value)


def test_load_raises_on_invalid_yaml(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    contracts.mkdir(parents=True)
    (contracts / "bad.contract.yaml").write_text(
        "::: invalid yaml :::", encoding="utf-8"
    )
    loader = ContractLoader(contracts)
    with pytest.raises(EngineError):
        loader.load("bad")


def test_load_raises_on_unknown_field(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    _write(
        contracts / "task-bad.contract.yaml",
        {
            "task_id": "task-bad",
            "br": 1,
            "verifications": {},
            "extra_unknown_key": "should-fail",
        },
    )
    loader = ContractLoader(contracts)
    with pytest.raises(EngineError):
        loader.load("task-bad")


def test_load_validates_br_range(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    _write(
        contracts / "task-z.contract.yaml",
        {"task_id": "task-z", "br": 99, "verifications": {}},
    )
    loader = ContractLoader(contracts)
    with pytest.raises(EngineError):
        loader.load("task-z")


def test_invalidate_clears_cache(tmp_path: Path) -> None:
    contracts = tmp_path / "contracts"
    _write(
        contracts / "task-a.contract.yaml",
        {"task_id": "task-a", "br": 2, "verifications": {}},
    )
    loader = ContractLoader(contracts)
    c1 = loader.load("task-a")
    loader.invalidate("task-a")
    c2 = loader.load("task-a")
    assert c1 is not c2
