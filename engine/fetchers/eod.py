"""End-of-day market-data fetchers (KR + US).

``EodFetcher`` orchestrates source failover, schema validation, Parquet
writing, and DLQ routing. ``KrEodFetcher`` / ``UsEodFetcher`` are thin
market-tagged specializations.

Two normalization paths are provided:

* :func:`normalize_eod_rows` — a generic ``field_map``-driven mapper. The
  operator supplies the per-vendor key map (e.g. for KRX or PyKRX exports).
* :func:`build_fmp_eod_source` — a concrete reference live source for the
  FMP ``historical-price-full`` endpoint, wired through :class:`LiveHttpSource`.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from engine.fetchers._base import (
    EOD_FIELDS,
    AllSourcesFailedError,
    DataSource,
    EodRequest,
    Fetcher,
    RateLimiter,
    SourceResult,
    validate_eod_rows,
)
from engine.fetchers.sources import (
    HttpRequest,
    HttpResponse,
    LiveHttpSource,
    Transport,
)

FMP_BASE = "https://financialmodelingprep.com"


# --------------------------------------------------------------------------
# Normalization
# --------------------------------------------------------------------------


def normalize_eod_rows(
    records: Sequence[dict[str, Any]],
    *,
    field_map: dict[str, str],
    source_name: str,
    market: str,
    fetched_at: str | None = None,
) -> list[dict[str, Any]]:
    """Map vendor records to canonical EOD rows.

    Args:
        records: Raw vendor records.
        field_map: ``{canonical_field: vendor_key}``; unmapped canonical
            fields become ``None``.
        source_name: Recorded in each row's ``source_name``.
        market: Default ``market`` when a record does not carry one.
        fetched_at: ISO timestamp; defaults to now (UTC).

    Returns:
        Canonical EOD rows (every :data:`EOD_FIELDS` key present).
    """
    stamp = fetched_at or datetime.now(UTC).isoformat()
    rows: list[dict[str, Any]] = []
    for rec in records:
        row: dict[str, Any] = dict.fromkeys(EOD_FIELDS)
        for canonical, vendor_key in field_map.items():
            if canonical in EOD_FIELDS and vendor_key in rec:
                row[canonical] = rec[vendor_key]
        row["market"] = row["market"] or market
        row["source_name"] = source_name
        row["fetched_at"] = stamp
        rows.append(row)
    return rows


# --------------------------------------------------------------------------
# FMP reference live source
# --------------------------------------------------------------------------


def fmp_eod_parse(
    responses: Sequence[HttpResponse],
    request: EodRequest,
) -> SourceResult:
    """Parse FMP ``historical-price-full`` responses into canonical rows.

    Response shape (per symbol)::

        {"symbol": "AAPL", "historical": [{"date": "...", "open": ...}, ...]}
    """
    stamp = datetime.now(UTC).isoformat()
    market = request.markets[0] if request.markets else "us"
    rows: list[dict[str, Any]] = []
    for resp in responses:
        data = resp.json()
        symbol = data.get("symbol")
        for hist in data.get("historical", []):
            row: dict[str, Any] = dict.fromkeys(EOD_FIELDS)
            row.update(
                date=hist.get("date"),
                ticker=symbol,
                name=symbol,
                market=market,
                open=hist.get("open"),
                high=hist.get("high"),
                low=hist.get("low"),
                close=hist.get("close"),
                volume=hist.get("volume"),
                source_name="fmp",
                fetched_at=stamp,
            )
            rows.append(row)
    return SourceResult(source_name="fmp", rows=rows)


def build_fmp_eod_source(
    api_key: str,
    tickers: Sequence[str],
    *,
    transport: Transport | None = None,
    rate_limiter: RateLimiter | None = None,
) -> LiveHttpSource:
    """Build a live FMP EOD source for a fixed ticker universe.

    Args:
        api_key: FMP API key (supplied by the operator at runtime).
        tickers: The symbol universe to request.
        transport: Optional injected transport (defaults to ``requests``).
        rate_limiter: Optional request budget.
    """
    symbols = list(tickers)

    def plan(request: Any) -> list[HttpRequest]:
        eod = request if isinstance(request, EodRequest) else None
        params_base: dict[str, Any] = {"apikey": api_key}
        if eod is not None:
            params_base["from"] = eod.start.isoformat()
            params_base["to"] = eod.end.isoformat()
        return [
            HttpRequest(
                url=f"{FMP_BASE}/api/v3/historical-price-full/{symbol}",
                params=dict(params_base),
            )
            for symbol in symbols
        ]

    return LiveHttpSource(
        "fmp",
        plan_fn=plan,
        parse_fn=lambda resps, req: fmp_eod_parse(resps, req),  # type: ignore[arg-type]
        transport=transport,
        rate_limiter=rate_limiter,
    )


# --------------------------------------------------------------------------
# Fetcher
# --------------------------------------------------------------------------


@dataclass
class EodRunResult:
    """Outcome of a successful :meth:`EodFetcher.run`."""

    parquet_path: Path
    metadata_path: Path
    row_count: int
    source_used: str


class EodFetcher(Fetcher):
    """Orchestrates EOD collection and writes a Parquet artifact.

    Args:
        market_prefix: ``"kr"`` or ``"us"`` — drives the output filename.
        sources: Preference-ordered sources.
    """

    def __init__(self, market_prefix: str, sources: Sequence[DataSource]) -> None:
        super().__init__(
            f"{market_prefix}-eod-fetcher",
            sources,
            validator=validate_eod_rows,
        )
        self.market_prefix = market_prefix

    def run(
        self,
        request: EodRequest,
        output_dir: Path,
        *,
        dlq_dir: Path | None = None,
    ) -> EodRunResult:
        """Collect EOD rows and write ``{prefix}-eod-{end}.parquet``.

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
                        "request": self._request_summary(request),
                        "error": str(e),
                        "attempts": [list(a) for a in e.attempts],
                    },
                    dlq_dir,
                )
            raise
        date_tag = request.end.isoformat()
        stem = f"{self.market_prefix}-eod-{date_tag}"
        parquet_path = write_rows_parquet(
            collected.rows, output_dir / f"{stem}.parquet", columns=EOD_FIELDS
        )
        metadata_path = write_metadata(
            collected.provenance, output_dir / f"{stem}.metadata.json"
        )
        return EodRunResult(
            parquet_path=parquet_path,
            metadata_path=metadata_path,
            row_count=collected.provenance.row_count,
            source_used=collected.provenance.source_used,
        )

    @staticmethod
    def _request_summary(request: EodRequest) -> dict[str, Any]:
        """JSON-serializable summary of an EOD request for the DLQ."""
        return {
            "markets": list(request.markets),
            "start": request.start.isoformat(),
            "end": request.end.isoformat(),
        }


class KrEodFetcher(EodFetcher):
    """KOSPI/KOSDAQ EOD fetcher — output ``outputs/kr-eod-*.parquet``."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        super().__init__("kr", sources)


class UsEodFetcher(EodFetcher):
    """NYSE/NASDAQ EOD fetcher — output ``outputs/us-eod-*.parquet``."""

    def __init__(self, sources: Sequence[DataSource]) -> None:
        super().__init__("us", sources)
