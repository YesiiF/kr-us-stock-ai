"""Workflow execution engine — CLI + library interface.

The execution engine is the deterministic spine of the system. It reads
``state.yaml`` (FSM control plane), consults ``step-registry.yaml`` for
the canonical mapping of step→agent→outputs, and consults
``agent-dispatch-map.yaml`` to decide which subagent to spawn for the
current step.

CLI usage::

    python -m engine.workflow_engine next-step
    python -m engine.workflow_engine get-dispatch <step_id>
    python -m engine.workflow_engine transition --to ORDERED [--phase implementation]
    python -m engine.workflow_engine current-state

Output is JSON on stdout so calling shell scripts / orchestrators can
parse deterministically. Errors are written to stderr and exit code is
non-zero.

This is the P1 (Priority 1 hallucination prevention) layer: the LLM
never decides "what step to run next" — it asks the engine.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, Field

from engine._errors import EngineError
from engine.state_manager import StateManager
from engine.validate_step_outputs import StepOutputValidator, StepSpec


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class DispatchEntry(_Strict):
    """One entry in agent-dispatch-map.yaml.

    Attributes:
        agent: Primary subagent name.
        fallback_agents: Optional ordered list of fallbacks.
        skills: Required skills for this dispatch.
        tools: Allowlisted tools (subset of Claude Code's tool roster).
    """

    agent: str
    fallback_agents: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    tools: list[str] = Field(default_factory=list)


class DispatchMap(_Strict):
    """Top-level agent-dispatch-map.yaml document."""

    dispatch: dict[str, DispatchEntry]


@dataclass(frozen=True)
class NextStep:
    """Result of `next-step` query."""

    step_id: str | None
    phase: str | None
    action: str
    current_state: str | None
    reason: str


@dataclass(frozen=True)
class Dispatch:
    """Result of `get-dispatch` query."""

    step_id: str
    agent: str
    fallback_agents: list[str]
    skills: list[str]
    tools: list[str]
    output_paths: list[str]
    br: int


class WorkflowEngine:
    """Library interface for the execution engine.

    Args:
        project_root: Project root directory.
    """

    def __init__(self, project_root: Path) -> None:
        self.project_root = project_root
        self.workflow_dir = project_root / ".workflow"
        self.state_path = self.workflow_dir / "state.yaml"
        self.transitions_path = self.workflow_dir / "transitions.yaml"
        self.step_registry_path = project_root / "step-registry.yaml"
        self.dispatch_map_path = project_root / "agent-dispatch-map.yaml"

        self._state_manager = StateManager(
            self.state_path,
            transitions_path=self.transitions_path
            if self.transitions_path.exists()
            else None,
        )
        self._step_validator = StepOutputValidator(
            self.step_registry_path, project_root
        )
        self._dispatch_map: DispatchMap | None = None

    # ------------------------------------------------------------------ Read

    def current_state(self) -> dict[str, Any]:
        """Return the current state.yaml contents (empty dict if absent)."""
        return self._state_manager.read()

    def get_step(self, step_id: str) -> StepSpec:
        """Return the StepSpec for a step id from step-registry.yaml."""
        return self._step_validator.get_step(step_id)

    def _load_dispatch_map(self) -> DispatchMap:
        if self._dispatch_map is not None:
            return self._dispatch_map
        if not self.dispatch_map_path.exists():
            raise EngineError(
                f"agent-dispatch-map.yaml not found at {self.dispatch_map_path}",
                context={"path": str(self.dispatch_map_path)},
            )
        raw = yaml.safe_load(self.dispatch_map_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise EngineError("agent-dispatch-map.yaml root must be a mapping")
        try:
            self._dispatch_map = DispatchMap.model_validate(raw)
        except Exception as e:
            raise EngineError(
                f"agent-dispatch-map.yaml failed schema validation: {e}"
            ) from e
        return self._dispatch_map

    # ---------------------------------------------------------------- Queries

    def get_dispatch(self, step_id: str) -> Dispatch:
        """Resolve the subagent + skills + tools + outputs for a step.

        Raises:
            EngineError: If step or dispatch entry is missing.
        """
        step = self.get_step(step_id)
        dmap = self._load_dispatch_map()
        if step_id not in dmap.dispatch:
            raise EngineError(
                f"No dispatch entry for step '{step_id}'",
                context={"step_id": step_id, "known": list(dmap.dispatch)},
            )
        entry = dmap.dispatch[step_id]
        return Dispatch(
            step_id=step_id,
            agent=entry.agent,
            fallback_agents=list(entry.fallback_agents),
            skills=list(entry.skills),
            tools=list(entry.tools),
            output_paths=[o.path_glob for o in step.outputs],
            br=step.br,
        )

    def next_step(self) -> NextStep:
        """Decide the next deterministic action based on current state.

        Returns NextStep with one of these ``action`` values:
            - "init": no state yet; orchestrator should construct initial state.
            - "continue": current state is a normal in-flight state; orchestrator
              should continue with the current step.
            - "halted": state is HALTED; orchestrator must wait for human.
            - "completed": state is COMPLETED; workflow finished.
        """
        state = self.current_state()
        if not state:
            return NextStep(
                step_id=None,
                phase=None,
                action="init",
                current_state=None,
                reason="state.yaml is missing or empty; initialize first",
            )

        current_state = state.get("current_state")
        current_phase = state.get("current_phase")
        current_task = state.get("current_task")

        if current_state == "HALTED":
            return NextStep(
                step_id=current_task,
                phase=current_phase,
                action="halted",
                current_state="HALTED",
                reason="HALTED state requires human intervention",
            )
        if current_state == "COMPLETED":
            return NextStep(
                step_id=current_task,
                phase=current_phase,
                action="completed",
                current_state="COMPLETED",
                reason="Workflow completed; no further automatic action",
            )

        return NextStep(
            step_id=current_task,
            phase=current_phase,
            action="continue",
            current_state=current_state,
            reason="Continue with current step",
        )

    # ----------------------------------------------------------------- Writes

    def transition(
        self,
        *,
        to_state: str,
        new_phase: str | None = None,
        new_task: str | None = None,
        workflow_kind: str | None = None,
        extra_updates: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Atomically transition the workflow state."""
        return self._state_manager.transition(
            to_state=to_state,
            new_phase=new_phase,
            new_task=new_task,
            workflow_kind=workflow_kind,
            extra_updates=extra_updates,
        )

    def initialize(
        self,
        *,
        workflow_id: str,
        workflow_kind: str,
        initial_state: str = "INIT",
        initial_phase: str | None = None,
        initial_task: str | None = None,
        trust_level: str = "L0",
    ) -> dict[str, Any]:
        """Write a fresh state.yaml for a new workflow run."""
        payload: dict[str, Any] = {
            "workflow_id": workflow_id,
            "workflow_kind": workflow_kind,
            "current_state": initial_state,
            "trust_level": trust_level,
            "kill_switch_state": "ARMED",
        }
        if initial_phase is not None:
            payload["current_phase"] = initial_phase
        if initial_task is not None:
            payload["current_task"] = initial_task
        self._state_manager.write(payload)
        return payload


# ------------------------------------------------------------- CLI


def _emit(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True))


