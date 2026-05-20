"""Metric updater (F-4 ops layer).

Refreshes the 36-metric inventory in ``metrics.sqlite``. Metrics span four
categories — LLM, workflow, trading, infra — each with its own freshness
target (trading ≤ 1 min, LLM/cost on completion, infra Prometheus-scraped).

This module is a typed, validated writer: it does not collect metrics
itself, it persists snapshots collected by the orchestrator and probes.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from engine.ops._base import METRIC_CATEGORIES, MetricsStore

#: The 36-metric inventory: metric name -> category. A reference catalogue
#: for dashboards and validation; callers may also write metrics not listed.
REFERENCE_INVENTORY: dict[str, str] = {
    # LLM (9)
    "llm_cost_usd": "llm",
    "llm_latency_ms": "llm",
    "llm_cache_hit_rate": "llm",
    "llm_hallucination_rate": "llm",
    "llm_input_tokens": "llm",
    "llm_output_tokens": "llm",
    "llm_downgrade_count": "llm",
    "llm_calibration_ece": "llm",
    "llm_judge_kappa": "llm",
    # Workflow (8)
    "schema_pass_rate": "workflow",
    "pacs_score": "workflow",
    "hitl_escalation_count": "workflow",
    "trust_level": "workflow",
    "retry_count": "workflow",
    "blocked_task_count": "workflow",
    "workflow_completion_rate": "workflow",
    "replay_pass_rate": "workflow",
    # Trading (10)
    "daily_pnl": "trading",
    "max_drawdown": "trading",
    "open_positions": "trading",
    "broker_error_rate": "trading",
    "kill_switch_count": "trading",
    "slippage_avg": "trading",
    "win_rate": "trading",
    "sharpe_ratio": "trading",
    "paper_backtest_gap": "trading",
    "daily_loss_remaining": "trading",
    # Infra (9)
    "cpu_pct": "infra",
    "memory_pct": "infra",
    "disk_free_gb": "infra",
    "container_memory_mb": "infra",
    "daemon_uptime_s": "infra",
    "journal_size_mb": "infra",
    "dedup_db_size_mb": "infra",
    "prometheus_scrape_lag_s": "infra",
    "circuit_open_count": "infra",
}


@dataclass(frozen=True)
class MetricSnapshot:
    """One metric reading to persist."""

    metric: str
    category: str
    value: float | None
    unit: str = ""


class MetricUpdater:
    """Persists metric snapshots into ``metrics.sqlite``."""

    def __init__(self, metrics_db: Path) -> None:
        self.metrics_db = metrics_db

    def update(self, snapshots: list[MetricSnapshot]) -> int:
        """Upsert a batch of metric snapshots.

        Returns:
            The number of metrics written.

        Raises:
            MetricCategoryError: If any snapshot has an unknown category.
        """
        with MetricsStore(self.metrics_db) as store:
            for snap in snapshots:
                store.upsert_metric(snap.metric, snap.category, snap.value, snap.unit)
        return len(snapshots)

    def update_daily_pnl(self, day: str, realized: float, unrealized: float) -> None:
        """Persist the realized/unrealized PnL for a date.

        Also mirrors realized PnL into the ``daily_pnl`` trading metric so
        the metric inventory and the dashboard PnL tile stay consistent.
        """
        with MetricsStore(self.metrics_db) as store:
            store.upsert_daily_pnl(day, realized, unrealized)
            store.upsert_metric("daily_pnl", "trading", realized + unrealized, "usd")

    @staticmethod
    def categorize(metric: str) -> str | None:
        """Return the inventory category for a metric, or ``None`` if unlisted."""
        return REFERENCE_INVENTORY.get(metric)


def inventory_size() -> int:
    """Return the number of metrics in the reference inventory."""
    return len(REFERENCE_INVENTORY)


def _assert_inventory_valid() -> None:
    """Sanity-check that every reference metric uses a known category."""
    for metric, category in REFERENCE_INVENTORY.items():
        if category not in METRIC_CATEGORIES:  # pragma: no cover - guard
            raise ValueError(f"reference metric {metric!r} has bad category")


_assert_inventory_valid()
