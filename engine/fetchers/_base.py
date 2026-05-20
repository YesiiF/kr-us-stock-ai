"""Foundation for the F-1 data-fetcher layer.

The fetcher layer turns remote vendor data into canonical, validated
artifacts on disk. It is read-only on the broker side (BR 1, HITL never).

Design — adapter pattern::

    DataSource (ABC)   - a named provider of canonical rows.
        FixtureSource  - reads recorded payloads from disk (offline TDD).
        LiveHttpSource - real HTTP via an injectable transport callable.
    Fetcher            - orchestrates source failover, schema validation,
                         DLQ routing, and provenance.

No vendor key or network access is required to exercise the framework:
``FixtureSource`` backs the whole pipeline end to end. ``LiveHttpSource``
accepts an injected transport so its parsing logic is testable with
recorded HTTP responses; only the thin default transport touches the
network.

Error hierarchy (rooted at ``engine._errors.EngineError``)::

    DataFetchError
        SourceUnavailableError       (one source failed; failover continues)
            RateLimitError           (source throttled us)
        AllSourcesFailedError        (every source failed; never return empty)
        SchemaValidationError        (normalized rows failed sanity checks)
"""

from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections import deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from typing import Any

from engine._errors import EngineError

# --------------------------------------------------------------------------
# Errors
# --------------------------------------------------------------------------


class DataFetchError(EngineError):
    """Base class for every fetcher-layer failure."""


class SourceUnavailableError(DataFetchError):
    """A single source could not serve the request; failover should continue.

    Attributes:
        source_name: The source that failed.
    """

    def __init__(self, source_name: str, message: str) -> None:
        super().__init__(
            f"source {source_name!r} unavailable: {message}",
            context={"source": source_name},
        )
        self.source_name = source_name


class RateLimitError(SourceUnavailableError):
    """A source rejected us for exceeding its rate budget."""


class AllSourcesFailedError(DataFetchError):
    """Every configured source failed.

    Raised instead of silently returning empty data — an empty result must
    never be mistaken for "the market had no rows".

    Attributes:
        attempts: Per-source ``(source_name, error_message)`` pairs.
    """

    def __init__(self, attempts: Sequence[tuple[str, str]]) -> None:
        joined = "; ".join(f"{name}: {msg}" for name, msg in attempts)
        super().__init__(
            f"all {len(attempts)} source(s) failed: {joined}",
            context={"attempts": [list(a) for a in attempts]},
        )
        self.attempts = list(attempts)


class SchemaValidationError(DataFetchError):
    """Normalized rows violated a canonical-schema sanity check.

    Attributes:
        violations: Human-readable descriptions of each failed check.
    """

    def __init__(self, violations: Sequence[str]) -> None:
        super().__init__(
            f"{len(violations)} schema violation(s): {'; '.join(violations)}",
            context={"violations": list(violations)},
        )
        self.violations = list(violations)


# --------------------------------------------------------------------------
# Rate limiter
# --------------------------------------------------------------------------


class RateLimiter:
    """Sliding-window token-bucket limiter.

    Allows at most ``max_calls`` within any ``period_seconds`` window.
    ``acquire`` sleeps just long enough to stay under the budget. The clock
    and sleep functions are injectable so tests run without real waiting.

    Args:
        max_calls: Maximum calls permitted per window.
        period_seconds: Window length in seconds.
        clock: Monotonic clock source (defaults to ``time.monotonic``).
        sleep: Blocking sleep (defaults to ``time.sleep``).
    """

    def __init__(
        self,
        max_calls: int,
        period_seconds: float,
        *,
        clock: Callable[[], float] | None = None,
        sleep: Callable[[float], None] | None = None,
    ) -> None:
        if max_calls < 1:
            raise ValueError("max_calls must be >= 1")
        if period_seconds <= 0:
            raise ValueError("period_seconds must be > 0")
        self.max_calls = max_calls
        self.period_seconds = period_seconds
        self._clock: Callable[[], float] = clock or time.monotonic
        self._sleep: Callable[[float], None] = sleep or time.sleep
        self._calls: deque[float] = deque()

    def acquire(self) -> float:
        """Block until a call slot is available; return the seconds slept."""
        now = self._clock()
        self._evict(now)
        slept = 0.0
        if len(self._calls) >= self.max_calls:
            wait = self.period_seconds - (now - self._calls[0])
            if wait > 0:
                self._sleep(wait)
                slept = wait
                now = self._clock()
                self._evict(now)
        self._calls.append(now)
        return slept

    def _evict(self, now: float) -> None:
        """Drop timestamps that have aged out of the window."""
        cutoff = now - self.period_seconds
        while self._calls and self._calls[0] <= cutoff:
            self._calls.popleft()


