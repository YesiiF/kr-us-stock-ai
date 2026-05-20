"""Tests for engine.ops.cost_tracker + engine.ops.metric_updater."""

from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

import pytest
import yaml

from engine.journal import Journal
from engine.ops._base import MetricCategoryError, MetricsStore
from engine.ops.cost_tracker import CostInputs, CostTracker, PricingConfig
from engine.ops.metric_updater import MetricSnapshot, MetricUpdater, inventory_size

# --------------------------------------------------------------------------
# CostTracker
# --------------------------------------------------------------------------


def test_cost_tracker_aggregates_all_sources() -> None:
    pricing = PricingConfig(
        anthropic_input_per_1k=0.003, anthropic_output_per_1k=0.015,
        codex_per_call=0.02, monthly_cap_usd=300.0,
    )
    inputs = CostInputs(
        anthropic_input_tokens=100_000,  # 0.30
        anthropic_output_tokens=20_000,  # 0.30
        codex_calls=5,                   # 0.10
        local_llm_hours_amortized_usd=2.0,
        broker_fees_usd={"kis": 1.0},
        data_subscriptions_usd={"fmp": 0.73},
    )
    report = CostTracker(pricing).compute(inputs, date="2026-05-19")
    assert report.llm["anthropic_cost_usd"] == pytest.approx(0.60)
    assert report.total_usd == pytest.approx(0.60 + 0.10 + 2.0 + 1.0 + 0.73)
    assert report.cap_status == "under"
    assert report.downgrade_signal is False


def test_cost_tracker_flags_monthly_cap_breach() -> None:
    tracker = CostTracker(PricingConfig(monthly_cap_usd=100.0))
    report = tracker.compute(
        CostInputs(broker_fees_usd={"kis": 10.0}),
        date="2026-05-19",
        monthly_to_date_prior=95.0,
    )
    assert report.cap_status == "breach"
    assert report.downgrade_signal is True


def test_cost_tracker_run_writes_yaml_metrics_and_journal(tmp_path: Path) -> None:
    journal = Journal(tmp_path / "journal")
    tracker = CostTracker(PricingConfig(monthly_cap_usd=50.0))
    path = tracker.run(
        CostInputs(data_subscriptions_usd={"fmp": 60.0}),
        tmp_path / "outputs",
        date="2026-05-19",
        metrics_db=tmp_path / "metrics.sqlite",
        journal=journal,
    )
    assert path.name == "cost-2026-05-19.yaml"
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert doc["cap_status"] == "breach"
    with MetricsStore(tmp_path / "metrics.sqlite") as store:
        assert store.get_daily_cost("2026-05-19") is not None
    events = journal.read_day(datetime.now(UTC).date())
    assert any(e["event"] == "cost_cap_breach" for e in events)


# --------------------------------------------------------------------------
# MetricUpdater
# --------------------------------------------------------------------------


def test_metric_updater_writes_snapshots(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    updater = MetricUpdater(db)
    written = updater.update(
        [
            MetricSnapshot("schema_pass_rate", "workflow", 0.994),
            MetricSnapshot("cpu_pct", "infra", 38.0, "percent"),
        ]
    )
    assert written == 2
    with MetricsStore(db) as store:
        assert store.get_metric("schema_pass_rate")["value"] == 0.994  # type: ignore[index]


def test_metric_updater_rejects_bad_category(tmp_path: Path) -> None:
    updater = MetricUpdater(tmp_path / "metrics.sqlite")
    with pytest.raises(MetricCategoryError):
        updater.update([MetricSnapshot("x", "nonsense", 1.0)])


def test_metric_updater_daily_pnl_mirrors_into_metric(tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    MetricUpdater(db).update_daily_pnl("2026-05-19", 120.0, -30.0)
    with MetricsStore(db) as store:
        assert store.get_metric("daily_pnl")["value"] == 90.0  # type: ignore[index]


def test_metric_inventory_has_36_entries() -> None:
    assert inventory_size() == 36
    assert MetricUpdater.categorize("sharpe_ratio") == "trading"
    assert MetricUpdater.categorize("not_a_metric") is None
