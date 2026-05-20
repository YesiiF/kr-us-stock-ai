"""Tests for engine.daemon.trigger_watcher."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.daemon.trigger_watcher import (
    Trigger,
    TriggerWatcher,
    parse_trigger,
)


def _write_trigger(project: Path, name: str, body: dict) -> Path:
    triggers = project / ".workflow" / "triggers"
    triggers.mkdir(parents=True, exist_ok=True)
    path = triggers / name
    path.write_text(json.dumps(body), encoding="utf-8")
    return path


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / ".workflow").mkdir()
    return tmp_path


def test_parse_trigger_round_trip(project: Path) -> None:
    p = _write_trigger(
        project,
        "x.json",
        {
            "skill": "kr-data-fetcher",
            "requested_at": 1.0,
            "requested_by": "dashboard",
            "session_id": "sess-1",
            "form_input": {"date": "2026-05-19"},
        },
    )
    t = parse_trigger(p)
    assert t.skill == "kr-data-fetcher"
    assert t.requested_by == "dashboard"
    assert t.session_id == "sess-1"
    assert t.extra["form_input"]["date"] == "2026-05-19"


def test_parse_trigger_rejects_missing_skill(project: Path) -> None:
    p = _write_trigger(project, "x.json", {"requested_by": "dashboard"})
    with pytest.raises(EngineError, match="skill"):
        parse_trigger(p)


def test_parse_trigger_rejects_non_object_root(project: Path) -> None:
    p = project / ".workflow" / "triggers" / "x.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text('"just a string"', encoding="utf-8")
    with pytest.raises(EngineError, match="mapping"):
        parse_trigger(p)


def test_parse_trigger_rejects_invalid_json(project: Path) -> None:
    p = project / ".workflow" / "triggers" / "x.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{ not json", encoding="utf-8")
    with pytest.raises(EngineError, match="not JSON"):
        parse_trigger(p)


def test_parse_trigger_rejects_missing_file(project: Path) -> None:
    with pytest.raises(EngineError, match="vanished"):
        parse_trigger(project / ".workflow" / "triggers" / "nope.json")


def test_scan_once_dispatches_to_spawner(project: Path) -> None:
    _write_trigger(
        project,
        "x.json",
        {"skill": "data-fetch-kr-eod", "requested_by": "dashboard", "session_id": "s1"},
    )
    captured: list[Trigger] = []

    def spawner(trigger: Trigger) -> int:
        captured.append(trigger)
        return 0

    watcher = TriggerWatcher(project, spawner=spawner)
    picked = watcher.scan_once()
    assert len(picked) == 1
    assert captured[0].skill == "data-fetch-kr-eod"
    # File moved to processed/.
    assert (project / ".workflow" / "triggers" / "processed" / "x.json").exists()
    assert not (project / ".workflow" / "triggers" / "x.json").exists()


def test_scan_once_malformed_goes_to_dlq(project: Path) -> None:
    p = project / ".workflow" / "triggers" / "bad.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("{ not json", encoding="utf-8")

    watcher = TriggerWatcher(project, spawner=lambda _t: 0)
    picked = watcher.scan_once()
    assert picked == []
    assert (project / ".workflow" / "triggers" / "dlq" / "bad.json").exists()


def test_scan_once_spawn_failure_goes_to_dlq(project: Path) -> None:
    _write_trigger(
        project,
        "x.json",
        {"skill": "kr-data-fetcher", "requested_by": "dashboard"},
    )

    def failing_spawner(_t: Trigger) -> int:
        raise RuntimeError("boom")

    watcher = TriggerWatcher(project, spawner=failing_spawner)
    picked = watcher.scan_once()
    assert picked == []
    assert (project / ".workflow" / "triggers" / "dlq" / "x.json").exists()


def test_scan_once_ignores_hidden_files(project: Path) -> None:
    _write_trigger(
        project,
        ".hidden.json",
        {"skill": "kr-data-fetcher"},
    )
    watcher = TriggerWatcher(project, spawner=lambda _t: 0)
    picked = watcher.scan_once()
    assert picked == []


def test_scan_once_emits_journal_events(project: Path) -> None:
    _write_trigger(
        project,
        "x.json",
        {"skill": "kr-data-fetcher", "requested_by": "dashboard", "session_id": "s1"},
    )
    watcher = TriggerWatcher(project, spawner=lambda _t: 0)
    watcher.scan_once()
    # Today's journal must contain a "trigger_spawned" event.
    from datetime import UTC, datetime
    today = datetime.now(UTC).date()
    log_path = project / ".workflow" / "journal" / f"{today.isoformat()}.jsonl"
    assert log_path.exists()
    events = [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert any(e["event"] == "trigger_spawned" for e in events)


def test_stop_sets_stopped_flag(project: Path) -> None:
    watcher = TriggerWatcher(project, spawner=lambda _t: 0)
    assert watcher._stopped is False  # noqa: SLF001
    watcher.stop()
    assert watcher._stopped is True  # noqa: SLF001
