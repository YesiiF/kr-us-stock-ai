"""Fundamentals fetchers (KR DART / US SEC EDGAR).

``FundamentalsFetcher`` orchestrates source failover, schema validation,
raw-blob persistence, and SQLite upserts. Filings deduplicate on
``(ticker, fiscal_period, filing_type)`` via the WAL-mode
:class:`~engine.fetchers.writers.FundamentalsStore`.

:func:`sec_companyfacts_parse` is a concrete reference parser for the SEC
EDGAR ``companyfacts`` JSON API. Other vendors (DART) wire through
:func:`normalize_fundamentals_rows` with a vendor ``field_map``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engine.fetchers._base import (
    FUNDAMENTALS_FIELDS,
    AllSourcesFailedError,
    DataSource,
    Fetcher,
    FundamentalsRequest,
    RawBlob,
    SourceResult,
    validate_fundamentals_rows,
)
from engine.fetchers.sources import HttpResponse

SEC_BASE = "https://data.sec.gov"


# --------------------------------------------------------------------------
# Normalization
# --------------------------------------------------------------------------


def normalize_fundamentals_rows(
    records: Sequence[dict[str, Any]],
    *,
    field_map: dict[str, str],
    source: str,
    fetched_at: str | None = None,
) -> list[dict[str, Any]]:
    """Map vendor records to canonical fundamentals rows (one per metric).

    Args:
        records: Raw vendor records.
        field_map: ``{canonical_field: vendor_key}``.
        source: Recorded in each row's ``source``.
        fetched_at: ISO timestamp; defaults to now (UTC).

    Returns:
        Canonical fundamentals rows (every :data:`FUNDAMENTALS_FIELDS` present).
    """
    stamp = fetched_at or datetime.now(UTC).isoformat()
    rows: list[dict[str, Any]] = []
    for rec in records:
        row: dict[str, Any] = dict.fromkeys(FUNDAMENTALS_FIELDS)
        for canonical, vendor_key in field_map.items():
            if canonical in FUNDAMENTALS_FIELDS and vendor_key in rec:
                row[canonical] = rec[vendor_key]
        row["source"] = source
        row["fetched_at"] = stamp
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# SEC EDGAR companyfacts reference parser
# --------------------------------------------------------------------------


def sec_companyfacts_parse(
    responses: Sequence[HttpResponse],
    request: FundamentalsRequest,
) -> SourceResult:
    """Parse SEC EDGAR ``companyfacts`` JSON into canonical rows + raw blobs.

    Response shape::

        {"cik": 320193, "entityName": "Apple Inc.",
         "facts": {"us-gaap": {"Revenues": {"units": {"USD": [
             {"end": "2025-09-28", "val": 391035000000, "form": "10-K",
              "accn": "0000320193-25-000123"}, ...]}}}}}

    One raw blob (the verbatim companyfacts JSON) is emitted per CIK; every
    row carries a ``raw_relpath`` pointing at it.
    """
    stamp = datetime.now(UTC).isoformat()
    allowed = {ft.upper() for ft in request.filing_types}
    rows: list[dict[str, Any]] = []
    blobs: list[RawBlob] = []
    for resp in responses:
        data = resp.json()
        cik_raw = data.get("cik")
        cik = str(cik_raw).zfill(10) if cik_raw is not None else "unknown"
        ticker = data.get("entityName") or cik
        raw_relpath = f"sec-edgar/CIK{cik}/companyfacts.json"
        blobs.append(
            RawBlob(
                relpath=raw_relpath,
                content=resp.body,
                meta={"cik": cik, "entity": data.get("entityName")},
            )
        )
        for taxonomy, concepts in data.get("facts", {}).items():
            for concept, cdata in concepts.items():
                for unit, entries in cdata.get("units", {}).items():
                    for entry in entries:
                        form = str(entry.get("form", "")).upper()
                        if allowed and form not in allowed:
                            continue
                        rows.append(
                            {
                                "ticker": ticker,
                                "fiscal_period": entry.get("end"),
                                "filing_type": form,
                                "source": "sec-edgar",
                                "filing_id": entry.get("accn"),
                                "metric": f"{taxonomy}:{concept}",
                                "value": entry.get("val"),
                                "unit": unit,
                                "fetched_at": stamp,
                                "raw_relpath": raw_relpath,
                            }
                        )
    return SourceResult(source_name="sec-edgar", rows=rows, raw_blobs=blobs)


# --------------------------------------------------------------------------
# Fetcher
# --------------------------------------------------------------------------


@dataclass
class FundamentalsRunResult:
    """Outcome of a successful :meth:`FundamentalsFetcher.run`."""

    db_path: Path
    filings_inserted: int
    filings_ignored: int
    metric_rows: int
    raw_paths: list[Path] = field(default_factory=list)
    source_used: str = ""
    metadata_path: Path | None = None


class FundamentalsFetcher(Fetcher):
    """Orchestrates fundamentals collection into raw blobs + a SQLite store.

    Args:
        name: Fetcher identifier (e.g. ``"kr-fundamentals"``).
        sources: Preference-ordered sources.
    """

    def __init__(self, name: str, sources: Sequence[DataSource]) -> None:
        super().__init__(name, sources, validator=validate_fundamentals_rows)

    def run(
        self,
        request: FundamentalsRequest,
        *,
        filings_root: Path,
        db_path: Path,
        output_dir: Path,
        dlq_dir: Path | None = None,
    ) -> FundamentalsRunResult:
        """Collect filings, persist raw blobs, and upsert into SQLite.

        Writes a ``{name}-{end}.metadata.json`` provenance sidecar (carrying
        upsert counts) under ``output_dir`` for downstream verification.

        Raises:
            AllSourcesFailedError: If every source failed. A DLQ record is
                written first when ``dlq_dir`` is given.
        """
        from engine.fetchers.writers import (
            FundamentalsStore,
            write_dlq_record,
            write_metadata,
            write_raw_blobs,
        )

        try:
            collected = self.collect(request)
        except AllSourcesFailedError as e:
            if dlq_dir is not None:
                write_dlq_record(
                    {
                        "fetcher": self.name,
                        "request": {
                            "tickers": list(request.tickers),
                            "filing_types": list(request.filing_types),
                            "start": request.start.isoformat(),
                            "end": request.end.isoformat(),
                        },
                        "error": str(e),
                        "attempts": [list(a) for a in e.attempts],
                    },
                    dlq_dir,
                )
            raise

        raw_paths = write_raw_blobs(collected.raw_blobs, filings_root)
        grouped = self._group_by_filing(collected.rows)
        inserted = ignored = metric_rows = 0
        with FundamentalsStore(db_path) as store:
            for filing_id, group in grouped.items():
                head = group[0]
                filing = {
                    "filing_id": filing_id,
                    "ticker": head["ticker"],
                    "fiscal_period": head["fiscal_period"],
                    "filing_type": head["filing_type"],
                    "source": head["source"],
                    "raw_path": head.get("raw_relpath"),
                    "fetched_at": head["fetched_at"],
                }
                metrics = [
                    {"metric": r["metric"], "value": r["value"], "unit": r["unit"]}
                    for r in group
                ]
                if store.upsert_filing(filing, metrics):
                    inserted += 1
                    metric_rows += len(metrics)
                else:
                    ignored += 1
        metadata_path = write_metadata(
            collected.provenance,
            output_dir / f"{self.name}-{request.end.isoformat()}.metadata.json",
            extra={
                "filings_inserted": inserted,
                "filings_ignored": ignored,
                "metric_rows": metric_rows,
            },
        )
        return FundamentalsRunResult(
            db_path=db_path,
            filings_inserted=inserted,
            filings_ignored=ignored,
            metric_rows=metric_rows,
            raw_paths=raw_paths,
            source_used=collected.provenance.source_used,
            metadata_path=metadata_path,
        )

    @staticmethod
    def _group_by_filing(
        rows: Sequence[dict[str, Any]],
    ) -> dict[str, list[dict[str, Any]]]:
        """Group metric rows by ``filing_id``, preserving first-seen order."""
        grouped: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            grouped.setdefault(str(row["filing_id"]), []).append(row)
        return grouped


class KrFundamentalsFetcher(FundamentalsFetcher):
    """DART fundamentals fetcher for Korean issuers."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        super().__init__("kr-fundamentals", sources)


class UsFundamentalsFetcher(FundamentalsFetcher):
    """SEC EDGAR fundamentals fetcher for US issuers."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        super().__init__("us-fundamentals", sources)
