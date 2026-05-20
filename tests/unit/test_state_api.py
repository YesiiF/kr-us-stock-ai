"""Tests for engine.dashboard.state_api."""

from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

from engine.dashboard.state_api import StateAPI


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / ".workflow").mkdir()
    return tmp_path


def _write_state(project: Path, data: dict) -> None:
    (project / ".workflow" / "state.yaml").write_text(
        yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
    )


def _write_hitl(project: Path, request_id: str, payload: dict, **kwargs) -> Path:
    pending = project / ".workflow" / "hitl" / "pending"
    pending.mkdir(parents=True, exist_ok=True)
    body = {
        "request_id": request_id,
        "created_at": kwargs.get("created_at", datetime.now(UTC).timestamp()),
        "timeout_seconds": kwargs.get("timeout_seconds", 600.0),
        "payload": payload,
    }
    path = pending / f"{request_id}.json"
    path.write_text(json.dumps(body), encoding="utf-8")
    return path


def _write_journal_event(project: Path, event: dict) -> None:
    today = datetime.now(UTC).date()
    j = project / ".workflow" / "journal"
    j.mkdir(parents=True, exist_ok=True)
    f = j / f"{today.isoformat()}.jsonl"
    f.write_text(json.dumps(event) + "\n", encoding="utf-8")


