"""Cost tracker (F-4 ops layer).

Aggregates daily LLM, broker, and data-API cost into ``cost-{date}.yaml``
and the ``daily_cost`` table of ``metrics.sqlite``. On a monthly-cap breach
it emits a downgrade signal (the LLM router applies the actual downgrade).

All inputs are USD-denominated: a KRW broker fee must be pre-converted by
the caller (the macro fetcher supplies the USD/KRW rate). Pricing constants
are operator-tunable — the defaults are indicative and must be verified
against official pricing (PRD §13 F1/F2 gap).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from engine.ops._base import MetricsStore, write_yaml


@dataclass(frozen=True)
class PricingConfig:
    """LLM pricing and the monthly spend cap.

    Attributes:
        anthropic_input_per_1k: USD per 1,000 input tokens.
        anthropic_output_per_1k: USD per 1,000 output tokens.
        codex_per_call: USD per Codex call.
        monthly_cap_usd: Monthly spend cap; a breach emits a downgrade signal.
    """

    anthropic_input_per_1k: float = 0.003
    anthropic_output_per_1k: float = 0.015
    codex_per_call: float = 0.02
    monthly_cap_usd: float = 300.0


@dataclass(frozen=True)
class CostInputs:
    """The day's measured cost drivers (all USD)."""

    anthropic_input_tokens: int = 0
    anthropic_output_tokens: int = 0
    codex_calls: int = 0
    local_llm_hours_amortized_usd: float = 0.0
    broker_fees_usd: dict[str, float] = field(default_factory=dict)
    data_subscriptions_usd: dict[str, float] = field(default_factory=dict)


@dataclass
class CostReport:
    """The aggregated cost outcome for one day."""

    date: str
    llm: dict[str, Any]
    broker: dict[str, float]
    data: dict[str, float]
    total_usd: float
    monthly_to_date_usd: float
    cap_status: str
    downgrade_signal: bool

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``cost-{date}.yaml`` document."""
        return {
            "date": self.date,
            "llm": self.llm,
            "broker": self.broker,
            "data": self.data,
            "total_usd": round(self.total_usd, 4),
            "monthly_to_date_usd": round(self.monthly_to_date_usd, 4),
            "cap_status": self.cap_status,
            "downgrade_signal": self.downgrade_signal,
        }


class CostTracker:
    """Aggregates daily cost and gates on the monthly cap."""

    def __init__(self, pricing: PricingConfig | None = None) -> None:
        self.pricing = pricing or PricingConfig()

    def compute(
        self,
        inputs: CostInputs,
        *,
        date: str,
        monthly_to_date_prior: float = 0.0,
    ) -> CostReport:
        """Aggregate ``inputs`` into a :class:`CostReport`.

        Args:
            inputs: The day's cost drivers.
            date: The cost date (``YYYY-MM-DD``).
            monthly_to_date_prior: Month-to-date spend *before* this day.
        """
        anthropic_cost = (
            inputs.anthropic_input_tokens / 1000.0 * self.pricing.anthropic_input_per_1k
            + inputs.anthropic_output_tokens / 1000.0 * self.pricing.anthropic_output_per_1k
        )
        codex_cost = inputs.codex_calls * self.pricing.codex_per_call
        llm_total = anthropic_cost + codex_cost + inputs.local_llm_hours_amortized_usd
        broker_total = sum(inputs.broker_fees_usd.values())
        data_total = sum(inputs.data_subscriptions_usd.values())
        total = llm_total + broker_total + data_total
        monthly = monthly_to_date_prior + total
        breached = monthly > self.pricing.monthly_cap_usd
        return CostReport(
            date=date,
            llm={
                "anthropic_input_tokens": inputs.anthropic_input_tokens,
                "anthropic_output_tokens": inputs.anthropic_output_tokens,
                "anthropic_cost_usd": round(anthropic_cost, 4),
                "codex_calls": inputs.codex_calls,
                "codex_cost_usd": round(codex_cost, 4),
                "local_llm_hours_amortized_usd": inputs.local_llm_hours_amortized_usd,
                "llm_total_usd": round(llm_total, 4),
            },
            broker=dict(inputs.broker_fees_usd),
            data=dict(inputs.data_subscriptions_usd),
            total_usd=total,
            monthly_to_date_usd=monthly,
            cap_status="breach" if breached else "under",
            downgrade_signal=breached,
        )

    def run(
        self,
        inputs: CostInputs,
        output_dir: Path,
        *,
        date: str,
        monthly_to_date_prior: float = 0.0,
        metrics_db: Path | None = None,
        journal: Any | None = None,
    ) -> Path:
        """Compute, write ``cost-{date}.yaml``, and update ``metrics.sqlite``.

        On a cap breach a ``cost_cap_breach`` journal event is appended.

        Returns:
            The path of the written cost YAML.
        """
        report = self.compute(
            inputs, date=date, monthly_to_date_prior=monthly_to_date_prior
        )
        path = write_yaml(report.to_document(), output_dir / f"cost-{date}.yaml")
        if metrics_db is not None:
            with MetricsStore(metrics_db) as store:
                store.upsert_daily_cost(
                    date, report.total_usd, report.monthly_to_date_usd, report.cap_status
                )
        if report.downgrade_signal and journal is not None:
            journal.append(
                {
                    "event": "cost_cap_breach",
                    "date": date,
                    "monthly_to_date_usd": round(report.monthly_to_date_usd, 2),
                    "cap_usd": self.pricing.monthly_cap_usd,
                }
            )
        return path