# --------------------------------------------------------------------------
# Requests
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class FetchRequest:
    """Base fetch request. Domain fetchers extend this."""


@dataclass(frozen=True)
class EodRequest(FetchRequest):
    """A request for end-of-day market rows.

    Attributes:
        markets: e.g. ``("kospi", "kosdaq")`` or ``("nyse", "nasdaq")``.
        start: First trading date (inclusive).
        end: Last trading date (inclusive).
    """

    markets: tuple[str, ...]
    start: date
    end: date


@dataclass(frozen=True)
class SeriesSpec:
    """One macro time series to fetch."""

    source: str
    series_id: str
    indicator_name: str = ""


@dataclass(frozen=True)
class MacroRequest(FetchRequest):
    """A request for macro indicator series."""

    series: tuple[SeriesSpec, ...]
    start: date
    end: date


@dataclass(frozen=True)
class FundamentalsRequest(FetchRequest):
    """A request for fundamental filings.

    Attributes:
        tickers: Issuer identifiers (ticker or CIK, source dependent).
        filing_types: e.g. ``("annual", "quarterly")`` or ``("10-K", "10-Q")``.
        start: Filing-period lower bound.
        end: Filing-period upper bound.
    """

    tickers: tuple[str, ...]
    filing_types: tuple[str, ...]
    start: date
    end: date


# --------------------------------------------------------------------------
# Source results
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class RawBlob:
    """A raw vendor artifact to persist verbatim (e.g. an XBRL filing).

    Attributes:
        relpath: Path relative to the filings root.
        content: Verbatim bytes.
        meta: Provenance fields describing the blob.
    """

    relpath: str
    content: bytes
    meta: dict[str, Any] = field(default_factory=dict)


@dataclass
class SourceResult:
    """What a single :class:`DataSource` produced for one request.

    Attributes:
        source_name: The source that produced this result.
        rows: Canonical records (one dict per row).
        raw_blobs: Raw artifacts to persist (fundamentals only).
    """

    source_name: str
    rows: list[dict[str, Any]]
    raw_blobs: list[RawBlob] = field(default_factory=list)


