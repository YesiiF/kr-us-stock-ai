"""Foundation for the F-4 operations layer.

The ops layer runs the post-trade and maintenance tasks: cost tracking,
metric updates, the nightly HTML dashboard, quarterly replays, the DR mock
drill, and phase-promotion gating. Every module is deterministic — the same
inputs always produce the same YAML/HTML artifact.

``MetricsStore`` is the shared WAL-mode SQLite store. Its table layout is
aligned with what :mod:`engine.dashboard.state_api` already reads
(``circuit_state``, ``broker_calls``, ``daily_pnl``), so the dashboard sees
ops-layer writes without changes.

Error hierarchy (rooted at ``engine._errors.EngineError``)::

    OpsError
        MetricCategoryError   (unknown metric category)
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]

from engine._errors import EngineError

# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class OpsError(EngineError):
    """Base class for every operations-layer failure."""


class MetricCategoryError(OpsError):
    """Raised when a metric is filed under an unknown category."""


# --------------------------------------------------------------------------
# Metric inventory
# --------------------------------------------------------------------------

#: The four metric categories of the 36-metric inventory.
METRIC_CATEGORIES = frozenset({"llm", "workflow", "trading", "infra"})


# --------------------------------------------------------------------------
# Metrics store
# --------------------------------------------------------------------------

_SCHEMA = """
CREATE TABLE IF NOT EXISTS metrics (
    metric     TEXT PRIMARY KEY,
    category   TEXT NOT NULL,
    value      REAL,
    unit       TEXT,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS daily_pnl (
    date           TEXT PRIMARY KEY,
    realized_pnl   REAL NOT NULL,
    unrealized_pnl REAL NOT NULL,
    updated_at     TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS daily_cost (
    date              TEXT PRIMARY KEY,
    total_usd         REAL NOT NULL,
    monthly_to_date_usd REAL NOT NULL,
    cap_status        TEXT NOT NULL,
    updated_at        TEXT NOT NULL
);
"""


class MetricsStore:
    """WAL-mode SQLite store for ops-layer metrics, PnL, and cost.

    Use as a context manager, or call :meth:`close` explicitly.
    """

    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def __enter__(self) -> MetricsStore:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    # ---------------------------------------------------------------- metrics

    def upsert_metric(
        self, metric: str, category: str, value: float | None, unit: str = ""
    ) -> None:
        """Insert or update one metric snapshot.

        Raises:
            MetricCategoryError: If ``category`` is not a known category.
        """
        if category not in METRIC_CATEGORIES:
            raise MetricCategoryError(
                f"unknown metric category {category!r} for metric {metric!r}",
                context={"metric": metric, "category": category},
            )
        self._conn.execute(
            "INSERT INTO metrics (metric, category, value, unit, updated_at) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(metric) DO UPDATE SET "
            "category=excluded.category, value=excluded.value, "
            "unit=excluded.unit, updated_at=excluded.updated_at",
            (metric, category, value, unit, _now()),
        )
        self._conn.commit()

    def get_metric(self, metric: str) -> dict[str, Any] | None:
        """Return one metric row, or ``None`` if absent."""
        row = self._conn.execute(
            "SELECT metric, category, value, unit, updated_at FROM metrics WHERE metric = ?",
            (metric,),
        ).fetchone()
        if row is None:
            return None
        return {
            "metric": row[0], "category": row[1], "value": row[2],
            "unit": row[3], "updated_at": row[4],
        }

    def all_metrics(self) -> list[dict[str, Any]]:
        """Return every metric row, ordered by ``(category, metric)``."""
        rows = self._conn.execute(
            "SELECT metric, category, value, unit, updated_at FROM metrics "
            "ORDER BY category, metric"
        ).fetchall()
        return [
            {"metric": r[0], "category": r[1], "value": r[2], "unit": r[3],
             "updated_at": r[4]}
            for r in rows
        ]

    # ------------------------------------------------------------------ pnl

    def upsert_daily_pnl(
        self, day: str, realized: float, unrealized: float
    ) -> None:
        """Insert or update the realized/unrealized PnL for a date."""
        self._conn.execute(
            "INSERT INTO daily_pnl (date, realized_pnl, unrealized_pnl, updated_at) "
            "VALUES (?, ?, ?, ?) "
            "ON CONFLICT(date) DO UPDATE SET "
            "realized_pnl=excluded.realized_pnl, "
            "unrealized_pnl=excluded.unrealized_pnl, updated_at=excluded.updated_at",
            (day, realized, unrealized, _now()),
        )
        self._conn.commit()

    # ----------------------------------------------------------------- cost

    def upsert_daily_cost(
        self, day: str, total_usd: float, monthly_to_date_usd: float, cap_status: str
    ) -> None:
        """Insert or update the cost summary for a date."""
        self._conn.execute(
            "INSERT INTO daily_cost "
            "(date, total_usd, monthly_to_date_usd, cap_status, updated_at) "
            "VALUES (?, ?, ?, ?, ?) "
            "ON CONFLICT(date) DO UPDATE SET "
            "total_usd=excluded.total_usd, "
            "monthly_to_date_usd=excluded.monthly_to_date_usd, "
            "cap_status=excluded.cap_status, updated_at=excluded.updated_at",
            (day, total_usd, monthly_to_date_usd, cap_status, _now()),
        )
        self._conn.commit()

    def get_daily_cost(self, day: str) -> dict[str, Any] | None:
        """Return the cost summary for a date, or ``None`` if absent."""
        row = self._conn.execute(
            "SELECT date, total_usd, monthly_to_date_usd, cap_status "
            "FROM daily_cost WHERE date = ?",
            (day,),
        ).fetchone()
        if row is None:
            return None
        return {
            "date": row[0], "total_usd": row[1],
            "monthly_to_date_usd": row[2], "cap_status": row[3],
        }

    def close(self) -> None:
        """Close the database connection."""
        self._conn.close()


# --------------------------------------------------------------------------
# Journal reading
# --------------------------------------------------------------------------


def read_journal_events(
    journal_dir: Path, *, since: date | None = None
) -> list[dict[str, Any]]:
    """Read all journal events, optionally only files dated on/after ``since``.

    Returns an empty list if the directory does not exist. Malformed lines
    are skipped (the journal is append-only and a torn final line is
    tolerated by readers).
    """
    if not journal_dir.is_dir():
        return []
    events: list[dict[str, Any]] = []
    for path in sorted(journal_dir.glob("*.jsonl")):
        if since is not None and _file_date(path) is not None:
            file_date = _file_date(path)
            if file_date is not None and file_date < since:
                continue
        for line in _iter_lines(path):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return events


def _iter_lines(path: Path) -> Iterator[str]:
    """Yield non-empty stripped lines of a file."""
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            stripped = line.strip()
            if stripped:
                yield stripped


def _file_date(path: Path) -> date | None:
    """Parse ``YYYY-MM-DD`` from a journal filename stem."""
    try:
        return date.fromisoformat(path.stem)
    except ValueError:
        return None


# --------------------------------------------------------------------------
# YAML
# --------------------------------------------------------------------------


def write_yaml(document: dict[str, Any], path: Path) -> Path:
    """Write ``document`` as deterministic YAML (sorted keys)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(document, sort_keys=True, allow_unicode=True, default_flow_style=False),
        encoding="utf-8",
    )
    return path


def _now() -> str:
    """Return the current UTC timestamp as an ISO-8601 string."""
    return datetime.now(UTC).isoformat()
