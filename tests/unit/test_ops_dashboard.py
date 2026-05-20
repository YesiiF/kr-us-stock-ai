"""Tests for engine.ops.dashboard_html — DashboardHtmlGenerator + sparkline."""

from __future__ import annotations

import json
from pathlib import Path

from engine.ops._base import MetricsStore
from engine.ops.dashboard_html import DashboardData, DashboardHtmlGenerator, sparkline

# --------------------------------------------------------------------------
# sparkline
# --------------------------------------------------------------------------


def test_sparkline_placeholder_for_thin_series() -> None:
    assert "no data" in sparkline([])
    assert "no data" in sparkline([1.0])


def test_sparkline_renders_polyline() -> None:
    svg = sparkline([1.0, 5.0, 3.0, 8.0])
    assert "<polyline" in svg
    assert svg.startswith("<svg")


# --------------------------------------------------------------------------
# generate
# --------------------------------------------------------------------------


def test_generate_renders_full_page_with_data() -> None:
    data = DashboardData(
        date="2026-05-19",
        pnl={"realized": 120.0, "unrealized": -30.0, "total": 90.0},
        pnl_trend=[10.0, 20.0, 15.0, 30.0],
        positions=[{"ticker": "AAPL", "quantity": 10}],
        hitl_timeline=[{"ts": "2026-05-19T10:00", "event": "hitl_approved"}],
        top_cost_tasks=[{"task": "day 2026-05-18", "cost_usd": 12.5}],
        replay_summary={"quarter": "2026-Q2", "all_pass": True},
    )
    html = DashboardHtmlGenerator().generate(data)
    assert html.startswith("<!doctype html>")
    assert "Daily PnL" in html
    assert "AAPL" in html
    assert "hitl_approved" in html
    assert "2026-Q2" in html


def test_generate_handles_empty_data_gracefully() -> None:
    html = DashboardHtmlGenerator().generate(DashboardData(date="2026-05-19"))
    assert html.startswith("<!doctype html>")
    assert "no PnL data" in html
    assert "no HITL events" in html


def test_generate_escapes_untrusted_text() -> None:
    data = DashboardData(
        date="2026-05-19",
        hitl_timeline=[{"ts": "t", "event": "<script>x</script>"}],
    )
    html = DashboardHtmlGenerator().generate(data)
    assert "<script>x</script>" not in html
    assert "&lt;script&gt;" in html


# --------------------------------------------------------------------------
# run
# --------------------------------------------------------------------------


def test_run_writes_html_from_artifacts(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    with MetricsStore(db) as store:
        store.upsert_daily_pnl("2026-05-18", 50.0, 10.0)
        store.upsert_daily_pnl("2026-05-19", 120.0, -30.0)
        store.upsert_daily_cost("2026-05-19", 11.0, 200.0, "under")
    journal = tmp_path / "journal"
    journal.mkdir()
    (journal / "2026-05-19.jsonl").write_text(
        json.dumps({"ts": "2026-05-19T10:00", "event": "hitl_timeout"}) + "\n",
        encoding="utf-8",
    )
    path = DashboardHtmlGenerator().run(
        journal, db, tmp_path / "outputs", date="2026-05-19"
    )
    assert path.name == "dashboard-2026-05-19.html"
    rendered = path.read_text(encoding="utf-8")
    assert "hitl_timeout" in rendered
    assert path.stat().st_size < 5 * 1024 * 1024


def test_run_with_no_artifacts_still_writes_page(tmp_path: Path) -> None:
    path = DashboardHtmlGenerator().run(
        tmp_path / "nojournal", tmp_path / "nodb.sqlite",
        tmp_path / "outputs", date="2026-05-19",
    )
    assert path.exists()
    assert "no PnL data" in path.read_text(encoding="utf-8")
