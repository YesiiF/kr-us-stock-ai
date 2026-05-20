"""Tests for engine.workflow_engine.WorkflowEngine + CLI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

from engine._errors import EngineError
from engine.workflow_engine import WorkflowEngine, main


@pytest.fixture
def project_root(tmp_path: Path) -> Path:
    """A minimal project root with step-registry + dispatch-map."""
    (tmp_path / ".workflow").mkdir()
    (tmp_path / "step-registry.yaml").write_text(
        yaml.safe_dump(
            {
                "steps": {
                    "data-fetch-kr-eod": {
                        "phase": "1-research",
                        "agent": "kr-data-fetcher",
                        "br": 1,
                        "outputs": [
                            {"path_glob": "outputs/kr-eod-*.parquet", "required": True}
                        ],
                    },
                    "order-router-kr": {
                        "phase": "3-implementation",
                        "agent": "kr-order-router",
                        "br": 5,
                        "outputs": [
                            {"path_glob": "outputs/kr-order-response-*.json", "required": True}
                        ],
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    (tmp_path / "agent-dispatch-map.yaml").write_text(
        yaml.safe_dump(
            {
                "dispatch": {
                    "data-fetch-kr-eod": {
                        "agent": "kr-data-fetcher",
                        "skills": ["kr-fundamentals-fetcher"],
                        "tools": ["Bash", "Read", "Write"],
                    },
                    "order-router-kr": {
                        "agent": "kr-order-router",
                        "fallback_agents": [],
                        "skills": ["kis-dedup-checker", "kr-bracket-simulator"],
                        "tools": ["Read", "Write"],
                    },
                }
            }
        ),
        encoding="utf-8",
    )
    return tmp_path


def test_next_step_returns_init_when_no_state(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    ns = e.next_step()
    assert ns.action == "init"
    assert ns.step_id is None


def test_next_step_returns_continue_for_running_workflow(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    e.initialize(
        workflow_id="wf-1",
        workflow_kind="trading_eod",
        initial_state="RESEARCH",
        initial_phase="1-research",
        initial_task="data-fetch-kr-eod",
    )
    ns = e.next_step()
    assert ns.action == "continue"
    assert ns.step_id == "data-fetch-kr-eod"
    assert ns.phase == "1-research"
    assert ns.current_state == "RESEARCH"


def test_next_step_returns_halted(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    e.initialize(workflow_id="wf-2", workflow_kind="trading_eod", initial_state="HALTED")
    ns = e.next_step()
    assert ns.action == "halted"


def test_next_step_returns_completed(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    e.initialize(workflow_id="wf-3", workflow_kind="trading_eod", initial_state="COMPLETED")
    ns = e.next_step()
    assert ns.action == "completed"


def test_get_dispatch_returns_agent_and_outputs(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    d = e.get_dispatch("data-fetch-kr-eod")
    assert d.agent == "kr-data-fetcher"
    assert d.skills == ["kr-fundamentals-fetcher"]
    assert d.tools == ["Bash", "Read", "Write"]
    assert d.br == 1
    assert d.output_paths == ["outputs/kr-eod-*.parquet"]


def test_get_dispatch_for_br5_task(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    d = e.get_dispatch("order-router-kr")
    assert d.agent == "kr-order-router"
    assert "kis-dedup-checker" in d.skills
    assert d.br == 5


def test_get_dispatch_unknown_step_raises(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    with pytest.raises(EngineError):
        e.get_dispatch("nope")


def test_get_dispatch_missing_dispatch_map_raises(tmp_path: Path) -> None:
    (tmp_path / ".workflow").mkdir()
    (tmp_path / "step-registry.yaml").write_text(
        yaml.safe_dump({"steps": {"x": {"phase": "p", "agent": "a", "outputs": []}}}),
        encoding="utf-8",
    )
    # No dispatch map written.
    e = WorkflowEngine(tmp_path)
    with pytest.raises(EngineError):
        e.get_dispatch("x")


def test_get_dispatch_invalid_dispatch_map_raises(tmp_path: Path) -> None:
    (tmp_path / ".workflow").mkdir()
    (tmp_path / "step-registry.yaml").write_text(
        yaml.safe_dump({"steps": {"x": {"phase": "p", "agent": "a", "outputs": []}}}),
        encoding="utf-8",
    )
    (tmp_path / "agent-dispatch-map.yaml").write_text(
        "not-a-mapping", encoding="utf-8"
    )
    e = WorkflowEngine(tmp_path)
    with pytest.raises(EngineError):
        e.get_dispatch("x")


def test_initialize_and_transition_round_trip(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    e.initialize(
        workflow_id="wf-rt",
        workflow_kind="trading_eod",
        initial_state="INIT",
    )
    new = e.transition(to_state="RESEARCH", new_phase="1-research")
    assert new["current_state"] == "RESEARCH"
    assert new["current_phase"] == "1-research"
    assert new["workflow_id"] == "wf-rt"
    # kill_switch armed survives.
    assert new["kill_switch_state"] == "ARMED"


def test_current_state_reads_state_yaml(project_root: Path) -> None:
    e = WorkflowEngine(project_root)
    e.initialize(workflow_id="wf-c", workflow_kind="trading_eod")
    state = e.current_state()
    assert state["workflow_id"] == "wf-c"
    assert state["current_state"] == "INIT"


# ----------------------------------------------------------- CLI


def test_cli_next_step_json(
    project_root: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(["--project-root", str(project_root), "next-step"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["action"] == "init"


def test_cli_get_dispatch_json(
    project_root: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        ["--project-root", str(project_root), "get-dispatch", "data-fetch-kr-eod"]
    )
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["agent"] == "kr-data-fetcher"
    assert out["br"] == 1


def test_cli_initialize_then_current_state(
    project_root: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        [
            "--project-root", str(project_root),
            "initialize",
            "--workflow-id", "wf-x",
            "--workflow-kind", "trading_eod",
            "--initial-state", "INIT",
            "--phase", "1-research",
            "--task", "data-fetch-kr-eod",
        ]
    )
    assert rc == 0
    capsys.readouterr()  # drain
    rc = main(["--project-root", str(project_root), "current-state"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["state"]["workflow_id"] == "wf-x"
    assert out["state"]["current_task"] == "data-fetch-kr-eod"


def test_cli_transition_then_next_step(
    project_root: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    main(
        [
            "--project-root", str(project_root),
            "initialize",
            "--workflow-id", "wf-t",
            "--workflow-kind", "trading_eod",
        ]
    )
    capsys.readouterr()
    rc = main(
        [
            "--project-root", str(project_root),
            "transition",
            "--to", "RESEARCH",
            "--phase", "1-research",
            "--task", "data-fetch-kr-eod",
        ]
    )
    assert rc == 0
    capsys.readouterr()
    rc = main(["--project-root", str(project_root), "next-step"])
    assert rc == 0
    out = json.loads(capsys.readouterr().out)
    assert out["action"] == "continue"
    assert out["step_id"] == "data-fetch-kr-eod"


def test_cli_unknown_step_returns_error(
    project_root: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    rc = main(
        ["--project-root", str(project_root), "get-dispatch", "missing"]
    )
    assert rc == 2
    err = json.loads(capsys.readouterr().err)
    assert "error" in err


def test_cli_real_project_files_are_consistent(tmp_path: Path) -> None:
    """Verify the project's actual step-registry + dispatch-map load cleanly.

    This is a regression test: any step listed in step-registry.yaml must
    also have a dispatch entry, and vice versa.
    """
    root = Path(__file__).resolve().parents[2]
    if not (root / "step-registry.yaml").exists():
        pytest.skip("project not laid out yet")
    e = WorkflowEngine(root)
    # Load both via the engine.
    registry_steps = list(e._step_validator._load().steps.keys())  # noqa: SLF001
    dispatch_steps = list(e._load_dispatch_map().dispatch.keys())  # noqa: SLF001
    assert sorted(registry_steps) == sorted(dispatch_steps)
