"""F-1 data-fetcher layer — KR/US EOD, fundamentals, and macro indicators.

Turns remote vendor data into canonical, validated artifacts on disk
(Parquet for EOD/macro, SQLite for fundamentals). Read-only on the broker
side (BR 1, HITL never). See :mod:`engine.fetchers._base` for the design.
"""

from __future__ import annotations

from engine.fetchers._base import (
    EOD_FIELDS,
    FUNDAMENTALS_FIELDS,
    MACRO_FIELDS,
    AllSourcesFailedError,
    DataFetchError,
    DataSource,
    EodRequest,
    Fetcher,
    FundamentalsRequest,
    MacroRequest,
    Provenance,
    RateLimiter,
    RateLimitError,
    RawBlob,
    SchemaValidationError,
    SeriesSpec,
    SourceResult,
    SourceUnavailableError,
    validate_eod_rows,
    validate_fundamentals_rows,
    validate_macro_rows,
)
from engine.fetchers.eod import (
    EodFetcher,
    KrEodFetcher,
    UsEodFetcher,
    build_fmp_eod_source,
    normalize_eod_rows,
)
from engine.fetchers.fundamentals import (
    FundamentalsFetcher,
    KrFundamentalsFetcher,
    UsFundamentalsFetcher,
    normalize_fundamentals_rows,
    sec_companyfacts_parse,
)
from engine.fetchers.macro import (
    MacroFetcher,
    build_fred_macro_source,
    normalize_macro_rows,
)
from engine.fetchers.sources import (
    FixtureSource,
    HttpRequest,
    HttpResponse,
    LiveHttpSource,
    requests_transport,
)
from engine.fetchers.writers import (
    FundamentalsStore,
    write_dlq_record,
    write_metadata,
    write_raw_blobs,
    write_rows_parquet,
)

__all__ = [
    # base
    "EOD_FIELDS",
    "MACRO_FIELDS",
    "FUNDAMENTALS_FIELDS",
    "DataFetchError",
    "SourceUnavailableError",
    "RateLimitError",
    "AllSourcesFailedError",
    "SchemaValidationError",
    "DataSource",
    "Fetcher",
    "RateLimiter",
    "RawBlob",
    "SourceResult",
    "Provenance",
    "EodRequest",
    "MacroRequest",
    "FundamentalsRequest",
    "SeriesSpec",
    "validate_eod_rows",
    "validate_macro_rows",
    "validate_fundamentals_rows",
    # sources
    "FixtureSource",
    "LiveHttpSource",
    "HttpRequest",
    "HttpResponse",
    "requests_transport",
    # writers
    "write_rows_parquet",
    "write_metadata",
    "write_dlq_record",
    "write_raw_blobs",
    "FundamentalsStore",
    # eod
    "EodFetcher",
    "KrEodFetcher",
    "UsEodFetcher",
    "normalize_eod_rows",
    "build_fmp_eod_source",
    # macro
    "MacroFetcher",
    "normalize_macro_rows",
    "build_fred_macro_source",
    # fundamentals
    "FundamentalsFetcher",
    "KrFundamentalsFetcher",
    "UsFundamentalsFetcher",
    "normalize_fundamentals_rows",
    "sec_companyfacts_parse",
]
