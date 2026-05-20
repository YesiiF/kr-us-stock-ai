"""Concrete :class:`DataSource` implementations.

``FixtureSource`` replays recorded payloads from disk — it backs the entire
offline test suite and the operator's keyless "fixture mode". ``LiveHttpSource``
performs real HTTP through an *injectable transport*, so every vendor's
planning and parsing logic is unit-testable with recorded responses while
only the thin default transport ever touches the network.
"""

from __future__ import annotations

import base64
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from engine.fetchers._base import (
    DataSource,
    FetchRequest,
    RateLimiter,
    RawBlob,
    SourceResult,
    SourceUnavailableError,
)

# --------------------------------------------------------------------------
# Fixture source
# --------------------------------------------------------------------------


class FixtureSource(DataSource):
    """Replays a recorded payload — no network, no keys.

    Exactly one behaviour is active per instance:

    * ``error`` set     -> :meth:`fetch` raises it (simulates an outage).
    * ``payload_path``  -> loads ``{"rows": [...], "raw_blobs": [...]}`` JSON.
    * ``rows`` set      -> returns those rows directly.

    Raw-blob entries accept either ``content_text`` (utf-8) or
    ``content_b64`` (base64 bytes).

    Args:
        name: Source identifier.
        rows: Canonical rows to return verbatim.
        raw_blobs: Raw artifacts to return verbatim.
        payload_path: JSON file to load rows/blobs from.
        error: If set, raised by :meth:`fetch` instead of returning data.
    """

    def __init__(
        self,
        name: str,
        *,
        rows: list[dict[str, Any]] | None = None,
        raw_blobs: list[RawBlob] | None = None,
        payload_path: Path | None = None,
        error: SourceUnavailableError | None = None,
    ) -> None:
        self.name = name
        self._rows = rows
        self._raw_blobs = raw_blobs or []
        self._payload_path = payload_path
        self._error = error

    def fetch(self, request: FetchRequest) -> SourceResult:  # noqa: ARG002
        """Return the recorded payload (request is intentionally ignored)."""
        if self._error is not None:
            raise self._error
        if self._payload_path is not None:
            return self._load_payload(self._payload_path)
        return SourceResult(
            source_name=self.name,
            rows=[dict(r) for r in (self._rows or [])],
            raw_blobs=list(self._raw_blobs),
        )

    def _load_payload(self, path: Path) -> SourceResult:
        """Load a recorded JSON payload from disk."""
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as e:
            raise SourceUnavailableError(self.name, f"fixture load failed: {e}") from e
        rows = list(data.get("rows", []))
        blobs: list[RawBlob] = []
        for entry in data.get("raw_blobs", []):
            blobs.append(_decode_blob(entry))
        return SourceResult(source_name=self.name, rows=rows, raw_blobs=blobs)


def _decode_blob(entry: dict[str, Any]) -> RawBlob:
    """Decode one raw-blob fixture entry into a :class:`RawBlob`."""
    if "content_b64" in entry:
        content = base64.b64decode(entry["content_b64"])
    else:
        content = str(entry.get("content_text", "")).encode("utf-8")
    return RawBlob(
        relpath=entry["relpath"],
        content=content,
        meta=dict(entry.get("meta", {})),
    )


# --------------------------------------------------------------------------
# HTTP transport
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class HttpRequest:
    """A single planned HTTP GET."""

    url: str
    params: dict[str, Any] = field(default_factory=dict)
    headers: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class HttpResponse:
    """A transport-level HTTP response."""

    status: int
    body: bytes
    url: str
    headers: dict[str, str] = field(default_factory=dict)

    def json(self) -> Any:
        """Parse the body as JSON."""
        return json.loads(self.body.decode("utf-8"))

    def text(self) -> str:
        """Decode the body as utf-8 text."""
        return self.body.decode("utf-8")


#: A transport executes one :class:`HttpRequest` and returns a response.
Transport = Callable[[HttpRequest], HttpResponse]


def requests_transport(req: HttpRequest) -> HttpResponse:  # pragma: no cover
    """Default transport backed by the ``requests`` library.

    Excluded from coverage: exercising it requires real network access.
    Tests inject a fake transport instead.
    """
    import requests  # type: ignore[import-untyped]

    resp = requests.get(req.url, params=req.params, headers=req.headers, timeout=30)
    return HttpResponse(
        status=resp.status_code,
        body=resp.content,
        url=resp.url,
        headers=dict(resp.headers),
    )


# --------------------------------------------------------------------------
# Live HTTP source
# --------------------------------------------------------------------------

#: Builds the HTTP requests needed to satisfy a fetch request.
PlanFn = Callable[[FetchRequest], "list[HttpRequest]"]
#: Turns transport responses into a normalized :class:`SourceResult`.
ParseFn = Callable[["list[HttpResponse]", FetchRequest], SourceResult]


class LiveHttpSource(DataSource):
    """Configuration-driven HTTP source.

    All vendor specifics live in two plain functions — ``plan_fn`` (builds
    the HTTP requests) and ``parse_fn`` (normalizes responses) — both fully
    unit-testable with a fake transport. The framework owns rate limiting
    and HTTP-error-to-:class:`SourceUnavailableError` mapping.

    Args:
        name: Source identifier.
        plan_fn: Maps a fetch request to HTTP requests.
        parse_fn: Maps HTTP responses to a :class:`SourceResult`.
        transport: Executes one HTTP request (defaults to ``requests``).
        rate_limiter: Optional budget enforced before each HTTP request.
    """

    def __init__(
        self,
        name: str,
        *,
        plan_fn: PlanFn,
        parse_fn: ParseFn,
        transport: Transport | None = None,
        rate_limiter: RateLimiter | None = None,
    ) -> None:
        self.name = name
        self._plan_fn = plan_fn
        self._parse_fn = parse_fn
        self._transport: Transport = transport or requests_transport
        self._rate_limiter = rate_limiter

    def fetch(self, request: FetchRequest) -> SourceResult:
        """Plan, execute, and parse HTTP requests for ``request``.

        Raises:
            SourceUnavailableError: On any HTTP error, transport exception,
                or empty plan — the orchestrator fails over to the next source.
            RateLimitError: On HTTP 429.
        """
        plan = self._plan_fn(request)
        if not plan:
            raise SourceUnavailableError(self.name, "plan produced no HTTP requests")
        responses: list[HttpResponse] = []
        for http_req in plan:
            if self._rate_limiter is not None:
                self._rate_limiter.acquire()
            responses.append(self._execute(http_req))
        return self._parse_fn(responses, request)

    def _execute(self, http_req: HttpRequest) -> HttpResponse:
        """Run one HTTP request and map error statuses to fetcher errors."""
        from engine.fetchers._base import RateLimitError

        try:
            resp = self._transport(http_req)
        except SourceUnavailableError:
            raise
        except Exception as e:  # noqa: BLE001 — transport may raise anything
            raise SourceUnavailableError(self.name, f"transport error: {e}") from e
        if resp.status == 429:
            raise RateLimitError(self.name, f"HTTP 429 from {http_req.url}")
        if resp.status >= 400:
            raise SourceUnavailableError(
                self.name, f"HTTP {resp.status} from {http_req.url}"
            )
        return resp
