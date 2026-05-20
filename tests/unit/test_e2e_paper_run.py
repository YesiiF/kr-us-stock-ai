"""F-5 end-to-end paper run.

Runs the whole F-1..F-4 runtime layer through ``PaperPipeline`` on fixture
data, then verifies *every* produced artifact against its task contract
with the deterministic VerificationRunner. This is the capstone proof that
the runtime layer composes into a working paper run.
"""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest

from engine.contracts import ContractLoader
from engine.pipeline import PaperPipeline
from engine.run_verification import VerificationRunner
from tests.unit._pipeline_fixtures import eod_source, macro_source, pipeline_config

_PROJECT_ROOT = Path(__file__).parent.parent.parent

#: Each pipeline-produced task mapped to its contract.
_CONTRACTS = (
    "data-fetch-us-eod",
    "macro-fetch",
    "regime-classifier",
    "thesis-synthesizer",
    "risk-sizer",
    "order-router-us",
    "cost-tracker",
)


def _isolated_root(tmp_path: Path) -> Path:
    """A workflow root carrying every contract schema + a HITL approval."""
    (tmp_path / "contracts").mkdir()
    for schema in (_PROJECT_ROOT / "contracts").glob("*.schema.json"):
        shutil.copy(schema, tmp_path / "contracts" / schema.name)
    (tmp_path / "hitl" / "approved").mkdir(parents=True)
    (tmp_path / "hitl" / "approved" / "req-1.json").write_text("{}", encoding="utf-8")
    return tmp_path


@pytest.mark.integration
def test_e2e_paper_run_produces_contract_valid_artifacts(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)

    # --- run the full runtime layer end to end -----------------------------
    pipeline = PaperPipeline(eod_source=eod_source(), macro_source=macro_source())
    result = pipeline.run(
        pipeline_config("wf-e2e"),
        workflow_dir=root / "wf",
        output_dir=root / "outputs",
        hitl_dir=root / "hitl",
        kill_switch_state="ARMED",
    )
    assert result.completed is True, [s.to_document() for s in result.steps]

    # --- every produced artifact passes its contract -----------------------
    loader = ContractLoader(_PROJECT_ROOT / "contracts")
    runner = VerificationRunner(root)
    for task_id in _CONTRACTS:
        verdict = runner.run_all(loader.load(task_id), hitl_request_id="req-1")
        assert verdict.passed, f"{task_id} failed layers: {verdict.failed_layers}"


@pytest.mark.integration
def test_e2e_paper_run_is_deterministic(tmp_path: Path) -> None:
    """Two runs over identical fixtures produce identical thesis output."""
    out_a = tmp_path / "a"
    out_b = tmp_path / "b"
    for out in (out_a, out_b):
        (out / "hitl" / "approved").mkdir(parents=True)
        (out / "hitl" / "approved" / "req-1.json").write_text("{}", encoding="utf-8")
        PaperPipeline(eod_source=eod_source(), macro_source=macro_source()).run(
            pipeline_config("wf-det"),
            workflow_dir=out / "wf",
            output_dir=out / "outputs",
            hitl_dir=out / "hitl",
        )
    thesis_a = (out_a / "outputs" / "thesis-us-2026-05-19.yaml").read_text()
    thesis_b = (out_b / "outputs" / "thesis-us-2026-05-19.yaml").read_text()
    assert thesis_a == thesis_b
