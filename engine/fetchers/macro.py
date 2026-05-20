"""Macro indicator fetcher (FRED / BOK ECOS / Yahoo).

``MacroFetcher`` orchestrates source failover, schema validation, and Parquet
writing for macro time series. :func:`build_fred_macro_source` is a concrete
reference live source for the FRED ``series/observations`` endpoint; other
vendors can be wired through :func:`normalize_macro_rows` with a vendor
``field_map``.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engine.fetchers._base import (
    MACRO_FIELDS,
    AllSourcesFailedError,
    DataSource,
    Fetcher,
    MacroRequest,
    RateLimiter,
    SourceResult,
    SourceUnavailableError,
    validate_macro_rows,
)
from engine.fetchers.sources import (
    HttpRequest,
    HttpResponse,
    LiveHttpSource,
    Transport,
)

FRED_BASE = "https://api.stlouisfed.org"
#: FRED encodes a missing observation as a bare ".".
_FRED_MISSING = {".", "", None}


# --------------------------------------------------------------------------
# Normalization
# --------------------------------------------------------------------------


def normalize_macro_rows(
    records: Sequence[dict[str, Any]],
    *,
    field_map: dict[str, str],
    source: str,
    fetched_at: str | None = None,
) -> list[dict[str, Any]]:
    """Map vendor records to canonical macro rows.

    Args:
        records: Raw vendor records.
        field_map: ``{canonical_field: vendor_key}``.
        source: Recorded in each row's ``source``.
        fetched_at: ISO timestamp; defaults to now (UTC).

    Returns:
        Canonical macro rows (every :data:`MACRO_FIELDS` key present).
    """
    stamp = fetched_at or datetime.now(UTC).isoformat()
    rows: list[dict[str, Any]] = []
    for rec in records:
        row: dict[str, Any] = dict.fromkeys(MACRO_FIELDS)
        for canonical, vendor_key in field_map.items():
            if canonical in MACRO_FIELDS and vendor_key in rec:
                row[canonical] = rec[vendor_key]
        row["source"] = source
        row["fetched_at"] = stamp
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# FRED reference live source
# --------------------------------------------------------------------------


def _coerce_fred_value(raw: Any) -> float | None:
    """Coerce a FRED observation value, mapping the "." sentinel to None."""
    if raw in _FRED_MISSING:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


def fred_macro_parse(
    responses: Sequence[HttpResponse],
    request: MacroRequest,
) -> SourceResult:
    """Parse FRED ``series/observations`` responses into canonical rows.

    Responses are aligned positionally with the FRED series in ``request``.

    Response shape::

        {"observations": [{"date": "2026-05-19", "value": "4.50"}, ...]}
    """
    stamp = datetime.now(UTC).isoformat()
    fred_series = [s for s in request.series if s.source.upper() == "FRED"]
    if len(responses) != len(fred_series):
        raise SourceUnavailableError(
            "fred", f"expected {len(fred_series)} responses, got {len(responses)}"
        )
    rows: list[dict[str, Any]] = []
    for spec, resp in zip(fred_series, responses, strict=True):
        data = resp.json()
        for obs in data.get("observations", []):
            rows.append(
                {
                    "date": obs.get("date"),
                    "series_id": spec.series_id,
                    "source": "fred",
                    "indicator_name": spec.indicator_name or spec.series_id,
                    "value": _coerce_fred_value(obs.get("value")),
                    "fetched_at": stamp,
                }
            )
    return SourceResult(source_name="fred", rows=rows)


def build_fred_macro_source(
    api_key: str,
    *,
    transport: Transport | None = None,
    rate_limiter: RateLimiter | None = None,
) -> LiveHttpSource:
    """Build a live FRED macro source.

    Args:
        api_key: FRED API key (supplied by the operator at runtime).
        transport: Optional injected transport (defaults to ``requests``).
        rate_limiter: Optional request budget (FRED allows ~120 req/min).
    """

    def plan(request: Any) -> list[HttpRequest]:
        macro = request if isinstance(request, MacroRequest) else None
        if macro is None:
            return []
        plan_reqs: list[HttpRequest] = []
        for spec in macro.series:
            if spec.source.upper() != "FRED":
                continue
            plan_reqs.append(
                HttpRequest(
                    url=f"{FRED_BASE}/fred/series/observations",
                    params={
                        "series_id": spec.series_id,
                        "api_key": api_key,
                        "file_type": "json",
                        "observation_start": macro.start.isoformat(),
                        "observation_end": macro.end.isoformat(),
                    },
                )
            )
        return plan_reqs

    return LiveHttpSource(
        "fred",
        plan_fn=plan,
        parse_fn=lambda resps, req: fred_macro_parse(resps, req),  # type: ignore[arg-type]
        transport=transport,
        rate_limiter=rate_limiter,
    )


# --------------------------------------------------------------------------
# Fetcher
# --------------------------------------------------------------------------


@dataclass
class MacroRunResult:
    """Outcome of a successful :meth:`MacroFetcher.run`."""

    parquet_path: Path
    metadata_path: Path
    row_count: int
    source_used: str


class MacroFetcher(Fetcher):
    """Orchestrates macro collection and writes a Parquet artifact."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        super().__init__("macro-fetcher", sources, validator=validate_macro_rows)

    def run(
        self,
        request: MacroRequest,
        output_dir: Path,
        *,
        dlq_dir: Path | None = None,
    ) -> MacroRunResult:
        """Collect macro rows and write ``macro-{end}.parquet``.

        Raises:
            AllSourcesFailedError: If every source failed. A DLQ record is
                written first when ``dlq_dir`` is given.
        """
        from engine.fetchers.writers import write_dlq_record, write_metadata, write_rows_parquet

        try:
            collected = self.collect(request)
        except AllSourcesFailedError as e:
            if dlq_dir is not None:
                write_dlq_record(
                    {
                        "fetcher": self.name,
                        "request": {
                            "series": [vars(s) for s in request.series],
                            "start": request.start.isoformat(),
                            "end": request.end.isoformat(),
                        },
                        "error": str(e),
                        "attempts": [list(a) for a in e.attempts],
                    },
                    dlq_dir,
                )
            raise
        date_tag = request.end.isoformat()
        stem = f"macro-{date_tag}"
        parquet_path = write_rows_parquet(
            collected.rows, output_dir / f"{stem}.parquet", columns=MACRO_FIELDS
        )
        metadata_path = write_metadata(
            collected.provenance, output_dir / f"{stem}.metadata.json"
        )
        return MacroRunResult(
            parquet_path=parquet_path,
            metadata_path=metadata_path,
            row_count=collected.provenance.row_count,
            source_used=collected.provenance.source_used,
        )
