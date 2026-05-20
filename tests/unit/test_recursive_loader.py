"""Tests for engine.rlm.recursive_loader."""

from __future__ import annotations

from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.rlm import Artifact, Pointer, RecursiveLoader


def _make_pointer(
    *,
    session_id: str,
    workflow_id: str = "wf-1",
    parent_pointer: str | None = None,
    summary: str = "did stuff",
    phase: str | None = None,
    created_at: float = 1.0,
) -> Pointer:
    return Pointer(
        session_id=session_id,
        parent_pointer=parent_pointer,
        workflow_id=workflow_id,
        phase=phase,
        key_artifacts=[Artifact(path="outputs/x.yaml", role="thesis")],
        summary=summary,
        created_at=created_at,
    )


def test_write_and_read_round_trip(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        p = _make_pointer(session_id="s-1")
        path = r.write_pointer(p)
        assert path.exists()
        loaded = r.read_pointer("s-1")
        assert loaded.session_id == "s-1"
        assert loaded.workflow_id == "wf-1"
        assert loaded.key_artifacts[0].path == "outputs/x.yaml"


def test_write_refuses_overwrite(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        r.write_pointer(_make_pointer(session_id="s-1"))
        with pytest.raises(EngineError, match="append-only"):
            r.write_pointer(_make_pointer(session_id="s-1", summary="other"))


def test_write_refuses_dangling_parent(tmp_path: Path) -> None:
    with (
        RecursiveLoader(tmp_path / "rlm") as r,
        pytest.raises(EngineError, match="does not exist"),
    ):
        r.write_pointer(
            _make_pointer(session_id="s-1", parent_pointer="missing")
        )


def test_load_chain_walks_back(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        r.write_pointer(
            _make_pointer(session_id="root", summary="root", created_at=1.0)
        )
        r.write_pointer(
            _make_pointer(
                session_id="mid",
                parent_pointer="root",
                summary="mid",
                created_at=2.0,
            )
        )
        r.write_pointer(
            _make_pointer(
                session_id="leaf",
                parent_pointer="mid",
                summary="leaf",
                created_at=3.0,
            )
        )
        chain = r.load_chain("leaf")
        assert [p.session_id for p in chain] == ["leaf", "mid", "root"]
        assert r.summaries(chain) == ["leaf", "mid", "root"]


def test_load_chain_respects_max_depth(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        r.write_pointer(_make_pointer(session_id="a", created_at=1.0))
        r.write_pointer(
            _make_pointer(session_id="b", parent_pointer="a", created_at=2.0)
        )
        chain = r.load_chain("b", max_depth=1)
        assert [p.session_id for p in chain] == ["b"]


def test_latest_for_workflow(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        r.write_pointer(
            _make_pointer(session_id="s-1", workflow_id="wf-A", created_at=1.0)
        )
        r.write_pointer(
            _make_pointer(session_id="s-2", workflow_id="wf-A", created_at=5.0)
        )
        r.write_pointer(
            _make_pointer(session_id="s-3", workflow_id="wf-B", created_at=10.0)
        )
        latest_a = r.latest_for_workflow("wf-A")
        assert latest_a is not None
        assert latest_a.session_id == "s-2"

        latest_b = r.latest_for_workflow("wf-B")
        assert latest_b is not None
        assert latest_b.session_id == "s-3"

        latest_c = r.latest_for_workflow("wf-missing")
        assert latest_c is None


def test_list_sessions_ordered_newest_first(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r:
        r.write_pointer(_make_pointer(session_id="s-1", created_at=1.0))
        r.write_pointer(_make_pointer(session_id="s-2", created_at=2.0))
        r.write_pointer(_make_pointer(session_id="s-3", created_at=3.0))
        assert r.list_sessions("wf-1") == ["s-3", "s-2", "s-1"]


def test_read_pointer_missing_raises(tmp_path: Path) -> None:
    with RecursiveLoader(tmp_path / "rlm") as r, pytest.raises(EngineError):
        r.read_pointer("nope")


def test_read_pointer_malformed_yaml_raises(tmp_path: Path) -> None:
    rlm_dir = tmp_path / "rlm"
    with RecursiveLoader(rlm_dir):
        pass
    (rlm_dir / "pointers" / "bad.yaml").write_text("- a list", encoding="utf-8")
    with RecursiveLoader(rlm_dir) as r, pytest.raises(EngineError, match="malformed"):
        r.read_pointer("bad")


def test_read_pointer_schema_violation_raises(tmp_path: Path) -> None:
    rlm_dir = tmp_path / "rlm"
    with RecursiveLoader(rlm_dir):
        pass
    (rlm_dir / "pointers" / "bad.yaml").write_text(
        "session_id: bad\n", encoding="utf-8"
    )
    with RecursiveLoader(rlm_dir) as r, pytest.raises(EngineError, match="schema"):
        r.read_pointer("bad")


def test_chain_dangling_raises(tmp_path: Path) -> None:
    """If a parent file is later deleted, load_chain must surface the issue."""
    rlm_dir = tmp_path / "rlm"
    with RecursiveLoader(rlm_dir) as r:
        r.write_pointer(_make_pointer(session_id="root", created_at=1.0))
        r.write_pointer(
            _make_pointer(
                session_id="child", parent_pointer="root", created_at=2.0
            )
        )
    (rlm_dir / "pointers" / "root.yaml").unlink()
    with RecursiveLoader(rlm_dir) as r, pytest.raises(EngineError):
        r.load_chain("child")
