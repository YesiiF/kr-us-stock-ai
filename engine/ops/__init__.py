"""F-4 operations layer — cost, metrics, dashboard, replay, DR, promotion.

Post-trade and maintenance tasks: daily cost aggregation, the 36-metric
inventory, the nightly static HTML dashboard, quarterly replay evaluation,
the DR mock drill, and phase-promotion gating. Every module is
deterministic; real execution (backtests, DR stage actions) is supplied by
operator-driven seams. See :mod:`engine.ops._base` for the design.
"""

from __future__ import annotations

from engine.ops._base import (
    METRIC_CATEGORIES,
    MetricCategoryError,
    MetricsStore,
    OpsError,
    read_journal_events,
    write_yaml,
)
from engine.ops.cost_tracker import CostInputs, CostReport, CostTracker, PricingConfig
from engine.ops.dashboard_html import DashboardData, DashboardHtmlGenerator, sparkline
from engine.ops.dr_drill import (
    DR_STAGES,
    DrDrillReport,
    DrMockDrillRunner,
    StageResult,
)
from engine.ops.metric_updater import (
    REFERENCE_INVENTORY,
    MetricSnapshot,
    MetricUpdater,
    inventory_size,
)
from engine.ops.promotion_gate import (
    PromotionGateChecker,
    PromotionInputs,
    PromotionReport,
)
from engine.ops.replay_runner import (
    SCENARIOS,
    ReplayCriteria,
    ReplayRunner,
    ReplaySummary,
    ScenarioResult,
    ScenarioVerdict,
)

__all__ = [
    # base
    "OpsError",
    "MetricCategoryError",
    "MetricsStore",
    "METRIC_CATEGORIES",
    "read_journal_events",
    "write_yaml",
    # cost
    "CostTracker",
    "CostInputs",
    "CostReport",
    "PricingConfig",
    # metrics
    "MetricUpdater",
    "MetricSnapshot",
    "REFERENCE_INVENTORY",
    "inventory_size",
    # dashboard
    "DashboardHtmlGenerator",
    "DashboardData",
    "sparkline",
    # replay
    "ReplayRunner",
    "ReplayCriteria",
    "ReplaySummary",
    "ScenarioResult",
    "ScenarioVerdict",
    "SCENARIOS",
    # dr
    "DrMockDrillRunner",
    "DrDrillReport",
    "StageResult",
    "DR_STAGES",
    # promotion
    "PromotionGateChecker",
    "PromotionInputs",
    "PromotionReport",
]
