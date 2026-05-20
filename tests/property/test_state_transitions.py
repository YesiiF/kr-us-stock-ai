"""Hypothesis property tests for engine.state_manager transitions.

Invariants:
    1. Any transition in the allow-list completes; ``current_state``
       reflects ``to_state`` and ``previous_state`` reflects the prior.
    2. ``last_transition_at`` always advances (never goes backwards) within
       a single process.
    3. Transitions listed under ``forbidden`` always raise
       ``StateTransitionForbiddenError`` regardless of allow-list contents.
"""

from __future__ import annotations

import string
from pathlib import Path

import pytest
import yaml
from hypothesis import given, settings
from hypothesis import strategies as st

from engine._errors import StateTransitionForbiddenError
from engine.state_manager import StateManager

_state_names = st.text(
    alphabet=string.ascii_uppercase + "_",
    min_size=1,
    max_size=12,
)


def _write_transitions(path: Path, allowed: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    spec: dict[str, object] = {
        "default": {
            "transitions": [
                {"from": frm, "to": to} for frm, to in allowed
            ]
        }
    }
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")


def _write_forbidden(path: Path, forbidden: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    spec: dict[str, object] = {
        "default": {
            "forbidden": [
                {"from": frm, "to": to} for frm, to in forbidden
            ]
        }
    }
    path.write_text(yaml.safe_dump(spec), encoding="utf-8")


@settings(max_examples=50, deadline=None)
@given(
    frm=_state_names,
    to=_state_names.filter(lambda s: True),
)
def test_allow_listed_transition_succeeds(
    tmp_path_factory: pytest.TempPathFactory,
    frm: str,
    to: str,
) -> None:
    if frm == to:
        return  # Same-state transitions are a separate concern.
    base = tmp_path_factory.mktemp("state-allow")
    state_path = base / "state.yaml"
    transitions_path = base / "transitions.yaml"
    _write_transitions(transitions_path, [(frm, to)])

    sm = StateManager(state_path, transitions_path=transitions_path)
    sm.write({"current_state": frm, "workflow_kind": "default"})
    new = sm.transition(to_state=to)
    assert new["current_state"] == to
    assert new["previous_state"] == frm


@settings(max_examples=50, deadline=None)
@given(
    frm=_state_names,
    to=_state_names,
)
def test_forbidden_transition_always_raises(
    tmp_path_factory: pytest.TempPathFactory,
    frm: str,
    to: str,
) -> None:
    if frm == to:
        return
    base = tmp_path_factory.mktemp("state-forbid")
    state_path = base / "state.yaml"
    transitions_path = base / "transitions.yaml"
    _write_forbidden(transitions_path, [(frm, to)])

    sm = StateManager(state_path, transitions_path=transitions_path)
    sm.write({"current_state": frm, "workflow_kind": "default"})

    with pytest.raises(StateTransitionForbiddenError) as excinfo:
        sm.transition(to_state=to)
    assert excinfo.value.from_state == frm
    assert excinfo.value.to_state == to


@settings(max_examples=50, deadline=None)
@given(
    states=st.lists(_state_names, min_size=2, max_size=6, unique=True),
)
def test_transition_timestamp_is_monotonic_within_process(
    tmp_path_factory: pytest.TempPathFactory,
    states: list[str],
) -> None:
    base = tmp_path_factory.mktemp("state-mono")
    state_path = base / "state.yaml"
    transitions_path = base / "transitions.yaml"
    pairs = [(states[i], states[i + 1]) for i in range(len(states) - 1)]
    _write_transitions(transitions_path, pairs)

    sm = StateManager(state_path, transitions_path=transitions_path)
    sm.write({"current_state": states[0], "workflow_kind": "default"})

    last_ts: str | None = None
    for to in states[1:]:
        new = sm.transition(to_state=to)
        ts: str = new["last_transition_at"]
        if last_ts is not None:
            assert ts >= last_ts  # ISO 8601 lexicographic == chronological
        last_ts = ts
