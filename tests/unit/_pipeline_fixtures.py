"""Shared fixture builders for the F-5 pipeline / E2E tests.

Underscore-prefixed so pytest does not collect it as a test module.
"""

from __future__ import annotations

from datetime import date

import numpy as np
import pandas as pd

from engine.fetchers.sources import FixtureSource
from engine.pipeline import PipelineConfig

START = date(2025, 6, 1)
END = date(2026, 5, 19)
RUN_DATE = "2026-05-19"


def eod_source() -> FixtureSource:
    """A fixture EOD source: 40 business days for an UP and a DOWN ticker."""
    dates = pd.date_range(end=END, periods=40, freq="B")
    rows: list[dict[str, object]] = []
    for ticker, closes in (
        ("UP", np.linspace(100, 150, 40)),
        ("DOWN", np.linspace(150, 100, 40)),
    ):
        for d, close in zip(dates, closes, strict=True):
            rows.append(
                {
                    "date": d.date().isoformat(),
                    "ticker": ticker,
                    "name": f"{ticker} Corp",
                    "market": "us",
                    "open": float(close),
                    "high": float(close) * 1.015,
                    "low": float(close) * 0.985,
                    "close": float(close),
                    "volume": 1_000_000,
                    "value": float(close) * 1_000_000,
                    "market_cap": None,
                    "shares_outstanding": None,
                    "source_name": "fixture",
                    "fetched_at": "2026-05-20T00:00:00+00:00",
                }
            )
    return FixtureSource("fixture-eod", rows=rows)


def macro_source() -> FixtureSource:
    """A fixture macro source: 250 days of SP500 (rising) + VIXCLS."""
    dates = pd.date_range("2025-01-01", periods=250, freq="B")
    equity = np.linspace(100, 200, 250)
    rows: list[dict[str, object]] = []
    for d, value in zip(dates, equity, strict=True):
        iso = d.date().isoformat()
        rows.append(
            {
                "date": iso, "series_id": "SP500", "source": "fred",
                "indicator_name": "S&P 500", "value": float(value),
                "fetched_at": "2026-05-20T00:00:00+00:00",
            }
        )
        rows.append(
            {
                "date": iso, "series_id": "VIXCLS", "source": "fred",
                "indicator_name": "VIX", "value": 16.0,
                "fetched_at": "2026-05-20T00:00:00+00:00",
            }
        )
    return FixtureSource("fixture-macro", rows=rows)


def pipeline_config(workflow_id: str = "wf-e2e-1") -> PipelineConfig:
    """A standard US paper-run config over the UP/DOWN universe."""
    return PipelineConfig(
        workflow_id=workflow_id,
        market="us",
        universe=("UP", "DOWN"),
        capital=100_000.0,
        run_date=RUN_DATE,
        hitl_request_id="req-1",
        start=START,
        end=END,
        top_n=2,
    )