def _err(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, ensure_ascii=False, sort_keys=True), file=sys.stderr)


def _cmd_next_step(engine: WorkflowEngine, _args: argparse.Namespace) -> int:
    result = engine.next_step()
    _emit({
        "step_id": result.step_id,
        "phase": result.phase,
        "action": result.action,
        "current_state": result.current_state,
        "reason": result.reason,
    })
    return 0


def _cmd_current_state(engine: WorkflowEngine, _args: argparse.Namespace) -> int:
    _emit({"state": engine.current_state()})
    return 0


def _cmd_get_dispatch(engine: WorkflowEngine, args: argparse.Namespace) -> int:
    d = engine.get_dispatch(args.step_id)
    _emit({
        "step_id": d.step_id,
        "agent": d.agent,
        "fallback_agents": d.fallback_agents,
        "skills": d.skills,
        "tools": d.tools,
        "output_paths": d.output_paths,
        "br": d.br,
    })
    return 0


def _cmd_transition(engine: WorkflowEngine, args: argparse.Namespace) -> int:
    new_state = engine.transition(
        to_state=args.to_state,
        new_phase=args.phase,
        new_task=args.task,
    )
    _emit({"state": new_state})
    return 0


def _cmd_initialize(engine: WorkflowEngine, args: argparse.Namespace) -> int:
    state = engine.initialize(
        workflow_id=args.workflow_id,
        workflow_kind=args.workflow_kind,
        initial_state=args.initial_state,
        initial_phase=args.phase,
        initial_task=args.task,
    )
    _emit({"state": state})
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="workflow_engine")
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root (default: cwd)",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("next-step", help="Query the next deterministic step")
    sub.add_parser("current-state", help="Print current state.yaml")

    p_get = sub.add_parser("get-dispatch", help="Resolve subagent for a step")
    p_get.add_argument("step_id")

    p_tr = sub.add_parser("transition", help="Transition the workflow state")
    p_tr.add_argument("--to", dest="to_state", required=True)
    p_tr.add_argument("--phase", default=None)
    p_tr.add_argument("--task", default=None)

    p_in = sub.add_parser("initialize", help="Write initial state.yaml")
    p_in.add_argument("--workflow-id", required=True)
    p_in.add_argument("--workflow-kind", required=True)
    p_in.add_argument("--initial-state", default="INIT")
    p_in.add_argument("--phase", default=None)
    p_in.add_argument("--task", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    project_root = Path(args.project_root).resolve()
    try:
        engine = WorkflowEngine(project_root)
        handlers = {
            "next-step": _cmd_next_step,
            "current-state": _cmd_current_state,
            "get-dispatch": _cmd_get_dispatch,
            "transition": _cmd_transition,
            "initialize": _cmd_initialize,
        }
        return handlers[args.cmd](engine, args)
    except EngineError as e:
        _err({"error": str(e), "context": e.context})
        return 2
    except Exception as e:
        _err({"error": f"{type(e).__name__}: {e}"})
        return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