@dataclass
class Provenance:
    """Audit trail describing how an artifact was produced."""

    fetcher: str
    source_used: str
    sources_tried: list[str]
    row_count: int
    fetched_at: str
    request_summary: dict[str, Any]
    failover_notes: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serializable representation."""
        return {
            "fetcher": self.fetcher,
            "source_used": self.source_used,
            "sources_tried": self.sources_tried,
            "row_count": self.row_count,
            "fetched_at": self.fetched_at,
            "request_summary": self.request_summary,
            "failover_notes": self.failover_notes,
        }


# --------------------------------------------------------------------------
# Source ABC
# --------------------------------------------------------------------------


class DataSource(ABC):
    """A named provider that turns a request into canonical rows.

    Implementations must normalize vendor-specific payloads into the
    canonical row schema themselves, so the orchestrating :class:`Fetcher`
    stays vendor-agnostic.
    """

    #: Stable identifier recorded in provenance and metadata.
    name: str = "unnamed"

    @abstractmethod
    def fetch(self, request: FetchRequest) -> SourceResult:
        """Return canonical rows for ``request``.

        Raises:
            SourceUnavailableError: If this source cannot serve the request
                (the orchestrator will fail over to the next source).
        """


# --------------------------------------------------------------------------
# Canonical schema + validators
# --------------------------------------------------------------------------

EOD_FIELDS: tuple[str, ...] = (
    "date",
    "ticker",
    "name",
    "market",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "value",
    "market_cap",
    "shares_outstanding",
    "source_name",
    "fetched_at",
)

MACRO_FIELDS: tuple[str, ...] = (
    "date",
    "series_id",
    "source",
    "indicator_name",
    "value",
    "fetched_at",
)

FUNDAMENTALS_FIELDS: tuple[str, ...] = (
    "ticker",
    "fiscal_period",
    "filing_type",
    "source",
    "filing_id",
    "metric",
    "value",
    "unit",
    "fetched_at",
)

_PRICE_FIELDS: tuple[str, ...] = ("open", "high", "low", "close")


def _utc_today() -> date:
    """Return the current UTC calendar date."""
    return datetime.now(UTC).date()


def _as_date(value: Any) -> date | None:
    """Coerce ``value`` to a ``date``; return ``None`` if it cannot be."""
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        try:
            return date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def validate_eod_rows(rows: Sequence[dict[str, Any]], *, today: date | None = None) -> None:
    """Validate canonical EOD rows.

    Checks: non-empty; required fields present; prices non-negative;
    ``high >= low``; volume/value non-negative; dates parseable and not
    in the future.

    Raises:
        SchemaValidationError: If any check fails.
    """
    horizon = today or _utc_today()
    violations: list[str] = []
    if not rows:
        raise SchemaValidationError(["empty result — refusing to treat as valid EOD data"])
    for i, row in enumerate(rows):
        missing = [f for f in EOD_FIELDS if f not in row]
        if missing:
            violations.append(f"row {i}: missing fields {missing}")
            continue
        d = _as_date(row["date"])
        if d is None:
            violations.append(f"row {i}: unparseable date {row['date']!r}")
        elif d > horizon:
            violations.append(f"row {i}: future-dated {d.isoformat()}")
        for pf in _PRICE_FIELDS:
            pv = row[pf]
            if pv is not None and _is_number(pv) and pv < 0:
                violations.append(f"row {i}: negative {pf} {pv}")
        hi, lo = row["high"], row["low"]
        if _is_number(hi) and _is_number(lo) and hi < lo:
            violations.append(f"row {i}: high {hi} < low {lo}")
        for nf in ("volume", "value"):
            nv = row[nf]
            if nv is not None and _is_number(nv) and nv < 0:
                violations.append(f"row {i}: negative {nf} {nv}")
        if not str(row["ticker"]).strip():
            violations.append(f"row {i}: empty ticker")
    if violations:
        raise SchemaValidationError(violations)


def validate_macro_rows(rows: Sequence[dict[str, Any]], *, today: date | None = None) -> None:
    """Validate canonical macro rows.

    Checks: non-empty; required fields present; dates parseable and not
    future; values numeric when present (``None`` allowed for gaps).

    Raises:
        SchemaValidationError: If any check fails.
    """
    horizon = today or _utc_today()
    violations: list[str] = []
    if not rows:
        raise SchemaValidationError(["empty result — refusing to treat as valid macro data"])
    for i, row in enumerate(rows):
        missing = [f for f in MACRO_FIELDS if f not in row]
        if missing:
            violations.append(f"row {i}: missing fields {missing}")
            continue
        d = _as_date(row["date"])
        if d is None:
            violations.append(f"row {i}: unparseable date {row['date']!r}")
        elif d > horizon:
            violations.append(f"row {i}: future-dated {d.isoformat()}")
        v = row["value"]
        if v is not None and not _is_number(v):
            violations.append(f"row {i}: non-numeric value {v!r}")
        if not str(row["series_id"]).strip():
            violations.append(f"row {i}: empty series_id")
    if violations:
        raise SchemaValidationError(violations)


def validate_fundamentals_rows(
    rows: Sequence[dict[str, Any]], *, today: date | None = None
) -> None:
    """Validate canonical fundamentals rows.

    Checks: non-empty; required fields present; ``fiscal_period`` parseable
    and not future-dated; values numeric when present.

    Raises:
        SchemaValidationError: If any check fails.
    """
    horizon = today or _utc_today()
    violations: list[str] = []
    if not rows:
        raise SchemaValidationError(["empty result — refusing to treat as valid fundamentals"])
    for i, row in enumerate(rows):
        missing = [f for f in FUNDAMENTALS_FIELDS if f not in row]
        if missing:
            violations.append(f"row {i}: missing fields {missing}")
            continue
        d = _as_date(row["fiscal_period"])
        if d is None:
            violations.append(f"row {i}: unparseable fiscal_period {row['fiscal_period']!r}")
        elif d > horizon:
            violations.append(f"row {i}: future-dated fiscal_period {d.isoformat()}")
        v = row["value"]
        if v is not None and not _is_number(v):
            violations.append(f"row {i}: non-numeric value {v!r}")
        if not str(row["ticker"]).strip():
            violations.append(f"row {i}: empty ticker")
    if violations:
        raise SchemaValidationError(violations)


def _is_number(value: Any) -> bool:
    """Return ``True`` if ``value`` is a real number (bools excluded)."""
    return isinstance(value, int | float) and not isinstance(value, bool)


# --------------------------------------------------------------------------
# Fetcher orchestrator
# --------------------------------------------------------------------------


@dataclass
class CollectResult:
    """Outcome of a successful multi-source collection."""

    rows: list[dict[str, Any]]
    raw_blobs: list[RawBlob]
    provenance: Provenance


class Fetcher:
    """Orchestrates source failover and schema validation.

    Domain subclasses add artifact writing on top of :meth:`collect`.

    Args:
        name: Fetcher identifier (recorded in provenance).
        sources: Preference-ordered sources; tried left to right.
        validator: Callable raising :class:`SchemaValidationError` on bad rows.
    """

    def __init__(
        self,
        name: str,
        sources: Sequence[DataSource],
        *,
        validator: Callable[[Sequence[dict[str, Any]]], None],
    ) -> None:
        if not sources:
            raise ValueError("at least one source is required")
        self.name = name
        self.sources = list(sources)
        self._validator = validator

    def collect(self, request: FetchRequest) -> CollectResult:
        """Fetch from sources in preference order until one validates.

        A source that raises :class:`SourceUnavailableError` or produces
        rows failing validation triggers failover to the next source.

        Raises:
            AllSourcesFailedError: If no source yields valid rows.
        """
        attempts: list[tuple[str, str]] = []
        notes: list[str] = []
        for source in self.sources:
            try:
                result = source.fetch(request)
            except SourceUnavailableError as e:
                attempts.append((source.name, str(e)))
                notes.append(f"{source.name}: unavailable — {e}")
                continue
            try:
                self._validator(result.rows)
            except SchemaValidationError as e:
                attempts.append((source.name, str(e)))
                notes.append(f"{source.name}: schema rejected — {e}")
                continue
            return CollectResult(
                rows=result.rows,
                raw_blobs=result.raw_blobs,
                provenance=Provenance(
                    fetcher=self.name,
                    source_used=source.name,
                    sources_tried=[a[0] for a in attempts] + [source.name],
                    row_count=len(result.rows),
                    fetched_at=datetime.now(UTC).isoformat(),
                    request_summary=_summarize_request(request),
                    failover_notes=notes,
                ),
            )
        raise AllSourcesFailedError(attempts)


def _summarize_request(request: FetchRequest) -> dict[str, Any]:
    """Build a JSON-serializable summary of ``request`` for provenance."""
    summary: dict[str, Any] = {"type": type(request).__name__}
    for key, value in vars(request).items():
        if isinstance(value, date):
            summary[key] = value.isoformat()
        elif isinstance(value, tuple):
            summary[key] = [
                v.__dict__ if hasattr(v, "__dict__") else v for v in value
            ]
        else:
            summary[key] = value
    return summary
