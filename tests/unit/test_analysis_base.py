"""Tests for engine.analysis._base — readers, freshness, YAML writer."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from engine.analysis._base import (
    InsufficientDataError,
    StaleDataError,
    assert_fresh,
    pivot_macro,
    read_eod_frame,
    read_latest_fundamentals,
    read_macro_frame,
    write_yaml,
)
from engine.fetchers.writers import FundamentalsStore


def _write_parquet(rows: list[dict[str, object]], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(path, index=False, engine="pyarrow")
    return path


# --------------------------------------------------------------------------
# EOD / macro readers
# --------------------------------------------------------------------------


def test_read_eod_frame_coerces_and_sorts(tmp_path: Path) -> None:
    path = _write_parquet(
        [
            {"date": "2026-05-19", "ticker": "BBB", "close": 20.0},
            {"date": "2026-05-18", "ticker": "AAA", "close": 10.0},
        ],
        tmp_path / "eod.parquet",
    )
    frame = read_eod_frame(path)
    assert str(frame["date"].dtype).startswith("datetime64")
    assert list(frame["ticker"]) == ["AAA", "BBB"]


def test_read_eod_frame_missing_raises(tmp_path: Path) -> None:
    with pytest.raises(InsufficientDataError, match="not found"):
        read_eod_frame(tmp_path / "absent.parquet")


def test_read_eod_frame_empty_raises(tmp_path: Path) -> None:
    path = tmp_path / "empty.parquet"
    pd.DataFrame({"date": [], "ticker": [], "close": []}).to_parquet(path, index=False)
    with pytest.raises(InsufficientDataError, match="empty"):
        read_eod_frame(path)


def test_read_macro_frame_and_pivot(tmp_path: Path) -> None:
    path = _write_parquet(
        [
            {"date": "2026-05-18", "series_id": "DGS10", "value": 4.4},
            {"date": "2026-05-19", "series_id": "DGS10", "value": 4.5},
            {"date": "2026-05-19", "series_id": "VIXCLS", "value": 18.0},
        ],
        tmp_path / "macro.parquet",
    )
    wide = pivot_macro(read_macro_frame(path))
    assert list(wide.columns) == ["DGS10", "VIXCLS"]
    assert wide["DGS10"].iloc[-1] == 4.5


# --------------------------------------------------------------------------
# Fundamentals reader
# --------------------------------------------------------------------------


def test_read_latest_fundamentals_picks_latest_period(tmp_path: Path) -> None:
    db = tmp_path / "f.sqlite"
    with FundamentalsStore(db) as store:
        store.upsert_filing(
            {
                "filing_id": "old",
                "ticker": "AAPL",
                "fiscal_period": "2024-09-30",
                "filing_type": "10-K",
                "source": "sec-edgar",
            },
            [{"metric": "Revenues", "value": 383.0, "unit": "USD"}],
        )
        store.upsert_filing(
            {
                "filing_id": "new",
                "ticker": "AAPL",
                "fiscal_period": "2025-09-28",
                "filing_type": "10-Q",
                "source": "sec-edgar",
            },
            [{"metric": "Revenues", "value": 391.0, "unit": "USD"}],
        )
    funds = read_latest_fundamentals(db)
    assert funds["AAPL"]["Revenues"] == 391.0


def test_read_latest_fundamentals_missing_db_returns_empty(tmp_path: Path) -> None:
    assert read_latest_fundamentals(tmp_path / "absent.sqlite") == {}


# --------------------------------------------------------------------------
# Freshness + YAML
# --------------------------------------------------------------------------


def test_assert_fresh_accepts_recent_artifact() -> None:
    assert_fresh(date(2026, 5, 18), max_age_days=5, today=date(2026, 5, 20))


def test_assert_fresh_rejects_stale_artifact() -> None:
    with pytest.raises(StaleDataError, match="old"):
        assert_fresh(date(2026, 5, 1), max_age_days=5, today=date(2026, 5, 20))


def test_write_yaml_roundtrips(tmp_path: Path) -> None:
    import yaml

    path = write_yaml({"b": 2, "a": 1}, tmp_path / "out" / "doc.yaml")
    assert path.exists()
    loaded = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert loaded == {"a": 1, "b": 2}
