"""Tests for engine.fetchers.fundamentals — SEC parser + FundamentalsFetcher."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from engine.fetchers._base import AllSourcesFailedError, FundamentalsRequest, RawBlob
from engine.fetchers.fundamentals import (
    FundamentalsFetcher,
    KrFundamentalsFetcher,
    UsFundamentalsFetcher,
    normalize_fundamentals_rows,
    sec_companyfacts_parse,
)
from engine.fetchers.sources import FixtureSource, HttpResponse, SourceUnavailableError
from engine.fetchers.writers import FundamentalsStore

_REQ = FundamentalsRequest(
    tickers=("AAPL",),
    filing_types=("10-K",),
    start=date(2024, 1, 1),
    end=date(2026, 5, 19),
)


def _fund_row(filing_id: str, metric: str, **overrides: Any) -> dict[str, Any]:
    row: dict[str, Any] = {
        "ticker": "AAPL",
        "fiscal_period": "2025-09-28",
        "filing_type": "10-K",
        "source": "sec-edgar",
        "filing_id": filing_id,
        "metric": metric,
        "value": 100.0,
        "unit": "USD",
        "fetched_at": "2026-05-20T00:00:00+00:00",
        "raw_relpath": "sec-edgar/CIK0000320193/companyfacts.json",
    }
    row.update(overrides)
    return row


# --------------------------------------------------------------------------
# normalize_fundamentals_rows
# --------------------------------------------------------------------------


def test_normalize_fundamentals_maps_fields() -> None:
    rows = normalize_fundamentals_rows(
        [{"t": "AAPL", "fp": "2025-09-28", "m": "Revenues", "v": 391.0}],
        field_map={"ticker": "t", "fiscal_period": "fp", "metric": "m", "value": "v"},
        source="dart",
    )
    assert rows[0]["ticker"] == "AAPL"
    assert rows[0]["metric"] == "Revenues"
    assert rows[0]["source"] == "dart"
    assert rows[0]["filing_id"] is None


# --------------------------------------------------------------------------
# SEC companyfacts parser
# --------------------------------------------------------------------------

_SEC_BODY = json.dumps(
    {
        "cik": 320193,
        "entityName": "Apple Inc.",
        "facts": {
            "us-gaap": {
                "Revenues": {
                    "units": {
                        "USD": [
                            {"end": "2025-09-28", "val": 391_035_000_000, "form": "10-K",
                             "accn": "0000320193-25-000123"},
                            {"end": "2024-09-30", "val": 383_285_000_000, "form": "10-Q",
                             "accn": "0000320193-24-000999"},
                        ]
                    }
                }
            }
        },
    }
).encode()


def test_sec_companyfacts_parse_filters_by_form_and_emits_blob() -> None:
    resp = HttpResponse(status=200, body=_SEC_BODY, url="http://sec")
    result = sec_companyfacts_parse([resp], _REQ)
    # Only the 10-K entry survives the filing_types filter.
    assert len(result.rows) == 1
    assert result.rows[0]["filing_type"] == "10-K"
    assert result.rows[0]["metric"] == "us-gaap:Revenues"
    assert result.rows[0]["filing_id"] == "0000320193-25-000123"
    assert len(result.raw_blobs) == 1
    assert result.raw_blobs[0].relpath == "sec-edgar/CIK0000320193/companyfacts.json"


def test_sec_companyfacts_parse_without_filter_keeps_all_forms() -> None:
    unfiltered = FundamentalsRequest(
        tickers=("AAPL",), filing_types=(), start=date(2024, 1, 1), end=date(2026, 5, 19)
    )
    result = sec_companyfacts_parse(
        [HttpResponse(status=200, body=_SEC_BODY, url="http://sec")], unfiltered
    )
    assert len(result.rows) == 2


# --------------------------------------------------------------------------
# FundamentalsFetcher.run
# --------------------------------------------------------------------------


def test_fundamentals_fetcher_run_persists_filings_and_blobs(tmp_path: Path) -> None:
    rows = [
        _fund_row("f1", "Revenues"),
        _fund_row("f1", "NetIncome"),
        _fund_row("f2", "Revenues", fiscal_period="2024-09-30"),
    ]
    blob = RawBlob(
        relpath="sec-edgar/CIK0000320193/companyfacts.json", content=b'{"facts":{}}'
    )
    source = FixtureSource("sec-edgar", rows=rows, raw_blobs=[blob])
    result = FundamentalsFetcher("us-fundamentals", [source]).run(
        _REQ,
        filings_root=tmp_path / "filings",
        db_path=tmp_path / "f.sqlite",
        output_dir=tmp_path / "outputs",
    )
    assert result.filings_inserted == 2
    assert result.metric_rows == 3
    assert len(result.raw_paths) == 1
    assert result.raw_paths[0].read_bytes() == b'{"facts":{}}'
    assert result.metadata_path is not None
    assert result.metadata_path.name == "us-fundamentals-2026-05-19.metadata.json"
    meta = json.loads(result.metadata_path.read_text(encoding="utf-8"))
    assert meta["filings_inserted"] == 2
    assert meta["metric_rows"] == 3
    with FundamentalsStore(result.db_path) as store:
        assert store.filing_count() == 2
        assert {m["metric"] for m in store.metrics_for("f1")} == {"Revenues", "NetIncome"}


def test_fundamentals_fetcher_run_dedups_on_second_run(tmp_path: Path) -> None:
    rows = [_fund_row("f1", "Revenues")]
    source = FixtureSource("sec-edgar", rows=rows)
    fetcher = FundamentalsFetcher("us-fundamentals", [source])
    db = tmp_path / "f.sqlite"
    out = tmp_path / "outputs"
    first = fetcher.run(_REQ, filings_root=tmp_path / "filings", db_path=db, output_dir=out)
    second = fetcher.run(_REQ, filings_root=tmp_path / "filings", db_path=db, output_dir=out)
    assert first.filings_inserted == 1
    assert second.filings_inserted == 0
    assert second.filings_ignored == 1


def test_fundamentals_fetcher_run_routes_to_dlq_on_total_failure(tmp_path: Path) -> None:
    dead = FixtureSource("sec-edgar", error=SourceUnavailableError("sec-edgar", "429"))
    dlq = tmp_path / "dlq"
    with pytest.raises(AllSourcesFailedError):
        FundamentalsFetcher("us-fundamentals", [dead]).run(
            _REQ,
            filings_root=tmp_path / "filings",
            db_path=tmp_path / "f.sqlite",
            output_dir=tmp_path / "outputs",
            dlq_dir=dlq,
        )
    files = list(dlq.glob("dlq-*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text(encoding="utf-8"))
    assert record["request"]["tickers"] == ["AAPL"]


def test_kr_and_us_fundamentals_fetchers_have_distinct_names() -> None:
    src = FixtureSource("s", rows=[])
    assert KrFundamentalsFetcher([src]).name == "kr-fundamentals"
    assert UsFundamentalsFetcher([src]).name == "us-fundamentals"
