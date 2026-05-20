"""Tests for engine.ops._base — MetricsStore, journal reader, YAML."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pytest
import yaml

from engine.ops._base import (
    MetricCategoryError,
    MetricsStore,
    read_journal_events,
    write_yaml,
)

# --------------------------------------------------------------------------
# MetricsStore
# --------------------------------------------------------------------------


def test_metrics_store_upserts_and_reads_metric(tmp_path: Path) -> None:
    with MetricsStore(tmp_path / "m.sqlite") as store:
        store.upsert_metric("cpu_pct", "infra", 41.2, "percent")
        store.upsert_metric("cpu_pct", "infra", 55.0, "percent")  # update
        row = store.get_metric("cpu_pct")
    assert row is not None
    assert row["value"] == 55.0
    assert row["category"] == "infra"


def test_metrics_store_rejects_unknown_category(tmp_path: Path) -> None:
    with (
        MetricsStore(tmp_path / "m.sqlite") as store,
        pytest.raises(MetricCategoryError, match="unknown metric category"),
    ):
        store.upsert_metric("weird", "astrology", 1.0)


def test_metrics_store_get_missing_metric_is_none(tmp_path: Path) -> None:
    with MetricsStore(tmp_path / "m.sqlite") as store:
        assert store.get_metric("absent") is None


def test_metrics_store_all_metrics_ordered(tmp_path: Path) -> None:
    with MetricsStore(tmp_path / "m.sqlite") as store:
        store.upsert_metric("win_rate", "trading", 0.6)
        store.upsert_metric("cpu_pct", "infra", 40.0)
        names = [m["metric"] for m in store.all_metrics()]
    assert names == ["cpu_pct", "win_rate"]  # ordered by (category, metric)


def test_metrics_store_daily_pnl_and_cost(tmp_path: Path) -> None:
    with MetricsStore(tmp_path / "m.sqlite") as store:
        store.upsert_daily_pnl("2026-05-19", 120.0, -30.0)
        store.upsert_daily_cost("2026-05-19", 10.5, 220.3, "under")
        cost = store.get_daily_cost("2026-05-19")
        assert cost is not None
        assert cost["cap_status"] == "under"
        assert store.get_daily_cost("2026-01-01") is None


def test_metrics_store_persists_across_connections(tmp_path: Path) -> None:
    db = tmp_path / "m.sqlite"
    with MetricsStore(db) as store:
        store.upsert_metric("trust_level", "workflow", 3.0)
    with MetricsStore(db) as reopened:
        assert reopened.get_metric("trust_level") is not None


# --------------------------------------------------------------------------
# Journal reader
# --------------------------------------------------------------------------


def test_read_journal_events_missing_dir_is_empty(tmp_path: Path) -> None:
    assert read_journal_events(tmp_path / "nope") == []


def test_read_journal_events_reads_and_filters_by_date(tmp_path: Path) -> None:
    journal = tmp_path / "journal"
    journal.mkdir()
    (journal / "2026-05-18.jsonl").write_text(
        json.dumps({"event": "old"}) + "\n", encoding="utf-8"
    )
    (journal / "2026-05-19.jsonl").write_text(
        json.dumps({"event": "new"}) + "\n\n", encoding="utf-8"  # blank line tolerated
    )
    everything = read_journal_events(journal)
    assert {e["event"] for e in everything} == {"old", "new"}
    recent = read_journal_events(journal, since=date(2026, 5, 19))
    assert {e["event"] for e in recent} == {"new"}


def test_read_journal_events_skips_malformed_lines(tmp_path: Path) -> None:
    journal = tmp_path / "journal"
    journal.mkdir()
    (journal / "2026-05-19.jsonl").write_text(
        json.dumps({"event": "ok"}) + "\n{ broken\n", encoding="utf-8"
    )
    events = read_journal_events(journal)
    assert events == [{"event": "ok"}]


# --------------------------------------------------------------------------
# YAML
# --------------------------------------------------------------------------


def test_write_yaml_roundtrips(tmp_path: Path) -> None:
    path = write_yaml({"b": 2, "a": 1}, tmp_path / "out" / "doc.yaml")
    assert yaml.safe_load(path.read_text(encoding="utf-8")) == {"a": 1, "b": 2}
