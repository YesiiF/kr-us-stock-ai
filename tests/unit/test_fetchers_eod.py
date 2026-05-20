"""Tests for engine.fetchers.eod — normalization, FMP source, EodFetcher."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from engine.fetchers._base import AllSourcesFailedError, EodRequest
from engine.fetchers.eod import (
    EodFetcher,
    KrEodFetcher,
    UsEodFetcher,
    build_fmp_eod_source,
    fmp_eod_parse,
    normalize_eod_rows,
)
from engine.fetchers.sources import FixtureSource, HttpRequest, HttpResponse, SourceUnavailableError

_REQ = EodRequest(markets=("nasdaq",), start=date(2026, 5, 1), end=date(2026, 5, 19))


def _valid_eod_row(**overrides: Any) -> dict[str, Any]:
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


# --------------------------------------------------------------------------
# normalize_eod_rows
# --------------------------------------------------------------------------


def test_normalize_eod_maps_fields_and_fills_blanks() -> None:
    raw = [{"d": "2026-05-19", "c": 100.0, "tk": "AAA"}]
    rows = normalize_eod_rows(
        raw,
        field_map={"date": "d", "close": "c", "ticker": "tk"},
        source_name="krx",
        market="kospi",
    )
    assert rows[0]["date"] == "2026-05-19"
    assert rows[0]["close"] == 100.0
    assert rows[0]["market"] == "kospi"
    assert rows[0]["source_name"] == "krx"
    assert rows[0]["open"] is None  # unmapped -> None


def test_normalize_eod_keeps_record_market_when_present() -> None:
    raw = [{"mk": "kosdaq"}]
    rows = normalize_eod_rows(
        raw, field_map={"market": "mk"}, source_name="krx", market="kospi"
    )
    assert rows[0]["market"] == "kosdaq"


# --------------------------------------------------------------------------
# FMP reference source
# --------------------------------------------------------------------------

_FMP_BODY = json.dumps(
    {
        "symbol": "AAPL",
        "historical": [
            {"date": "2026-05-19", "open": 200, "high": 205, "low": 199, "close": 204, "volume": 5e7},
            {"date": "2026-05-16", "open": 198, "high": 201, "low": 197, "close": 200, "volume": 4e7},
        ],
    }
).encode()


def test_fmp_eod_parse_builds_canonical_rows() -> None:
    resp = HttpResponse(status=200, body=_FMP_BODY, url="http://fmp")
    result = fmp_eod_parse([resp], _REQ)
    assert result.source_name == "fmp"
    assert len(result.rows) == 2
    assert result.rows[0]["ticker"] == "AAPL"
    assert result.rows[0]["close"] == 204
    assert result.rows[0]["market"] == "nasdaq"


def test_build_fmp_eod_source_plans_and_fetches() -> None:
    seen: list[HttpRequest] = []

    def transport(req: HttpRequest) -> HttpResponse:
        seen.append(req)
        return HttpResponse(status=200, body=_FMP_BODY, url=req.url)

    src = build_fmp_eod_source("KEY", ["AAPL"], transport=transport)
    result = src.fetch(_REQ)
    assert len(result.rows) == 2
    assert seen[0].params["apikey"] == "KEY"
    assert seen[0].params["from"] == "2026-05-01"
    assert "AAPL" in seen[0].url


# --------------------------------------------------------------------------
# EodFetcher.run
# --------------------------------------------------------------------------


def test_eod_fetcher_run_writes_parquet_and_metadata(tmp_path: Path) -> None:
    source = FixtureSource("krx", rows=[_valid_eod_row(), _valid_eod_row(ticker="000660")])
    fetcher = EodFetcher("kr", [source])
    result = fetcher.run(_REQ, tmp_path)
    assert result.parquet_path.name == "kr-eod-2026-05-19.parquet"
    assert result.metadata_path.exists()
    assert result.row_count == 2
    assert result.source_used == "krx"
    frame = pd.read_parquet(result.parquet_path)
    assert frame.shape[0] == 2
    meta = json.loads(result.metadata_path.read_text(encoding="utf-8"))
    assert meta["fetcher"] == "kr-eod-fetcher"


def test_kr_and_us_eod_fetchers_use_market_prefix(tmp_path: Path) -> None:
    src = FixtureSource("s", rows=[_valid_eod_row()])
    kr = KrEodFetcher([src]).run(_REQ, tmp_path)
    us = UsEodFetcher([src]).run(_REQ, tmp_path)
    assert kr.parquet_path.name.startswith("kr-eod-")
    assert us.parquet_path.name.startswith("us-eod-")


def test_eod_fetcher_run_routes_to_dlq_on_total_failure(tmp_path: Path) -> None:
    dead = FixtureSource("dead", error=SourceUnavailableError("dead", "down"))
    fetcher = EodFetcher("kr", [dead])
    dlq = tmp_path / "dlq"
    with pytest.raises(AllSourcesFailedError):
        fetcher.run(_REQ, tmp_path, dlq_dir=dlq)
    dlq_files = list(dlq.glob("dlq-*.json"))
    assert len(dlq_files) == 1
    record = json.loads(dlq_files[0].read_text(encoding="utf-8"))
    assert record["fetcher"] == "kr-eod-fetcher"
    assert record["request"]["markets"] == ["nasdaq"]


def test_eod_fetcher_run_raises_without_dlq_when_dir_absent(tmp_path: Path) -> None:
    dead = FixtureSource("dead", error=SourceUnavailableError("dead", "down"))
    with pytest.raises(AllSourcesFailedError):
        EodFetcher("kr", [dead]).run(_REQ, tmp_path)
