"""Tests for engine.pipeline.PaperPipeline."""

from __future__ import annotations

from pathlib import Path

import yaml

from engine.fetchers._base import SourceUnavailableError
from engine.fetchers.sources import FixtureSource
from engine.pipeline import PaperPipeline
from tests.unit._pipeline_fixtures import eod_source, macro_source, pipeline_config


def _approve_hitl(root: Path, request_id: str = "req-1") -> Path:
    hitl = root / "hitl"
    (hitl / "approved").mkdir(parents=True)
    (hitl / "approved" / f"{request_id}.json").write_text("{}", encoding="utf-8")
    return hitl


def _pipeline() -> PaperPipeline:
    return PaperPipeline(eod_source=eod_source(), macro_source=macro_source())


# --------------------------------------------------------------------------
# Full run
# --------------------------------------------------------------------------


def test_pipeline_completes_with_hitl_approval(tmp_path: Path) -> None:
    hitl = _approve_hitl(tmp_path)
    result = _pipeline().run(
        pipeline_config(),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=hitl,
    )
    assert result.completed is True
    assert {s.step for s in result.steps} >= {
        "data-fetch-eod", "macro-fetch", "regime-classifier",
        "thesis-synthesizer", "risk-sizer", "order-router",
        "cost-tracker", "nightly-html-dashboard",
    }
    assert all(s.status == "ok" for s in result.steps)


def test_pipeline_writes_chained_artifacts(tmp_path: Path) -> None:
    hitl = _approve_hitl(tmp_path)
    result = _pipeline().run(
        pipeline_config(),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=hitl,
    )
    for key in ("data-fetch-eod", "regime-classifier", "thesis-synthesizer",
                "risk-sizer", "order-router", "cost-tracker"):
        assert Path(result.artifacts[key]).exists()


def test_pipeline_summary_yaml_written(tmp_path: Path) -> None:
    hitl = _approve_hitl(tmp_path)
    _pipeline().run(
        pipeline_config("wf-sum"),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=hitl,
    )
    summary = tmp_path / "outputs" / "pipeline-wf-sum.yaml"
    assert summary.exists()
    doc = yaml.safe_load(summary.read_text(encoding="utf-8"))
    assert doc["completed"] is True
    assert doc["workflow_id"] == "wf-sum"


# --------------------------------------------------------------------------
# HITL gate
# --------------------------------------------------------------------------


def test_pipeline_halts_at_hitl_pending_without_approval(tmp_path: Path) -> None:
    (tmp_path / "hitl" / "approved").mkdir(parents=True)  # empty — not approved
    result = _pipeline().run(
        pipeline_config(),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=tmp_path / "hitl",
    )
    assert result.completed is False
    assert result.last_status == "hitl_pending"
    # Steps up to risk-sizer still ran.
    assert any(s.step == "risk-sizer" and s.status == "ok" for s in result.steps)


# --------------------------------------------------------------------------
# SOT invariant + failure handling
# --------------------------------------------------------------------------


def test_pipeline_never_writes_state_yaml(tmp_path: Path) -> None:
    hitl = _approve_hitl(tmp_path)
    _pipeline().run(
        pipeline_config(),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=hitl,
    )
    assert list(tmp_path.rglob("state.yaml")) == []


def test_pipeline_records_failure_on_source_outage(tmp_path: Path) -> None:
    hitl = _approve_hitl(tmp_path)
    pipeline = PaperPipeline(
        eod_source=FixtureSource("dead", error=SourceUnavailableError("dead", "outage")),
        macro_source=macro_source(),
    )
    result = pipeline.run(
        pipeline_config(),
        workflow_dir=tmp_path / "wf",
        output_dir=tmp_path / "outputs",
        hitl_dir=hitl,
    )
    assert result.completed is False
    assert result.last_status == "failed"
