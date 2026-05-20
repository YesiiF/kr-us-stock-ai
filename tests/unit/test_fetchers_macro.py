"""Tests for engine.fetchers.macro — normalization, FRED source, MacroFetcher."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from engine.fetchers._base import (
    AllSourcesFailedError,
    MacroRequest,
    SeriesSpec,
    SourceUnavailableError,
)
from engine.fetchers.macro import (
    MacroFetcher,
    build_fred_macro_source,
    fred_macro_parse,
    normalize_macro_rows,
)
from engine.fetchers.sources import FixtureSource, HttpRequest, HttpResponse

_REQ = MacroRequest(
    series=(SeriesSpec("FRED", "DGS10", "US 10y"),),
    start=date(2026, 1, 1),
    end=date(2026, 5, 19),
)


def _macro_row(**overrides: object) -> dict[str, object]:
    row: dict[str, object] = {
        "date": "2026-05-19",
        "series_id": "DGS10",
        "source": "fred",
        "indicator_name": "US 10y",
        "value": 4.5,
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }
    row.update(overrides)
    return row


# --------------------------------------------------------------------------
# normalize_macro_rows
# --------------------------------------------------------------------------


def test_normalize_macro_maps_fields() -> None:
    rows = normalize_macro_rows(
        [{"d": "2026-05-19", "v": 4.5, "sid": "DGS10"}],
        field_map={"date": "d", "value": "v", "series_id": "sid"},
        source="fred",
    )
    assert rows[0]["series_id"] == "DGS10"
    assert rows[0]["value"] == 4.5
    assert rows[0]["source"] == "fred"
    assert rows[0]["indicator_name"] is None


# --------------------------------------------------------------------------
# FRED reference source
# --------------------------------------------------------------------------

_FRED_BODY = json.dumps(
    {
        "observations": [
            {"date": "2026-05-19", "value": "4.50"},
            {"date": "2026-05-16", "value": "."},
        ]
    }
).encode()


def test_fred_macro_parse_coerces_missing_sentinel() -> None:
    resp = HttpResponse(status=200, body=_FRED_BODY, url="http://fred")
    result = fred_macro_parse([resp], _REQ)
    assert result.rows[0]["value"] == 4.5
    assert result.rows[1]["value"] is None  # "." -> None
    assert result.rows[0]["series_id"] == "DGS10"


def test_fred_macro_parse_rejects_response_count_mismatch() -> None:
    with pytest.raises(SourceUnavailableError, match="expected 1 responses"):
        fred_macro_parse([], _REQ)


def test_fred_macro_parse_coerces_unparseable_value_to_none() -> None:
    body = json.dumps({"observations": [{"date": "2026-05-19", "value": "n/a"}]}).encode()
    resp = HttpResponse(status=200, body=body, url="http://fred")
    result = fred_macro_parse([resp], _REQ)
    assert result.rows[0]["value"] is None


def test_build_fred_macro_source_filters_non_fred_series() -> None:
    seen: list[HttpRequest] = []

    def transport(req: HttpRequest) -> HttpResponse:
        seen.append(req)
        return HttpResponse(status=200, body=_FRED_BODY, url=req.url)

    mixed = MacroRequest(
        series=(SeriesSpec("FRED", "DGS10", "US 10y"), SeriesSpec("BOK_ECOS", "X", "KR rate")),
        start=date(2026, 1, 1),
        end=date(2026, 5, 19),
    )
    src = build_fred_macro_source("KEY", transport=transport)
    result = src.fetch(mixed)
    assert len(seen) == 1  # only the FRED series planned
    assert seen[0].params["series_id"] == "DGS10"
    assert len(result.rows) == 2


# --------------------------------------------------------------------------
# MacroFetcher.run
# --------------------------------------------------------------------------


def test_macro_fetcher_run_writes_parquet(tmp_path: Path) -> None:
    source = FixtureSource("fred", rows=[_macro_row(), _macro_row(date="2026-05-16")])
    result = MacroFetcher([source]).run(_REQ, tmp_path)
    assert result.parquet_path.name == "macro-2026-05-19.parquet"
    assert result.row_count == 2
    frame = pd.read_parquet(result.parquet_path)
    assert list(frame.columns)[:2] == ["date", "series_id"]


def test_macro_fetcher_run_routes_to_dlq_on_total_failure(tmp_path: Path) -> None:
    dead = FixtureSource("fred", error=SourceUnavailableError("fred", "down"))
    dlq = tmp_path / "dlq"
    with pytest.raises(AllSourcesFailedError):
        MacroFetcher([dead]).run(_REQ, tmp_path, dlq_dir=dlq)
    files = list(dlq.glob("dlq-*.json"))
    assert len(files) == 1
    record = json.loads(files[0].read_text(encoding="utf-8"))
    assert record["request"]["series"][0]["series_id"] == "DGS10"
