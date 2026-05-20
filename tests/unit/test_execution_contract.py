"""Integration: F-3 contracts verify real execution artifacts (V0/V1/V2/V5).

Routes a real order and runs a bracket to completion, then proves each
task's filled contract passes the deterministic VerificationRunner.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from engine.contracts import ContractLoader
from engine.dedup_manager import DedupManager
from engine.execution._base import OrderRequest
from engine.execution.adapters import PaperBrokerAdapter
from engine.execution.bracket import BracketSimulator
from engine.execution.order_router import UsOrderRouter
from engine.run_verification import VerificationRunner

_PROJECT_ROOT = Path(__file__).parent.parent.parent
_SCHEMAS = ("order-response.schema.json", "bracket.schema.json")


def _isolated_root(tmp_path: Path) -> Path:
    """Build a workflow root with schemas + a recorded HITL approval."""
    (tmp_path / "contracts").mkdir()
    for name in _SCHEMAS:
        shutil.copy(_PROJECT_ROOT / "contracts" / name, tmp_path / "contracts" / name)
    (tmp_path / "hitl" / "approved").mkdir(parents=True)
    (tmp_path / "hitl" / "approved" / "req-1.json").write_text("{}", encoding="utf-8")
    return tmp_path


def test_order_router_contract_passes(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    with DedupManager(root / "dedup.sqlite") as dedup:
        UsOrderRouter(PaperBrokerAdapter("alpaca"), dedup).route(
            OrderRequest(
                client_order_id="co-1", broker="alpaca", ticker="AAPL",
                side="BUY", quantity=10, limit_price=215.0,
            ),
            workflow_id="wf-1",
            task_id="order-router:co-1",
            hitl_request_id="req-1",
            hitl_dir=root / "hitl",
            kill_switch_state="ARMED",
            output_dir=root / "outputs",
        )
    contract = ContractLoader(_PROJECT_ROOT / "contracts").load("order-router-us")
    result = VerificationRunner(root).run_all(contract, hitl_request_id="req-1")
    assert result.passed, result.failed_layers


def test_bracket_simulator_contract_passes(tmp_path: Path) -> None:
    root = _isolated_root(tmp_path)
    adapter = PaperBrokerAdapter("kis", fill_mode="manual")
    sim = BracketSimulator(adapter)
    sim.start(
        OrderRequest(
            client_order_id="co-main", broker="kis", ticker="005930",
            side="BUY", quantity=10, limit_price=79500.0,
        ),
        tp_price=86000.0,
        sl_price=72000.0,
    )
    adapter.fill(sim.main.broker_order_id)  # type: ignore[union-attr]
    sim.advance()  # -> BRACKETS_PLACED
    adapter.fill(sim.tp.broker_order_id, price=86000.0)  # type: ignore[union-attr]
    sim.advance()  # -> CLOSED
    sim.write_result(root / "outputs")

    contract = ContractLoader(_PROJECT_ROOT / "contracts").load("bracket-simulator-kr")
    result = VerificationRunner(root).run_all(contract, hitl_request_id="req-1")
    assert result.passed, result.failed_layers
