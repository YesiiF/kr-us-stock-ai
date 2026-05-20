"""End-to-end paper-trading pipeline (F-5).

``PaperPipeline`` chains the runtime layer — F-1 fetchers, F-2 analysis,
F-3 execution, F-4 ops — into a single deterministic daily run. It is the
Python realization of "the workflow actually runs": given fixture/live data
sources and a paper broker, it produces the full artifact chain
(EOD/macro Parquet -> regime/thesis/orders YAML -> order-response JSON ->
cost YAML + metrics + dashboard HTML).

Safety invariants are preserved end to end:

* The pipeline never writes ``state.yaml`` — that is the orchestrator's
  job (single-writer SOT). It only produces task artifacts.
* Order routing stops at ``hitl_pending`` unless a HITL approval has been
  recorded; placing orders is a HITL absolute and is never auto-approved.
* All work runs in paper mode through injected adapters; no key or network
  call is required when fixture sources are supplied.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

from engine._errors import EngineError
from engine.analysis.regime import RegimeClassifier, RegimeConfig
from engine.analysis.sizing import RiskSizer
from engine.analysis.thesis import ThesisSynthesizer
from engine.dedup_manager import DedupManager
from engine.execution._base import BrokerAdapter
from engine.execution.adapters import PaperBrokerAdapter
from engine.execution.order_router import OrderRouter
from engine.fetchers._base import DataSource, EodRequest, MacroRequest
from engine.fetchers.eod import EodFetcher
from engine.fetchers.macro import MacroFetcher
from engine.journal import Journal
from engine.ops.cost_tracker import CostInputs, CostTracker, PricingConfig
from engine.ops.dashboard_html import DashboardHtmlGenerator
from engine.ops.metric_updater import MetricUpdater

# --------------------------------------------------------------------------
# Config + result types
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class PipelineConfig:
    """Inputs for one daily paper-pipeline run."""

    workflow_id: str
    market: str
    universe: tuple[str, ...]
    capital: float
    run_date: str
    hitl_request_id: str
    start: date
    end: date
    top_n: int = 5


@dataclass
class StepRecord:
    """The outcome of one pipeline step."""

    step: str
    status: str  # ok | hitl_pending | failed | skipped
    artifact: str | None = None
    note: str = ""

    def to_document(self) -> dict[str, Any]:
        """Render the step as a summary entry."""
        return {
            "step": self.step,
            "status": self.status,
            "artifact": self.artifact,
            "note": self.note,
        }


@dataclass
class PipelineResult:
    """The aggregate outcome of a pipeline run."""

    workflow_id: str
    steps: list[StepRecord] = field(default_factory=list)
    artifacts: dict[str, str] = field(default_factory=dict)
    completed: bool = False

    @property
    def last_status(self) -> str:
        """Status of the final recorded step (``"none"`` if no steps ran)."""
        return self.steps[-1].status if self.steps else "none"

    def to_document(self) -> dict[str, Any]:
        """Render the spec ``pipeline-{workflow_id}.yaml`` document."""
        return {
            "workflow_id": self.workflow_id,
            "completed": self.completed,
            "step_count": len(self.steps),
            "steps": [s.to_document() for s in self.steps],
            "artifacts": dict(self.artifacts),
        }


# --------------------------------------------------------------------------
# Pipeline
# --------------------------------------------------------------------------


class PipelineHalt(Exception):
    """Internal control-flow signal to stop the pipeline early."""

    def __init__(self, record: StepRecord) -> None:
        super().__init__(record.note)
        self.record = record


class PaperPipeline:
    """Runs the F-1..F-4 runtime layer as one deterministic paper run.

    Args:
        eod_source: Source for the EOD fetcher (a fixture source offline).
        macro_source: Source for the macro fetcher.
        broker_adapter: Broker adapter for order routing (paper by default).
        regime_config: Optional regime market/series configuration.
        pricing: Optional cost-tracker pricing configuration.
    """

    def __init__(
        self,
        *,
        eod_source: DataSource,
        macro_source: DataSource,
        broker_adapter: BrokerAdapter | None = None,
        regime_config: RegimeConfig | None = None,
        pricing: PricingConfig | None = None,
    ) -> None:
        self.eod_source = eod_source
        self.macro_source = macro_source
        self.broker_adapter = broker_adapter or PaperBrokerAdapter("paper")
        self.regime_config = regime_config
        self.pricing = pricing or PricingConfig()

    def run(
        self,
        config: PipelineConfig,
        *,
        workflow_dir: Path,
        output_dir: Path,
        hitl_dir: Path,
        kill_switch_state: str = "ARMED",
    ) -> PipelineResult:
        """Execute Phases 1-4 in order and return the aggregate result.

        The run stops at the first failed or HITL-pending step; ``completed``
        is ``True`` only when every step succeeded. A ``pipeline-{id}.yaml``
        summary is always written.
        """
        result = PipelineResult(workflow_id=config.workflow_id)
        journal = Journal(workflow_dir / "journal")
        metrics_db = workflow_dir / "metrics.sqlite"
        try:
            eod_path = self._step_eod(config, output_dir, result)
            macro_path = self._step_macro(config, output_dir, result)
            regime_path = self._step_regime(macro_path, output_dir, result)
            regime_tag = self._regime_tag(regime_path, config.market)
            thesis_path = self._step_thesis(config, eod_path, regime_tag, output_dir, result)
            orders_path = self._step_risk(config, thesis_path, output_dir, result)
            self._step_route(
                config, orders_path, output_dir, workflow_dir, hitl_dir,
                kill_switch_state, journal, result,
            )
            self._step_cost(config, output_dir, metrics_db, journal, result)
            self._step_metrics(config, metrics_db, result)
            self._step_dashboard(config, workflow_dir, metrics_db, output_dir, result)
            result.completed = True
        except PipelineHalt as halt:
            result.steps.append(halt.record)
        except EngineError as e:
            # A runtime-layer failure halts the pipeline; the partial
            # artifact chain and the failure are still recorded.
            result.steps.append(
                StepRecord("pipeline", "failed", note=f"{type(e).__name__}: {e}")
            )
        self._write_summary(config, output_dir, result)
        return result

    # ----------------------------------------------------------- steps

    def _step_eod(
        self, config: PipelineConfig, output_dir: Path, result: PipelineResult
    ) -> Path:
        run_result = EodFetcher(config.market, [self.eod_source]).run(
            EodRequest(markets=(config.market,), start=config.start, end=config.end),
            output_dir,
        )
        self._ok(result, "data-fetch-eod", run_result.parquet_path)
        return run_result.parquet_path

    def _step_macro(
        self, config: PipelineConfig, output_dir: Path, result: PipelineResult
    ) -> Path:
        run_result = MacroFetcher([self.macro_source]).run(
            MacroRequest(series=(), start=config.start, end=config.end), output_dir
        )
        self._ok(result, "macro-fetch", run_result.parquet_path)
        return run_result.parquet_path

    def _step_regime(
        self, macro_path: Path, output_dir: Path, result: PipelineResult
    ) -> Path:
        path = RegimeClassifier(self.regime_config).run(macro_path, output_dir)
        self._ok(result, "regime-classifier", path)
        return path

    def _step_thesis(
        self,
        config: PipelineConfig,
        eod_path: Path,
        regime_tag: str,
        output_dir: Path,
        result: PipelineResult,
    ) -> Path:
        path = ThesisSynthesizer().run(
            eod_path,
            output_dir,
            market=config.market,
            universe=config.universe,
            regime=regime_tag,
            top_n=config.top_n,
        )
        self._ok(result, "thesis-synthesizer", path)
        return path

    def _step_risk(
        self,
        config: PipelineConfig,
        thesis_path: Path,
        output_dir: Path,
        result: PipelineResult,
    ) -> Path:
        path = RiskSizer().run(thesis_path, output_dir, capital=config.capital)
        self._ok(result, "risk-sizer", path)
        return path

    def _step_route(
        self,
        config: PipelineConfig,
        orders_path: Path,
        output_dir: Path,
        workflow_dir: Path,
        hitl_dir: Path,
        kill_switch_state: str,
        journal: Journal,
        result: PipelineResult,
    ) -> None:
        from engine.execution._base import HitlNotApprovedError, PreflightError

        with DedupManager(workflow_dir / "dedup.sqlite") as dedup:
            router = OrderRouter(
                self.broker_adapter, dedup, market=config.market, journal=journal
            )
            try:
                outcomes = router.run(
                    orders_path,
                    output_dir,
                    workflow_id=config.workflow_id,
                    hitl_request_id=config.hitl_request_id,
                    hitl_dir=hitl_dir,
                    kill_switch_state=kill_switch_state,
                )
            except HitlNotApprovedError as e:
                raise PipelineHalt(
                    StepRecord("order-router", "hitl_pending", note=str(e))
                ) from e
            except PreflightError as e:
                raise PipelineHalt(
                    StepRecord("order-router", "failed", note=str(e))
                ) from e
        note = f"{len(outcomes)} order(s) routed"
        last = outcomes[-1].response_path if outcomes else None
        result.steps.append(
            StepRecord("order-router", "ok", str(last) if last else None, note)
        )
        if last is not None:
            result.artifacts["order-router"] = str(last)

    def _step_cost(
        self,
        config: PipelineConfig,
        output_dir: Path,
        metrics_db: Path,
        journal: Journal,
        result: PipelineResult,
    ) -> None:
        path = CostTracker(self.pricing).run(
            CostInputs(),
            output_dir,
            date=config.run_date,
            metrics_db=metrics_db,
            journal=journal,
        )
        self._ok(result, "cost-tracker", path)

    def _step_metrics(
        self, config: PipelineConfig, metrics_db: Path, result: PipelineResult
    ) -> None:
        MetricUpdater(metrics_db).update_daily_pnl(config.run_date, 0.0, 0.0)
        result.steps.append(
            StepRecord("metric-update-realtime", "ok", str(metrics_db), "daily_pnl set")
        )

    def _step_dashboard(
        self,
        config: PipelineConfig,
        workflow_dir: Path,
        metrics_db: Path,
        output_dir: Path,
        result: PipelineResult,
    ) -> None:
        path = DashboardHtmlGenerator().run(
            workflow_dir / "journal", metrics_db, output_dir, date=config.run_date
        )
        self._ok(result, "nightly-html-dashboard", path)

    # ----------------------------------------------------------- helpers

    @staticmethod
    def _ok(result: PipelineResult, step: str, artifact: Path) -> None:
        """Record a successful step."""
        result.steps.append(StepRecord(step, "ok", str(artifact)))
        result.artifacts[step] = str(artifact)

    @staticmethod
    def _regime_tag(regime_path: Path, market: str) -> str:
        """Read the market's regime tag from a regime artifact."""
        doc = yaml.safe_load(regime_path.read_text(encoding="utf-8"))
        tag = doc.get(f"{market}_regime")
        return str(tag) if tag else "range"

    @staticmethod
    def _write_summary(
        config: PipelineConfig, output_dir: Path, result: PipelineResult
    ) -> None:
        """Write the ``pipeline-{workflow_id}.yaml`` run summary."""
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / f"pipeline-{config.workflow_id}.yaml"
        path.write_text(
            yaml.safe_dump(result.to_document(), sort_keys=True, allow_unicode=True),
            encoding="utf-8",
        )
        result.artifacts["pipeline-summary"] = str(path)
