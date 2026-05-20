"""Artifact writers for the fetcher layer.

EOD and macro rows are written as Parquet (+ a ``.metadata.json`` provenance
sidecar). Fundamentals are written as raw blobs plus rows in a WAL-mode
SQLite store that deduplicates filings by ``(ticker, fiscal_period,
filing_type)``. Failed collections are routed to a DLQ directory.

None of these writers touch SOT files (``state.yaml`` / ``transitions.yaml``):
the fetcher layer is BR 1, read-only on the broker side.
"""

from __future__ import annotations

import json
import sqlite3
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engine.fetchers._base import DataFetchError, Provenance, RawBlob

# --------------------------------------------------------------------------
# Parquet + metadata
# --------------------------------------------------------------------------


def write_rows_parquet(
    rows: Sequence[dict[str, Any]],
    path: Path,
    *,
    columns: Sequence[str],
) -> Path:
    """Write canonical ``rows`` to a Parquet file with a fixed column order.

    Args:
        rows: Canonical records.
        path: Destination ``.parquet`` path (parent dirs created).
        columns: Column order; columns absent from a row become null.

    Returns:
        The path written.

    Raises:
        DataFetchError: If Parquet support (``pandas`` + ``pyarrow``) is
            unavailable.
    """
    try:
        import pandas as pd  # type: ignore[import-untyped]
    except ImportError as e:  # pragma: no cover - dependency guard
        raise DataFetchError(
            "Parquet output requires the 'fetchers' extra (pandas + pyarrow)"
        ) from e
    path.parent.mkdir(parents=True, exist_ok=True)
    frame = pd.DataFrame(list(rows), columns=list(columns))
    try:
        frame.to_parquet(path, index=False, engine="pyarrow")
    except ImportError as e:  # pragma: no cover - dependency guard
        raise DataFetchError("Parquet output requires 'pyarrow'") from e
    return path


def write_metadata(
    provenance: Provenance,
    path: Path,
    *,
    extra: dict[str, Any] | None = None,
) -> Path:
    """Write a provenance sidecar as JSON.

    Args:
        provenance: The provenance to serialize.
        path: Destination ``.metadata.json`` path (parent dirs created).
        extra: Optional fields merged into the document (e.g. upsert counts).

    Returns:
        The path written.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    document = provenance.to_dict()
    if extra:
        document.update(extra)
    path.write_text(
        json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def write_dlq_record(payload: dict[str, Any], dlq_dir: Path) -> Path:
    """Write a dead-letter record for a failed collection.

    The filename is timestamped so concurrent failures never collide.

    Returns:
        The DLQ file path written.
    """
    dlq_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S_%f")
    path = dlq_dir / f"dlq-{stamp}.json"
    record = dict(payload)
    record.setdefault("dlq_written_at", datetime.now(UTC).isoformat())
    path.write_text(
        json.dumps(record, indent=2, sort_keys=True, ensure_ascii=False),
        encoding="utf-8",
    )
    return path


def write_raw_blobs(blobs: Sequence[RawBlob], root: Path) -> list[Path]:
    """Persist raw vendor artifacts verbatim under ``root``.

    ``relpath`` values are confined to ``root``; an entry escaping it
    (via ``..`` or an absolute path) raises :class:`DataFetchError`.

    Returns:
        The list of paths written.
    """
    root = root.resolve()
    written: list[Path] = []
    for blob in blobs:
        target = (root / blob.relpath).resolve()
        if root not in target.parents and target != root:
            raise DataFetchError(
                f"raw blob relpath escapes filings root: {blob.relpath!r}"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob.content)
        written.append(target)
    return written


# --------------------------------------------------------------------------
# Fundamentals SQLite store
# --------------------------------------------------------------------------

_SCHEMA = """
CREATE TABLE IF NOT EXISTS filings (
    filing_id     TEXT PRIMARY KEY,
    ticker        TEXT NOT NULL,
    fiscal_period TEXT NOT NULL,
    filing_type   TEXT NOT NULL,
    source        TEXT NOT NULL,
    raw_path      TEXT,
    fetched_at    TEXT NOT NULL,
    UNIQUE(ticker, fiscal_period, filing_type)
);
CREATE TABLE IF NOT EXISTS fundamentals (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    filing_id TEXT NOT NULL REFERENCES filings(filing_id),
    metric    TEXT NOT NULL,
    value     REAL,
    unit      TEXT,
    UNIQUE(filing_id, metric)
);
CREATE INDEX IF NOT EXISTS idx_fundamentals_filing ON fundamentals(filing_id);
"""


class FundamentalsStore:
    """WAL-mode SQLite store for parsed fundamental filings.

    Filings deduplicate on ``(ticker, fiscal_period, filing_type)`` so a
    re-fetched filing is silently ignored (``INSERT OR IGNORE``), never
    double-counted.

    Use as a context manager, or call :meth:`close` explicitly.
    """

    def __init__(self, db_path: Path) -> None:
        db_path.parent.mkdir(parents=True, exist_ok=True)
        self.db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def __enter__(self) -> FundamentalsStore:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def upsert_filing(
        self,
        filing: dict[str, Any],
        metrics: Sequence[dict[str, Any]],
    ) -> bool:
        """Insert a filing and its metrics; ignore exact-duplicate filings.

        Args:
            filing: Keys ``filing_id, ticker, fiscal_period, filing_type,
                source`` (required) and ``raw_path, fetched_at`` (optional).
            metrics: Each with keys ``metric`` (required), ``value``, ``unit``.

        Returns:
            ``True`` if the filing was newly inserted, ``False`` if it was a
            duplicate and therefore ignored.
        """
        cur = self._conn.execute(
            "INSERT OR IGNORE INTO filings "
            "(filing_id, ticker, fiscal_period, filing_type, source, raw_path, fetched_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                filing["filing_id"],
                filing["ticker"],
                filing["fiscal_period"],
                filing["filing_type"],
                filing["source"],
                filing.get("raw_path"),
                filing.get("fetched_at") or datetime.now(UTC).isoformat(),
            ),
        )
        inserted = cur.rowcount == 1
        if inserted:
            self._conn.executemany(
                "INSERT OR IGNORE INTO fundamentals (filing_id, metric, value, unit) "
                "VALUES (?, ?, ?, ?)",
                [
                    (filing["filing_id"], m["metric"], m.get("value"), m.get("unit"))
                    for m in metrics
                ],
            )
        self._conn.commit()
        return inserted

    def filing_count(self) -> int:
        """Return the number of distinct filings stored."""
        row = self._conn.execute("SELECT COUNT(*) FROM filings").fetchone()
        return int(row[0])

    def metric_count(self) -> int:
        """Return the number of metric rows stored."""
        row = self._conn.execute("SELECT COUNT(*) FROM fundamentals").fetchone()
        return int(row[0])

    def metrics_for(self, filing_id: str) -> list[dict[str, Any]]:
        """Return all metric rows for a filing."""
        rows = self._conn.execute(
            "SELECT metric, value, unit FROM fundamentals WHERE filing_id = ? ORDER BY metric",
            (filing_id,),
        ).fetchall()
        return [{"metric": r[0], "value": r[1], "unit": r[2]} for r in rows]

    def close(self) -> None:
        """Close the database connection."""
        self._conn.close()
