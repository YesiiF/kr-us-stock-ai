"""Tests for engine.fetchers._base — limiter, validators, orchestration."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

from engine._errors import EngineError
from engine.fetchers._base import (
    AllSourcesFailedError,
    EodRequest,
    Fetcher,
    MacroRequest,
    RateLimiter,
    SchemaValidationError,
    SeriesSpec,
    SourceUnavailableError,
    validate_eod_rows,
    validate_fundamentals_rows,
    validate_macro_rows,
)
from engine.fetchers.sources import FixtureSource

# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------


def _eod_row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "date": "2026-05-19",
        "ticker": "005930",
        "name": "Samsung",
        "market": "kospi",
        "open": 71000,
        "high": 72000,
        "low": 70500,
        "close": 71500,
        "volume": 12_000_000,
        "value": 8.58e11,
        "market_cap": 4.26e14,
        "shares_outstanding": 5_969_782_550,
        "source_name": "fixture",
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }
    row.update(overrides)
    return row


def _macro_row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "date": "2026-05-19",
        "series_id": "DGS10",
        "source": "fred",
        "indicator_name": "US 10y",
        "value": 4.5,
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }
    row.update(overrides)
    return row


def _fund_row(**overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "ticker": "AAPL",
        "fiscal_period": "2025-09-28",
        "filing_type": "10-K",
        "source": "sec-edgar",
        "filing_id": "0000320193-25-000123",
        "metric": "us-gaap:Revenues",
        "value": 391_035_000_000,
        "unit": "USD",
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }
    row.update(overrides)
    return row


_EOD_REQUEST = EodRequest(markets=("kospi",), start=date(2026, 5, 19), end=date(2026, 5, 19))


# --------------------------------------------------------------------------
# RateLimiter
# --------------------------------------------------------------------------


def test_rate_limiter_rejects_bad_args() -> None:
    with pytest.raises(ValueError, match="max_calls"):
        RateLimiter(0, 1.0)
    with pytest.raises(ValueError, match="period_seconds"):
        RateLimiter(1, 0.0)


def test_rate_limiter_allows_calls_under_budget() -> None:
    slept: list[float] = []
    rl = RateLimiter(3, 10.0, clock=lambda: 0.0, sleep=slept.append)
    for _ in range(3):
        assert rl.acquire() == 0.0
    assert slept == []


def test_rate_limiter_sleeps_when_budget_exceeded() -> None:
    clock = [0.0]
    slept: list[float] = []

    def fake_sleep(seconds: float) -> None:
        slept.append(seconds)
        clock[0] += seconds

    rl = RateLimiter(2, 10.0, clock=lambda: clock[0], sleep=fake_sleep)
    rl.acquire()
    rl.acquire()
    waited = rl.acquire()
    assert waited == pytest.approx(10.0)
    assert slept == [pytest.approx(10.0)]


def test_rate_limiter_evicts_aged_timestamps() -> None:
    clock = [0.0]
    rl = RateLimiter(1, 5.0, clock=lambda: clock[0], sleep=lambda _s: None)
    rl.acquire()
    clock[0] = 6.0  # first call has aged out of the 5s window
    assert rl.acquire() == 0.0


# --------------------------------------------------------------------------
# EOD validator
# --------------------------------------------------------------------------


def test_validate_eod_accepts_clean_rows() -> None:
    validate_eod_rows([_eod_row()])


def test_validate_eod_rejects_empty() -> None:
    with pytest.raises(SchemaValidationError, match="empty"):
        validate_eod_rows([])


def test_validate_eod_rejects_missing_field() -> None:
    row = _eod_row()
    del row["close"]
    with pytest.raises(SchemaValidationError, match="missing fields"):
        validate_eod_rows([row])


def test_validate_eod_rejects_future_date() -> None:
    with pytest.raises(SchemaValidationError, match="future-dated"):
        validate_eod_rows([_eod_row(date="2099-01-01")], today=date(2026, 5, 20))


def test_validate_eod_rejects_unparseable_date() -> None:
    with pytest.raises(SchemaValidationError, match="unparseable date"):
        validate_eod_rows([_eod_row(date="not-a-date")])


def test_validate_eod_rejects_negative_price() -> None:
    with pytest.raises(SchemaValidationError, match="negative close"):
        validate_eod_rows([_eod_row(close=-1.0)])


def test_validate_eod_rejects_high_below_low() -> None:
    with pytest.raises(SchemaValidationError, match="high .* < low"):
        validate_eod_rows([_eod_row(high=100, low=200)])


def test_validate_eod_rejects_negative_volume() -> None:
    with pytest.raises(SchemaValidationError, match="negative volume"):
        validate_eod_rows([_eod_row(volume=-5)])


def test_validate_eod_rejects_empty_ticker() -> None:
    with pytest.raises(SchemaValidationError, match="empty ticker"):
        validate_eod_rows([_eod_row(ticker="  ")])


def test_validate_eod_allows_none_prices() -> None:
    validate_eod_rows([_eod_row(market_cap=None, shares_outstanding=None, value=None)])


def test_validate_eod_accepts_date_and_datetime_objects() -> None:
    from datetime import datetime

    validate_eod_rows([_eod_row(date=date(2026, 5, 19))])
    validate_eod_rows([_eod_row(date=datetime(2026, 5, 19, 9, 0))])


# --------------------------------------------------------------------------
# Macro + fundamentals validators
# --------------------------------------------------------------------------


def test_validate_macro_accepts_clean_rows_and_none_value() -> None:
    validate_macro_rows([_macro_row(), _macro_row(value=None)])


def test_validate_macro_rejects_empty() -> None:
    with pytest.raises(SchemaValidationError, match="empty"):
        validate_macro_rows([])


def test_validate_macro_rejects_non_numeric_value() -> None:
    with pytest.raises(SchemaValidationError, match="non-numeric"):
        validate_macro_rows([_macro_row(value="high")])


def test_validate_macro_rejects_missing_and_future() -> None:
    with pytest.raises(SchemaValidationError, match="missing fields"):
        validate_macro_rows([{"date": "2026-05-19"}])
    with pytest.raises(SchemaValidationError, match="future-dated"):
        validate_macro_rows([_macro_row(date="2099-01-01")], today=date(2026, 5, 20))


def test_validate_macro_rejects_empty_series_id() -> None:
    with pytest.raises(SchemaValidationError, match="empty series_id"):
        validate_macro_rows([_macro_row(series_id="")])


def test_validate_fundamentals_accepts_clean_rows() -> None:
    validate_fundamentals_rows([_fund_row()])


def test_validate_fundamentals_rejects_future_fiscal_period() -> None:
    with pytest.raises(SchemaValidationError, match="future-dated fiscal_period"):
        validate_fundamentals_rows(
            [_fund_row(fiscal_period="2099-12-31")], today=date(2026, 5, 20)
        )


def test_validate_fundamentals_rejects_unparseable_period_and_empty() -> None:
    with pytest.raises(SchemaValidationError, match="unparseable fiscal_period"):
        validate_fundamentals_rows([_fund_row(fiscal_period="xx")])
    with pytest.raises(SchemaValidationError, match="empty"):
        validate_fundamentals_rows([])


def test_validate_fundamentals_rejects_non_numeric_and_missing() -> None:
    with pytest.raises(SchemaValidationError, match="non-numeric"):
        validate_fundamentals_rows([_fund_row(value="lots")])
    with pytest.raises(SchemaValidationError, match="missing fields"):
        validate_fundamentals_rows([{"ticker": "AAPL"}])


# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


def test_errors_are_engine_errors() -> None:
    assert issubclass(SourceUnavailableError, EngineError)
    assert issubclass(AllSourcesFailedError, EngineError)


def test_source_unavailable_carries_name() -> None:
    err = SourceUnavailableError("fmp", "boom")
    assert err.source_name == "fmp"
    assert err.context["source"] == "fmp"


def test_all_sources_failed_lists_attempts() -> None:
    err = AllSourcesFailedError([("a", "x"), ("b", "y")])
    assert err.attempts == [("a", "x"), ("b", "y")]
    assert "2 source(s) failed" in str(err)


# --------------------------------------------------------------------------
# Fetcher orchestration
# --------------------------------------------------------------------------


def test_fetcher_requires_at_least_one_source() -> None:
    with pytest.raises(ValueError, match="at least one source"):
        Fetcher("x", [], validator=validate_eod_rows)


def test_fetcher_uses_first_healthy_source() -> None:
    primary = FixtureSource("primary", rows=[_eod_row()])
    backup = FixtureSource("backup", rows=[_eod_row(ticker="000660")])
    fetcher = Fetcher("eod", [primary, backup], validator=validate_eod_rows)
    result = fetcher.collect(_EOD_REQUEST)
    assert result.provenance.source_used == "primary"
    assert result.provenance.row_count == 1
    assert result.provenance.sources_tried == ["primary"]


def test_fetcher_fails_over_on_source_unavailable() -> None:
    dead = FixtureSource("dead", error=SourceUnavailableError("dead", "503"))
    live = FixtureSource("live", rows=[_eod_row()])
    fetcher = Fetcher("eod", [dead, live], validator=validate_eod_rows)
    result = fetcher.collect(_EOD_REQUEST)
    assert result.provenance.source_used == "live"
    assert result.provenance.sources_tried == ["dead", "live"]
    assert any("dead" in note for note in result.provenance.failover_notes)


def test_fetcher_fails_over_on_schema_rejection() -> None:
    bad = FixtureSource("bad", rows=[_eod_row(close=-1)])
    good = FixtureSource("good", rows=[_eod_row()])
    fetcher = Fetcher("eod", [bad, good], validator=validate_eod_rows)
    result = fetcher.collect(_EOD_REQUEST)
    assert result.provenance.source_used == "good"
    assert any("schema rejected" in note for note in result.provenance.failover_notes)


def test_fetcher_raises_when_all_sources_fail() -> None:
    d1 = FixtureSource("d1", error=SourceUnavailableError("d1", "down"))
    d2 = FixtureSource("d2", rows=[_eod_row(volume=-1)])
    fetcher = Fetcher("eod", [d1, d2], validator=validate_eod_rows)
    with pytest.raises(AllSourcesFailedError) as exc:
        fetcher.collect(_EOD_REQUEST)
    assert len(exc.value.attempts) == 2


def test_fetcher_provenance_summarizes_request() -> None:
    fetcher = Fetcher(
        "macro",
        [FixtureSource("s", rows=[_macro_row()])],
        validator=validate_macro_rows,
    )
    req = MacroRequest(
        series=(SeriesSpec("FRED", "DGS10", "US 10y"),),
        start=date(2026, 1, 1),
        end=date(2026, 5, 19),
    )
    result = fetcher.collect(req)
    summary = result.provenance.request_summary
    assert summary["type"] == "MacroRequest"
    assert summary["start"] == "2026-01-01"
    assert summary["series"][0]["series_id"] == "DGS10"
