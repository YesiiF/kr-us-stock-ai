"""Tests for engine.daemon.health_monitor."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pytest

from engine.daemon.health_monitor import (
    ComponentStatus,
    HealthMonitor,
)


@pytest.fixture
def project(tmp_path: Path) -> Path:
    (tmp_path / ".workflow").mkdir()
    return tmp_path


def _read_today_events(project: Path) -> list[dict]:
    today = datetime.now(UTC).date()
    path = project / ".workflow" / "journal" / f"{today.isoformat()}.jsonl"
    if not path.exists():
        return []
    return [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def test_all_healthy_returns_green(project: Path) -> None:
    monitor = HealthMonitor(
        project_root=project,
        probes={
            "daemon": lambda: True,
            "telegram_bot": lambda: True,
        },
        restart=lambda _name: True,
    )
    results = monitor.probe_once()
    assert all(r.status is ComponentStatus.GREEN for r in results)
    assert all(not r.restart_attempted for r in results)


def test_failed_probe_triggers_restart(project: Path) -> None:
    restart_log: list[str] = []
    monitor = HealthMonitor(
        project_root=project,
        probes={"telegram_bot": lambda: False},
        restart=lambda name: (restart_log.append(name), True)[1],
    )
    results = monitor.probe_once()
    assert restart_log == ["telegram_bot"]
    assert results[0].status is ComponentStatus.YELLOW
    assert results[0].restart_attempted is True


def test_failed_probe_with_failed_restart_returns_red(project: Path) -> None:
    monitor = HealthMonitor(
        project_root=project,
        probes={"telegram_bot": lambda: False},
        restart=lambda _name: False,
    )
    results = monitor.probe_once()
    assert results[0].status is ComponentStatus.RED


def test_probe_exception_is_treated_as_down(project: Path) -> None:
    def broken() -> bool:
        raise RuntimeError("probe boom")

    monitor = HealthMonitor(
        project_root=project,
        probes={"broken": broken},
        restart=lambda _name: True,
    )
    results = monitor.probe_once()
    assert results[0].status is ComponentStatus.YELLOW
    assert results[0].restart_attempted is True


def test_restart_exception_treated_as_failed(project: Path) -> None:
    def boomer(_name: str) -> bool:
        raise OSError("disk full")

    monitor = HealthMonitor(
        project_root=project,
        probes={"x": lambda: False},
        restart=boomer,
    )
    results = monitor.probe_once()
    assert results[0].status is ComponentStatus.RED


def test_journal_records_health_events(project: Path) -> None:
    monitor = HealthMonitor(
        project_root=project,
        probes={"daemon": lambda: True, "bot": lambda: False},
        restart=lambda _name: True,
    )
    monitor.probe_once()
    events = _read_today_events(project)
    event_names = [e["event"] for e in events]
    assert "component_healthy" in event_names
    assert "component_down" in event_names
    assert "component_restart_attempted" in event_names
    # The bot's restart_attempted event includes recovered=True.
    restart_events = [
        e for e in events if e["event"] == "component_restart_attempted"
    ]
    assert any(e.get("recovered") is True for e in restart_events)


def test_stop_sets_flag(project: Path) -> None:
    monitor = HealthMonitor(
        project_root=project, probes={}, restart=lambda _n: True
    )
    assert monitor._stopped is False  # noqa: SLF001
    monitor.stop()
    assert monitor._stopped is True  # noqa: SLF001
