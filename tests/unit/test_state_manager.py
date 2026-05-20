"""Tests for engine.state_manager.StateManager."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from engine._errors import StateTransitionForbiddenError
from engine.state_manager import StateManager


def _write_yaml(path: Path, data: dict[str, object]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")


def test_read_returns_empty_dict_when_file_missing(workflow_dir: Path) -> None:
    sm = StateManager(workflow_dir / "state.yaml")
    assert sm.read() == {}


def test_write_then_read_round_trip(workflow_dir: Path) -> None:
    sm = StateManager(workflow_dir / "state.yaml")
    payload = {
        "workflow_id": "kr-us-eod-2026q2",
        "current_phase": "research",
        "current_state": "INIT",
        "trust_level": "L1",
    }
    sm.write(payload)
    assert sm.read() == payload


def test_write_uses_atomic_replace(workflow_dir: Path) -> None:
    """The state file is rewritten atomically (no partial state seen)."""
    state_path = workflow_dir / "state.yaml"
    sm = StateManager(state_path)
    sm.write({"current_state": "INIT"})
    sm.write({"current_state": "RESEARCH"})
    # Temp file should not linger after a successful write.
    leftover_tmp = list(workflow_dir.glob("state.yaml.tmp"))
    assert leftover_tmp == []
    assert sm.read()["current_state"] == "RESEARCH"


def test_transition_without_transitions_yaml_is_permissive(
    workflow_dir: Path,
) -> None:
    sm = StateManager(workflow_dir / "state.yaml")
    sm.write({"current_state": "INIT"})
    new = sm.transition(to_state="RESEARCH", new_phase="research")
    assert new["current_state"] == "RESEARCH"
    assert new["current_phase"] == "research"
    assert new["previous_state"] == "INIT"
    assert "last_transition_at" in new


def test_transition_respects_forbidden_rule(workflow_dir: Path) -> None:
    transitions_path = workflow_dir / "transitions.yaml"
    _write_yaml(
        transitions_path,
        {
            "default": {
                "states": ["INIT", "PENDING", "COMPLETED"],
                "forbidden": [
                    {"from": "PENDING", "to": "COMPLETED"},
                ],
            }
        },
    )
    state_path = workflow_dir / "state.yaml"
    sm = StateManager(state_path, transitions_path=transitions_path)
    sm.write({"current_state": "PENDING", "workflow_kind": "default"})

    with pytest.raises(StateTransitionForbiddenError) as excinfo:
        sm.transition(to_state="COMPLETED")

    assert excinfo.value.from_state == "PENDING"
    assert excinfo.value.to_state == "COMPLETED"
    # State must remain unchanged on rejection.
    assert sm.read()["current_state"] == "PENDING"


def test_transition_respects_allow_list(workflow_dir: Path) -> None:
    transitions_path = workflow_dir / "transitions.yaml"
    _write_yaml(
        transitions_path,
        {
            "default": {
                "states": ["INIT", "RESEARCH", "PLANNING", "ORDERED"],
                "transitions": [
                    {"from": "INIT", "to": "RESEARCH"},
                    {"from": "RESEARCH", "to": "PLANNING"},
                    {"from": "PLANNING", "to": "ORDERED"},
                ],
            }
        },
    )
    state_path = workflow_dir / "state.yaml"
    sm = StateManager(state_path, transitions_path=transitions_path)
    sm.write({"current_state": "INIT", "workflow_kind": "default"})

    # Allowed: INIT -> RESEARCH
    sm.transition(to_state="RESEARCH")
    # Disallowed (not in list): RESEARCH -> ORDERED (must go through PLANNING)
    with pytest.raises(StateTransitionForbiddenError):
        sm.transition(to_state="ORDERED")
    assert sm.read()["current_state"] == "RESEARCH"


def test_transition_wildcard_from_allows_any(workflow_dir: Path) -> None:
    transitions_path = workflow_dir / "transitions.yaml"
    _write_yaml(
        transitions_path,
        {
            "default": {
                "transitions": [
                    {"from": "*", "to": "HALTED"},
                ],
            }
        },
    )
    sm = StateManager(workflow_dir / "state.yaml", transitions_path=transitions_path)
    sm.write({"current_state": "ORDERED", "workflow_kind": "default"})
    sm.transition(to_state="HALTED")
    assert sm.read()["current_state"] == "HALTED"


def test_transition_records_timestamp_and_previous(workflow_dir: Path) -> None:
    sm = StateManager(workflow_dir / "state.yaml")
    sm.write({"current_state": "INIT"})
    new = sm.transition(to_state="RESEARCH")
    assert new["previous_state"] == "INIT"
    assert isinstance(new["last_transition_at"], str)


def test_transition_applies_extra_updates(workflow_dir: Path) -> None:
    sm = StateManager(workflow_dir / "state.yaml")
    sm.write({"current_state": "INIT"})
    new = sm.transition(
        to_state="RESEARCH",
        new_task="data-fetch-kr-eod",
        extra_updates={"br_current": 1, "kill_switch_state": "ARMED"},
    )
    assert new["current_task"] == "data-fetch-kr-eod"
    assert new["br_current"] == 1
    assert new["kill_switch_state"] == "ARMED"
