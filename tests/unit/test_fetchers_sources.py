"""Tests for engine.fetchers.sources — FixtureSource + LiveHttpSource."""

from __future__ import annotations

import base64
import json
from datetime import date
from pathlib import Path
from typing import Any

import pytest

from engine.fetchers._base import (
    EodRequest,
    RateLimiter,
    RateLimitError,
    SourceUnavailableError,
)
from engine.fetchers.sources import (
    FixtureSource,
    HttpRequest,
    HttpResponse,
    LiveHttpSource,
)

_FIXTURE = Path(__file__).parent.parent / "fixtures" / "fetchers" / "kr_eod_sample.json"
_REQ = EodRequest(markets=("kospi",), start=date(2026, 5, 19), end=date(2026, 5, 19))


# --------------------------------------------------------------------------
# FixtureSource
# --------------------------------------------------------------------------


def test_fixture_source_returns_inline_rows() -> None:
    src = FixtureSource("inline", rows=[{"ticker": "AAA"}])
    result = src.fetch(_REQ)
    assert result.source_name == "inline"
    assert result.rows == [{"ticker": "AAA"}]


def test_fixture_source_copies_rows_defensively() -> None:
    rows = [{"ticker": "AAA"}]
    src = FixtureSource("inline", rows=rows)
    src.fetch(_REQ).rows[0]["ticker"] = "MUTATED"
    assert rows[0]["ticker"] == "AAA"


def test_fixture_source_raises_configured_error() -> None:
    src = FixtureSource("dead", error=SourceUnavailableError("dead", "outage"))
    with pytest.raises(SourceUnavailableError, match="outage"):
        src.fetch(_REQ)


def test_fixture_source_loads_payload_file() -> None:
    src = FixtureSource("krx", payload_path=_FIXTURE)
    result = src.fetch(_REQ)
    assert len(result.rows) == 2
    assert result.rows[0]["ticker"] == "005930"


def test_fixture_source_decodes_raw_blobs(tmp_path: Path) -> None:
    payload = {
        "rows": [],
        "raw_blobs": [
            {"relpath": "a.txt", "content_text": "hello", "meta": {"k": "v"}},
            {"relpath": "b.bin", "content_b64": base64.b64encode(b"\x00\x01").decode()},
        ],
    }
    path = tmp_path / "payload.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    result = FixtureSource("s", payload_path=path).fetch(_REQ)
    assert result.raw_blobs[0].content == b"hello"
    assert result.raw_blobs[0].meta == {"k": "v"}
    assert result.raw_blobs[1].content == b"\x00\x01"


def test_fixture_source_bad_payload_raises_source_unavailable(tmp_path: Path) -> None:
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(SourceUnavailableError, match="fixture load failed"):
        FixtureSource("s", payload_path=path).fetch(_REQ)


# --------------------------------------------------------------------------
# HttpResponse
# --------------------------------------------------------------------------


def test_http_response_json_and_text() -> None:
    resp = HttpResponse(status=200, body=b'{"a": 1}', url="http://x")
    assert resp.json() == {"a": 1}
    assert resp.text() == '{"a": 1}'


# --------------------------------------------------------------------------
# LiveHttpSource
# --------------------------------------------------------------------------


def _ok_transport(body: bytes = b'{"rows": []}') -> Any:
    def transport(req: HttpRequest) -> HttpResponse:
        return HttpResponse(status=200, body=body, url=req.url)

    return transport


def _plan_one(_request: Any) -> list[HttpRequest]:
    return [HttpRequest(url="http://api/x")]


def _parse_echo(responses: list[HttpResponse], _request: Any) -> Any:
    from engine.fetchers._base import SourceResult

    return SourceResult(source_name="echo", rows=[r.json() for r in responses])


def test_live_source_executes_and_parses() -> None:
    src = LiveHttpSource(
        "echo", plan_fn=_plan_one, parse_fn=_parse_echo, transport=_ok_transport()
    )
    result = src.fetch(_REQ)
    assert result.rows == [{"rows": []}]


def test_live_source_empty_plan_is_unavailable() -> None:
    src = LiveHttpSource(
        "echo", plan_fn=lambda _r: [], parse_fn=_parse_echo, transport=_ok_transport()
    )
    with pytest.raises(SourceUnavailableError, match="no HTTP requests"):
        src.fetch(_REQ)


def test_live_source_maps_429_to_rate_limit_error() -> None:
    def transport(req: HttpRequest) -> HttpResponse:
        return HttpResponse(status=429, body=b"", url=req.url)

    src = LiveHttpSource("echo", plan_fn=_plan_one, parse_fn=_parse_echo, transport=transport)
    with pytest.raises(RateLimitError, match="429"):
        src.fetch(_REQ)


def test_live_source_maps_http_error_to_unavailable() -> None:
    def transport(req: HttpRequest) -> HttpResponse:
        return HttpResponse(status=503, body=b"", url=req.url)

    src = LiveHttpSource("echo", plan_fn=_plan_one, parse_fn=_parse_echo, transport=transport)
    with pytest.raises(SourceUnavailableError, match="HTTP 503"):
        src.fetch(_REQ)


def test_live_source_maps_transport_exception_to_unavailable() -> None:
    def transport(_req: HttpRequest) -> HttpResponse:
        raise ConnectionError("network down")

    src = LiveHttpSource("echo", plan_fn=_plan_one, parse_fn=_parse_echo, transport=transport)
    with pytest.raises(SourceUnavailableError, match="transport error"):
        src.fetch(_REQ)


def test_live_source_propagates_source_unavailable_from_transport() -> None:
    def transport(_req: HttpRequest) -> HttpResponse:
        raise SourceUnavailableError("echo", "deliberate")

    src = LiveHttpSource("echo", plan_fn=_plan_one, parse_fn=_parse_echo, transport=transport)
    with pytest.raises(SourceUnavailableError, match="deliberate"):
        src.fetch(_REQ)


def test_live_source_applies_rate_limiter() -> None:
    slept: list[float] = []
    clock = [0.0]

    def fake_sleep(seconds: float) -> None:
        slept.append(seconds)
        clock[0] += seconds

    limiter = RateLimiter(1, 10.0, clock=lambda: clock[0], sleep=fake_sleep)

    def plan_two(_request: Any) -> list[HttpRequest]:
        return [HttpRequest(url="http://api/1"), HttpRequest(url="http://api/2")]

    src = LiveHttpSource(
        "echo",
        plan_fn=plan_two,
        parse_fn=_parse_echo,
        transport=_ok_transport(),
        rate_limiter=limiter,
    )
    src.fetch(_REQ)
    assert slept == [pytest.approx(10.0)]
