"""Tests for engine.fetchers.writers — Parquet, metadata, DLQ, SQLite store."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest

from engine.fetchers._base import DataFetchError, Provenance, RawBlob
from engine.fetchers.writers import (
    FundamentalsStore,
    write_dlq_record,
    write_metadata,
    write_raw_blobs,
    write_rows_parquet,
)

_COLUMNS = ("date", "ticker", "close")


def _provenance() -> Provenance:
    return Provenance(
        fetcher="kr-eod-fetcher",
        source_used="krx",
        sources_tried=["dart", "krx"],
        row_count=2,
        fetched_at="2026-05-20T00:00:00+00:00",
        request_summary={"type": "EodRequest"},
        failover_notes=["dart: unavailable"],
    )


# --------------------------------------------------------------------------
# Parquet
# --------------------------------------------------------------------------


def test_write_rows_parquet_roundtrips(tmp_path: Path) -> None:
    rows = [
        {"date": "2026-05-19", "ticker": "AAA", "close": 10.0},
        {"date": "2026-05-19", "ticker": "BBB", "close": 20.0},
    ]
    path = write_rows_parquet(rows, tmp_path / "out" / "eod.parquet", columns=_COLUMNS)
    assert path.exists()
    frame = pd.read_parquet(path)
    assert list(frame.columns) == list(_COLUMNS)
    assert frame.shape == (2, 3)
    assert frame.iloc[1]["ticker"] == "BBB"


def test_write_rows_parquet_fills_absent_columns_with_null(tmp_path: Path) -> None:
    path = write_rows_parquet(
        [{"date": "2026-05-19", "ticker": "AAA"}],
        tmp_path / "eod.parquet",
        columns=_COLUMNS,
    )
    frame = pd.read_parquet(path)
    assert frame.iloc[0]["close"] != frame.iloc[0]["close"]  # NaN


# --------------------------------------------------------------------------
# Metadata + DLQ
# --------------------------------------------------------------------------


def test_write_metadata_serializes_provenance(tmp_path: Path) -> None:
    path = write_metadata(_provenance(), tmp_path / "eod.metadata.json")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["source_used"] == "krx"
    assert data["sources_tried"] == ["dart", "krx"]
    assert data["row_count"] == 2


def test_write_dlq_record_stamps_and_writes(tmp_path: Path) -> None:
    path = write_dlq_record({"error": "all sources failed"}, tmp_path / "dlq")
    assert path.parent.name == "dlq"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["error"] == "all sources failed"
    assert "dlq_written_at" in data


# --------------------------------------------------------------------------
# Raw blobs
# --------------------------------------------------------------------------


def test_write_raw_blobs_persists_content(tmp_path: Path) -> None:
    blobs = [
        RawBlob(relpath="sec-edgar/CIK1/facts.json", content=b'{"a":1}'),
        RawBlob(relpath="sec-edgar/CIK2/facts.json", content=b'{"b":2}'),
    ]
    written = write_raw_blobs(blobs, tmp_path / "filings")
    assert len(written) == 2
    assert written[0].read_bytes() == b'{"a":1}'


def test_write_raw_blobs_rejects_path_escape(tmp_path: Path) -> None:
    blobs = [RawBlob(relpath="../../etc/evil", content=b"x")]
    with pytest.raises(DataFetchError, match="escapes filings root"):
        write_raw_blobs(blobs, tmp_path / "filings")


# --------------------------------------------------------------------------
# FundamentalsStore
# --------------------------------------------------------------------------


def _filing(filing_id: str = "f1", **overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "filing_id": filing_id,
        "ticker": "AAPL",
        "fiscal_period": "2025-09-28",
        "filing_type": "10-K",
        "source": "sec-edgar",
        "fetched_at": "2026-05-20T00:00:00+00:00",
    }
    base.update(overrides)
    return base


def test_fundamentals_store_inserts_filing_and_metrics(tmp_path: Path) -> None:
    with FundamentalsStore(tmp_path / "f.sqlite") as store:
        inserted = store.upsert_filing(
            _filing(),
            [
                {"metric": "Revenues", "value": 391.0, "unit": "USD"},
                {"metric": "NetIncome", "value": 99.0, "unit": "USD"},
            ],
        )
        assert inserted is True
        assert store.filing_count() == 1
        assert store.metric_count() == 2
        metrics = store.metrics_for("f1")
        assert metrics[0]["metric"] == "NetIncome"  # ordered by metric


def test_fundamentals_store_ignores_duplicate_filing(tmp_path: Path) -> None:
    with FundamentalsStore(tmp_path / "f.sqlite") as store:
        store.upsert_filing(_filing(), [{"metric": "Revenues", "value": 1.0, "unit": "USD"}])
        # Same (ticker, fiscal_period, filing_type) under a new filing_id.
        again = store.upsert_filing(
            _filing(filing_id="f2"),
            [{"metric": "Revenues", "value": 2.0, "unit": "USD"}],
        )
        assert again is False
        assert store.filing_count() == 1
        assert store.metric_count() == 1


def test_fundamentals_store_persists_across_connections(tmp_path: Path) -> None:
    db = tmp_path / "f.sqlite"
    with FundamentalsStore(db) as store:
        store.upsert_filing(_filing(), [{"metric": "Revenues", "value": 1.0, "unit": "USD"}])
    with FundamentalsStore(db) as reopened:
        assert reopened.filing_count() == 1
        assert reopened.metric_count() == 1
