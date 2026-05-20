"""Orchestrator-only writer for `state.yaml` (FSM control plane).

This module enforces the single-writer SOT invariant for `state.yaml`:
    - Only the L2 Orchestrator process should construct StateManager.
    - File-lock serializes writes (portalocker via SingleWriterLock).
    - Writes are atomic via temp-file + os.replace.
    - Forbidden transitions enforced against `transitions.yaml`.

State YAML schema (example)::

    workflow_id: kr-us-eod-2026q2
    current_phase: implementation
    current_task: order-router-kr
    current_state: PENDING
    trust_level: L2
    br_current: 5
    hitl_pending: req-abc123
    kill_switch_state: ARMED
    last_transition_at: 2026-05-19T15:30:00+09:00
    broker_circuits:
        kis: CLOSED
        alpaca: CLOSED

Transitions YAML schema (example)::

    trading_eod:
        states: [INIT, RESEARCH, PLANNING, ORDERED, COMPENSATING, HALTED, COMPLETED]
        initial: INIT
        transitions:
            - from: INIT
              to: RESEARCH
            - from: PLANNING
              to: ORDERED
              br: 5
        forbidden:
            - from: PENDING
              to: COMPLETED
"""

from __future__ import annotations

import os
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

import yaml

from engine._errors import (
    EngineError,
    StateTransitionForbiddenError,
)
from engine.sot import SingleWriterLock


class StateManager:
    """Atomic, lock-guarded reader/writer for `state.yaml`.

    Only the orchestrator should construct this with the project's
    `.workflow/state.yaml`. Subagents must never instantiate.

    Args:
        state_path: Path to state.yaml.
        transitions_path: Path to transitions.yaml.
        lock_timeout_seconds: Timeout for lock acquisition.

    Attributes:
        state_path: Path to the state file.
        transitions_path: Path to the transitions file.
    """

    def __init__(
        self,
        state_path: Path,
        *,
        transitions_path: Path | None = None,
        lock_timeout_seconds: float = 10.0,
    ) -> None:
        self.state_path = state_path
        self.transitions_path = transitions_path
        self._lock_path = state_path.with_suffix(state_path.suffix + ".lock")
        self._lock_timeout = lock_timeout_seconds

    # ------------------------------------------------------------------ Read

    def read(self) -> dict[str, Any]:
        """Read state.yaml; return empty dict if file does not exist."""
        if not self.state_path.exists():
            return {}
        with self.state_path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return cast(dict[str, Any], data) if isinstance(data, dict) else {}

    # ------------------------------------------------------------------ Write

    def write(self, new_state: dict[str, Any]) -> None:
        """Replace state.yaml atomically.

        Acquires the file lock, writes to a temp file, fsyncs, then
        os.replace's onto the destination (POSIX-atomic on same filesystem).

        Raises:
            ConcurrentWriteError: If the lock cannot be acquired in time.
        """
        with SingleWriterLock(self._lock_path, timeout_seconds=self._lock_timeout):
            self._write_locked(new_state)

    def transition(
        self,
        *,
        to_state: str,
        new_phase: str | None = None,
        new_task: str | None = None,
        workflow_kind: str | None = None,
        extra_updates: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Transition current_state to `to_state` after checking transitions.yaml.

        Acquires the lock once for the full read-validate-write cycle.

        Args:
            to_state: Target state name.
            new_phase: Optional new phase to set.
            new_task: Optional new task id to set.
            workflow_kind: Used to look up transitions; if None, falls back to
                `state['workflow_kind']` if present, else 'default'.
            extra_updates: Additional keys to set / overwrite in state.yaml.

        Returns:
            The new state dict after writing.

        Raises:
            StateTransitionForbiddenError: If the transition is not allowed.
            ConcurrentWriteError: If the lock cannot be acquired.
        """
        with SingleWriterLock(self._lock_path, timeout_seconds=self._lock_timeout):
            current = self._read_locked()
            from_state = str(current.get("current_state", "INIT"))

            kind = workflow_kind or str(current.get("workflow_kind", "default"))
            self._check_transition_allowed(kind, from_state, to_state)

            new_state = dict(current)
            new_state["current_state"] = to_state
            if new_phase is not None:
                new_state["current_phase"] = new_phase
            if new_task is not None:
                new_state["current_task"] = new_task
            # `timespec='microseconds'` ensures the microsecond component is
            # always serialized (even when zero), so that lexicographic
            # comparison of two timestamps matches chronological order.
            new_state["last_transition_at"] = datetime.now(UTC).isoformat(
                timespec="microseconds"
            )
            new_state["previous_state"] = from_state

            if extra_updates:
                new_state.update(extra_updates)

            self._write_locked(new_state)
            return new_state

    # -------------------------------------------------------------- Internals

    def _read_locked(self) -> dict[str, Any]:
        """Read state.yaml assuming the caller already holds the lock."""
        return self.read()

    def _write_locked(self, new_state: dict[str, Any]) -> None:
        """Write atomically; the caller must already hold the lock."""
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_path = self.state_path.with_suffix(self.state_path.suffix + ".tmp")
        with tmp_path.open("w", encoding="utf-8") as f:
            yaml.safe_dump(new_state, f, sort_keys=False, allow_unicode=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, self.state_path)

    def _check_transition_allowed(
        self, kind: str, from_state: str, to_state: str
    ) -> None:
        """Validate the transition against transitions.yaml.

        If `transitions_path` is None or the file does not exist, the
        transition is allowed (open mode for early bootstrapping).

        Raises:
            StateTransitionForbiddenError: If forbidden or not in allow list.
        """
        if self.transitions_path is None or not self.transitions_path.exists():
            return

        with self.transitions_path.open("r", encoding="utf-8") as f:
            raw = yaml.safe_load(f) or {}

        if not isinstance(raw, dict):
            raise EngineError(
                f"transitions.yaml root must be a mapping, got {type(raw).__name__}",
                context={"path": str(self.transitions_path)},
            )

        kind_spec = raw.get(kind, {})
        if not isinstance(kind_spec, dict):
            return  # No spec for this workflow kind -> permissive.

        forbidden = kind_spec.get("forbidden", []) or []
        for entry in forbidden:
            if (
                isinstance(entry, dict)
                and entry.get("from") == from_state
                and entry.get("to") == to_state
            ):
                raise StateTransitionForbiddenError(from_state, to_state)

        allowed_list = kind_spec.get("transitions", []) or []
        if not allowed_list:
            return  # No explicit list -> permissive (only forbidden rules apply).

        allowed: list[str] = []
        for entry in allowed_list:
            if not isinstance(entry, dict):
                continue
            efrom = entry.get("from")
            eto = entry.get("to")
            if efrom == "*" or efrom == from_state:
                allowed.append(str(eto))
                if eto == to_state:
                    return

        raise StateTransitionForbiddenError(from_state, to_state, allowed=allowed)