def _create_metrics_db(
    project: Path,
    circuit_rows: list[tuple[str, str, float, str | None]] | None = None,
    call_rows: list[tuple[float, str, int]] | None = None,
    daily_pnl_today: tuple[float, float] | None = None,
) -> None:
    db = project / ".workflow" / "metrics.sqlite"
    conn = sqlite3.connect(str(db))
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS circuit_state (
                broker TEXT PRIMARY KEY,
                state TEXT NOT NULL,
                transitioned_at REAL NOT NULL,
                reason TEXT
            );
            CREATE TABLE IF NOT EXISTS broker_calls (
                ts REAL NOT NULL,
                broker TEXT NOT NULL,
                failed INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS daily_pnl (
                date TEXT PRIMARY KEY,
                realized_pnl REAL,
                unrealized_pnl REAL
            );
            """
        )
        for row in circuit_rows or []:
            conn.execute(
                "INSERT INTO circuit_state VALUES (?, ?, ?, ?)", row
            )
        for row in call_rows or []:
            conn.execute(
                "INSERT INTO broker_calls VALUES (?, ?, ?)", row
            )
        if daily_pnl_today is not None:
            today = datetime.now(UTC).date().isoformat()
            conn.execute(
                "INSERT OR REPLACE INTO daily_pnl VALUES (?, ?, ?)",
                (today, daily_pnl_today[0], daily_pnl_today[1]),
            )
        conn.commit()
    finally:
        conn.close()


def test_workflow_state_missing_returns_defaults(project: Path) -> None:
    api = StateAPI(project)
    s = api.workflow_state()
    assert s.workflow_id is None
    assert s.kill_switch_state == "ARMED"


def test_workflow_state_reads_yaml(project: Path) -> None:
    _write_state(
        project,
        {
            "workflow_id": "wf-1",
            "workflow_kind": "trading_eod",
            "current_phase": "1-research",
            "current_task": "data-fetch-kr-eod",
            "current_state": "RESEARCH",
            "trust_level": "L1",
            "kill_switch_state": "ARMED",
            "last_transition_at": "2026-05-19T15:30:00+00:00",
        },
    )
    api = StateAPI(project)
    s = api.workflow_state()
    assert s.workflow_id == "wf-1"
    assert s.current_phase == "1-research"
    assert s.trust_level == "L1"
    assert s.kill_switch_state == "ARMED"


def test_pending_hitl_cards_empty(project: Path) -> None:
    api = StateAPI(project)
    assert api.pending_hitl_cards() == []


def test_pending_hitl_cards_sorted_by_remaining(project: Path) -> None:
    now = datetime.now(UTC).timestamp()
    _write_hitl(project, "req-fresh", {"order": "A"}, created_at=now, timeout_seconds=600)
    _write_hitl(project, "req-urgent", {"order": "B"}, created_at=now - 590, timeout_seconds=600)
    _write_hitl(project, "req-mid", {"order": "C"}, created_at=now - 300, timeout_seconds=600)
    api = StateAPI(project)
    cards = api.pending_hitl_cards()
    assert [c.request_id for c in cards] == ["req-urgent", "req-mid", "req-fresh"]


def test_pending_hitl_cards_skip_malformed(project: Path) -> None:
    pending = project / ".workflow" / "hitl" / "pending"
    pending.mkdir(parents=True, exist_ok=True)
    (pending / "bad.json").write_text("{ not json", encoding="utf-8")
    api = StateAPI(project)
    assert api.pending_hitl_cards() == []


def test_journal_tail_empty(project: Path) -> None:
    api = StateAPI(project)
    tail = api.journal_tail()
    assert tail.events == []


def test_journal_tail_newest_first(project: Path) -> None:
    today = datetime.now(UTC).date()
    j = project / ".workflow" / "journal"
    j.mkdir(parents=True, exist_ok=True)
    f = j / f"{today.isoformat()}.jsonl"
    lines = [
        json.dumps({"ts": "2026-05-19T09:00Z", "event": "a"}),
        json.dumps({"ts": "2026-05-19T09:05Z", "event": "b"}),
        json.dumps({"ts": "2026-05-19T09:10Z", "event": "c"}),
    ]
    f.write_text("\n".join(lines) + "\n", encoding="utf-8")
    api = StateAPI(project)
    tail = api.journal_tail(limit=10)
    assert [e.event for e in tail.events] == ["c", "b", "a"]


def test_journal_tail_respects_limit(project: Path) -> None:
    today = datetime.now(UTC).date()
    j = project / ".workflow" / "journal"
    j.mkdir(parents=True, exist_ok=True)
    f = j / f"{today.isoformat()}.jsonl"
    f.write_text(
        "\n".join(
            json.dumps({"ts": f"t{i}", "event": f"e{i}"})
            for i in range(50)
        ),
        encoding="utf-8",
    )
    api = StateAPI(project)
    tail = api.journal_tail(limit=10)
    assert len(tail.events) == 10


def test_broker_circuits_no_db_returns_empty(project: Path) -> None:
    api = StateAPI(project)
    assert api.broker_circuits() == []


def test_broker_circuits_returns_known_brokers(project: Path) -> None:
    _create_metrics_db(
        project,
        circuit_rows=[("kis", "OPEN", 0.0, "consecutive_failures")],
        call_rows=[(datetime.now(UTC).timestamp(), "kis", 1)] * 3,
    )
    api = StateAPI(project)
    circuits = {c.broker: c for c in api.broker_circuits()}
    assert circuits["kis"].state == "OPEN"
    assert circuits["kis"].failed_calls_5m == 3
    assert circuits["alpaca"].state == "CLOSED"


def test_pnl_summary_returns_none_without_db(project: Path) -> None:
    api = StateAPI(project)
    assert api.pnl_summary() is None


def test_pnl_summary_reads_daily_pnl(project: Path) -> None:
    _create_metrics_db(project, daily_pnl_today=(0.015, -0.005))
    api = StateAPI(project)
    pnl = api.pnl_summary()
    assert pnl is not None
    assert pnl.realized_pnl == pytest.approx(0.015)
    assert pnl.unrealized_pnl == pytest.approx(-0.005)
    assert pnl.total_pnl == pytest.approx(0.010)
    assert pnl.kill_switch_armed is True


def test_positions_empty_when_no_yaml(project: Path) -> None:
    api = StateAPI(project)
    assert api.positions() == []


def test_positions_reads_latest_yaml(project: Path) -> None:
    out = project / "outputs"
    out.mkdir()
    (out / "positions-2026-05-19.yaml").write_text(
        yaml.safe_dump(
            {
                "positions": [
                    {
                        "ticker": "005930",
                        "market": "KR",
                        "quantity": 10,
                        "avg_cost": 79520,
                        "current_price": 80100,
                        "unrealized_pnl": 5800,
                        "paper": False,
                    },
                ]
            }
        ),
        encoding="utf-8",
    )
    api = StateAPI(project)
    rows = api.positions()
    assert len(rows) == 1
    assert rows[0].ticker == "005930"
    assert rows[0].unrealized_pnl == 5800
    assert rows[0].paper is False


def test_snapshot_composes_everything(project: Path) -> None:
    _write_state(project, {"workflow_id": "wf", "kill_switch_state": "ARMED"})
    _write_hitl(project, "req-1", {"x": 1})
    _write_journal_event(project, {"ts": "t1", "event": "e1"})
    api = StateAPI(project)
    snap = api.snapshot()
    assert snap.state.workflow_id == "wf"
    assert len(snap.pending_hitl) == 1
    assert len(snap.journal_tail.events) == 1


def test_historical_journal_combines_days(project: Path) -> None:
    # Today
    today = datetime.now(UTC).date()
    j = project / ".workflow" / "journal"
    j.mkdir(parents=True, exist_ok=True)
    (j / f"{today.isoformat()}.jsonl").write_text(
        json.dumps({"ts": "today", "event": "today_event"}) + "\n",
        encoding="utf-8",
    )
    api = StateAPI(project)
    events = api.historical_journal(days=2)
    assert any(e.event == "today_event" for e in events)
