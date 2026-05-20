"""Tests for engine.execution.order_router — OrderRouter safety sequence."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from engine._errors import InFlightUnknownError
from engine.dedup_manager import DedupManager
from engine.execution._base import (
    CircuitOpenError,
    HitlNotApprovedError,
    KillSwitchEngagedError,
    OrderRequest,
    OrderStatus,
)
from engine.execution.adapters import PaperBrokerAdapter
from engine.execution.order_router import KrOrderRouter, UsOrderRouter
from engine.journal import Journal


def _approved_hitl(tmp_path: Path, request_id: str = "req-1") -> Path:
    hitl = tmp_path / "hitl"
    (hitl / "approved").mkdir(parents=True)
    (hitl / "approved" / f"{request_id}.json").write_text("{}", encoding="utf-8")
    return hitl


def _req(**overrides: Any) -> OrderRequest:
    base: dict[str, Any] = {
        "client_order_id": "co-1",
        "broker": "paper",
        "ticker": "AAPL",
        "side": "BUY",
        "quantity": 10,
        "limit_price": 100.0,
    }
    base.update(overrides)
    return OrderRequest(**base)


class _Circuit:
    def __init__(self, allow: bool) -> None:
        self._allow = allow

    def should_allow_call(self) -> bool:
        return self._allow


# --------------------------------------------------------------------------
# route() — happy path
# --------------------------------------------------------------------------


def test_route_places_order_and_writes_response(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(PaperBrokerAdapter("paper"), dedup)
        outcome = router.route(
            _req(),
            workflow_id="wf-1",
            task_id="order-router:co-1",
            hitl_request_id="req-1",
            hitl_dir=hitl,
            kill_switch_state="ARMED",
            output_dir=tmp_path / "outputs",
        )
    assert outcome.response.status is OrderStatus.FILLED
    assert outcome.from_cache is False
    assert outcome.response_path.name == "us-order-response-co-1.json"
    doc = json.loads(outcome.response_path.read_text(encoding="utf-8"))
    assert doc["status"] == "FILLED"


# --------------------------------------------------------------------------
# route() — pre-flight gates
# --------------------------------------------------------------------------


def test_route_blocked_by_disarmed_kill_switch(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(PaperBrokerAdapter("paper"), dedup)
        with pytest.raises(KillSwitchEngagedError):
            router.route(
                _req(), workflow_id="wf", task_id="t", hitl_request_id="req-1",
                hitl_dir=hitl, kill_switch_state="TRIGGERED", output_dir=tmp_path,
            )


def test_route_blocked_by_open_circuit(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(
            PaperBrokerAdapter("paper"), dedup, circuit=_Circuit(allow=False)
        )
        with pytest.raises(CircuitOpenError):
            router.route(
                _req(), workflow_id="wf", task_id="t", hitl_request_id="req-1",
                hitl_dir=hitl, kill_switch_state="ARMED", output_dir=tmp_path,
            )


def test_route_blocked_without_hitl_approval(tmp_path: Path) -> None:
    (tmp_path / "hitl" / "approved").mkdir(parents=True)  # empty — no approval
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(PaperBrokerAdapter("paper"), dedup)
        with pytest.raises(HitlNotApprovedError):
            router.route(
                _req(), workflow_id="wf", task_id="t", hitl_request_id="req-1",
                hitl_dir=tmp_path / "hitl", kill_switch_state="ARMED",
                output_dir=tmp_path,
            )


# --------------------------------------------------------------------------
# route() — dedup idempotency
# --------------------------------------------------------------------------


def test_route_returns_cached_response_on_replay(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(PaperBrokerAdapter("paper"), dedup)
        kwargs: dict[str, Any] = {
            "workflow_id": "wf", "task_id": "t1", "hitl_request_id": "req-1",
            "hitl_dir": hitl, "kill_switch_state": "ARMED", "output_dir": tmp_path,
        }
        first = router.route(_req(), **kwargs)
        second = router.route(_req(), **kwargs)
    assert first.from_cache is False
    assert second.from_cache is True
    assert second.response.status is OrderStatus.FILLED


def test_route_propagates_inflight_unknown_without_retry(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        # An unanswered dedup row (process died after recording, before response).
        dedup.check_and_record(
            broker="paper", workflow_id="wf", task_id="t1", attempt=1
        )
        router = UsOrderRouter(PaperBrokerAdapter("paper"), dedup)
        with pytest.raises(InFlightUnknownError):
            router.route(
                _req(), workflow_id="wf", task_id="t1", hitl_request_id="req-1",
                hitl_dir=hitl, kill_switch_state="ARMED", output_dir=tmp_path,
            )


# --------------------------------------------------------------------------
# run() — batch routing
# --------------------------------------------------------------------------


def test_run_routes_every_order_in_file(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    orders_doc = {
        "market": "kr",
        "date": "2026-05-19",
        "orders": [
            {"ticker": "005930", "side": "BUY", "quantity": 10, "limit_price": 79500},
            {"ticker": "000660", "side": "BUY", "quantity": 4, "limit_price": 200000},
        ],
    }
    orders_path = tmp_path / "orders-kr-2026-05-19.yaml"
    orders_path.write_text(yaml.safe_dump(orders_doc), encoding="utf-8")
    journal = Journal(tmp_path / "journal")
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = KrOrderRouter(PaperBrokerAdapter("kis"), dedup, journal=journal)
        outcomes = router.run(
            orders_path, tmp_path / "outputs",
            workflow_id="wf-1", hitl_request_id="req-1", hitl_dir=hitl,
            kill_switch_state="ARMED",
        )
    assert len(outcomes) == 2
    assert {o.response.ticker for o in outcomes} == {"005930", "000660"}
    assert all(o.response.status is OrderStatus.FILLED for o in outcomes)
    # Journal recorded an order_placed event per order.
    from datetime import UTC, datetime

    events = journal.read_day(datetime.now(UTC).date())
    assert sum(e["event"] == "order_placed" for e in events) == 2


def test_run_distinct_orders_do_not_collide_on_dedup(tmp_path: Path) -> None:
    hitl = _approved_hitl(tmp_path)
    orders_doc = {
        "orders": [
            {"ticker": "AAA", "side": "BUY", "quantity": 1, "limit_price": 10},
            {"ticker": "BBB", "side": "BUY", "quantity": 1, "limit_price": 20},
        ]
    }
    orders_path = tmp_path / "orders.yaml"
    orders_path.write_text(yaml.safe_dump(orders_doc), encoding="utf-8")
    with DedupManager(tmp_path / "dedup.sqlite") as dedup:
        router = UsOrderRouter(PaperBrokerAdapter("alpaca"), dedup)
        outcomes = router.run(
            orders_path, tmp_path / "outputs",
            workflow_id="wf", hitl_request_id="req-1", hitl_dir=hitl,
            kill_switch_state="ARMED",
        )
    # Both orders were placed fresh — no false dedup cache hit.
    assert all(o.from_cache is False for o in outcomes)
    assert outcomes[0].dedup_key != outcomes[1].dedup_key
