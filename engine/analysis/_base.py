"""Foundation for the F-2 analysis layer.

The analysis layer turns F-1 fetcher artifacts (EOD Parquet, macro Parquet,
fundamentals SQLite) into planning artifacts: regime tags, thesis picks, and
sized order proposals. Every module here is *deterministic* — the same
inputs always produce the same output YAML, which is the precondition for
the V0-V2 verification layers (P1: reproducible work is not delegated to an
LLM). LLM judgement enters only as an injectable seam at the V4 gate.

Error hierarchy (rooted at ``engine._errors.EngineError``)::

    AnalysisError
        InsufficientDataError   (not enough rows / history to classify)
        StaleDataError          (input artifact older than the freshness bound)
"""

from __future__ import annotations

import sqlite3
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import pandas as pd  # type: ignore[import-untyped]
import yaml  # type: ignore[import-untyped]

from engine._errors import EngineError

# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class AnalysisError(EngineError):
    """Base class for every analysis-layer failure."""


class InsufficientDataError(AnalysisError):
    """Raised when an input artifact lacks enough rows/history to analyze.

    The analysis layer never fabricates: a thin input fails loudly rather
    than producing a low-confidence guess dressed up as a result.
    """


class StaleDataError(AnalysisError):
    """Raised when an input artifact is older than the freshness bound.

    Sizing on stale capital/price data is a documented failure mode
    (risk-sizer spec): refuse rather than size against stale inputs.
    """


# --------------------------------------------------------------------------
# Artifact readers
# --------------------------------------------------------------------------


def read_eod_frame(path: Path) -> pd.DataFrame:
    """Read an EOD Parquet artifact into a normalized DataFrame.

    The ``date`` column is coerced to ``datetime64`` and rows are sorted by
    ``(ticker, date)``.

    Raises:
        InsufficientDataError: If the file is missing or empty.
    """
    frame = _read_parquet(path)
    if "date" in frame.columns:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    sort_cols = [c for c in ("ticker", "date") if c in frame.columns]
    if sort_cols:
        frame = frame.sort_values(sort_cols).reset_index(drop=True)
    return frame


def read_macro_frame(path: Path) -> pd.DataFrame:
    """Read a macro Parquet artifact into a normalized DataFrame.

    Raises:
        InsufficientDataError: If the file is missing or empty.
    """
    frame = _read_parquet(path)
    if "date" in frame.columns:
        frame["date"] = pd.to_datetime(frame["date"], errors="coerce")
    return frame


def pivot_macro(frame: pd.DataFrame) -> pd.DataFrame:
    """Pivot canonical long-form macro rows to a wide date x series_id frame.

    The result is indexed by ``date`` (ascending) with one column per
    ``series_id``; the last value wins on duplicate ``(date, series_id)``.
    """
    wide = frame.pivot_table(
        index="date", columns="series_id", values="value", aggfunc="last"
    )
    return wide.sort_index()


def read_latest_fundamentals(db_path: Path) -> dict[str, dict[str, float]]:
    """Read each ticker's most recent filing metrics from a fundamentals DB.

    Returns:
        ``{ticker: {metric: value}}`` for the latest ``fiscal_period`` per
        ticker. Returns an empty dict if the database does not exist.
    """
    if not db_path.exists():
        return {}
    conn = sqlite3.connect(db_path)
    try:
        rows = conn.execute(
            """
            SELECT f.ticker, fu.metric, fu.value
            FROM filings f
            JOIN fundamentals fu ON fu.filing_id = f.filing_id
            WHERE f.fiscal_period = (
                SELECT MAX(f2.fiscal_period) FROM filings f2 WHERE f2.ticker = f.ticker
            )
            """
        ).fetchall()
    finally:
        conn.close()
    result: dict[str, dict[str, float]] = {}
    for ticker, metric, value in rows:
        if value is None:
            continue
        result.setdefault(ticker, {})[metric] = float(value)
    return result


def _read_parquet(path: Path) -> pd.DataFrame:
    """Read a Parquet file, raising :class:`InsufficientDataError` if absent/empty."""
    if not path.exists():
        raise InsufficientDataError(
            f"input artifact not found: {path}", context={"path": str(path)}
        )
    frame = pd.read_parquet(path)
    if frame.empty:
        raise InsufficientDataError(
            f"input artifact is empty: {path}", context={"path": str(path)}
        )
    return frame


# --------------------------------------------------------------------------
# Freshness
# --------------------------------------------------------------------------


def assert_fresh(artifact_date: date, *, max_age_days: int, today: date | None = None) -> None:
    """Raise :class:`StaleDataError` if ``artifact_date`` is too old.

    Args:
        artifact_date: The date the artifact represents.
        max_age_days: Maximum permitted age in calendar days.
        today: Reference date (defaults to UTC today).

    Raises:
        StaleDataError: If the artifact is older than ``max_age_days``.
    """
    horizon = today or datetime.now(UTC).date()
    age = (horizon - artifact_date).days
    if age > max_age_days:
        raise StaleDataError(
            f"artifact dated {artifact_date.isoformat()} is {age}d old "
            f"(max {max_age_days}d)",
            context={"artifact_date": artifact_date.isoformat(), "age_days": age},
        )


# --------------------------------------------------------------------------
# YAML writer
# --------------------------------------------------------------------------


def write_yaml(document: dict[str, Any], path: Path) -> Path:
    """Write ``document`` as deterministic YAML (sorted keys).

    Returns:
        The path written.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(document, sort_keys=True, allow_unicode=True, default_flow_style=False),
        encoding="utf-8",
    )
    return path
