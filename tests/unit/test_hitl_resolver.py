"""Tests for engine.hitl_resolver."""

from __future__ import annotations

import json
import threading
import time
from collections import Counter
from pathlib import Path

import pytest

from engine._errors import EngineError
from engine.hitl_resolver import (
    HitlChannel,
    HitlResolver,
    HitlStatus,
)


def test_request_creates_pending_file(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    path = r.request("req-1", {"order": {"ticker": "AAPL"}})
    assert path.exists()
    body = json.loads(path.read_text(encoding="utf-8"))
    assert body["request_id"] == "req-1"
    assert body["payload"]["order"]["ticker"] == "AAPL"


def test_request_refuses_duplicate(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-1", {"x": 1})
    with pytest.raises(EngineError, match="already pending"):
        r.request("req-1", {"x": 2})


def test_resolve_approve_moves_file(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-1", {"x": 1})
    res = r.resolve("req-1", approve=True, by=HitlChannel.DASHBOARD)
    assert res.status is HitlStatus.APPROVED
    assert res.by is HitlChannel.DASHBOARD
    assert (tmp_path / "hitl" / "approved" / "req-1.json").exists()
    assert not (tmp_path / "hitl" / "pending" / "req-1.json").exists()


def test_resolve_reject_moves_file(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-2", {"x": 1})
    res = r.resolve("req-2", approve=False, by=HitlChannel.TELEGRAM)
    assert res.status is HitlStatus.REJECTED
    assert (tmp_path / "hitl" / "rejected" / "req-2.json").exists()


def test_resolve_writes_sidecar_with_channel(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-3", {"x": 1})
    r.resolve("req-3", approve=True, by=HitlChannel.WIN11TOAST)
    sidecar = tmp_path / "hitl" / "approved" / "req-3.resolved.json"
    assert sidecar.exists()
    meta = json.loads(sidecar.read_text(encoding="utf-8"))
    assert meta["resolved_by"] == "win11toast"


def test_resolve_absent_returns_absent(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    res = r.resolve("never-was", approve=True, by=HitlChannel.SMTP)
    assert res.status is HitlStatus.ABSENT


def test_resolve_first_responder_wins(tmp_path: Path) -> None:
    """N threads racing to resolve the same request — exactly one succeeds."""
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-race", {"x": 1})

    results: list[HitlStatus] = []
    lock = threading.Lock()
    barrier = threading.Barrier(8)

    def worker(channel: HitlChannel) -> None:
        barrier.wait()
        result = r.resolve("req-race", approve=True, by=channel)
        with lock:
            results.append(result.status)

    threads = [
        threading.Thread(target=worker, args=(c,))
        for c in [
            HitlChannel.DASHBOARD,
            HitlChannel.CC_PERMISSION,
            HitlChannel.TELEGRAM,
            HitlChannel.WIN11TOAST,
            HitlChannel.SMTP,
            HitlChannel.DASHBOARD,
            HitlChannel.TELEGRAM,
            HitlChannel.CC_PERMISSION,
        ]
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    counter = Counter(results)
    # Exactly one APPROVED; everyone else ABSENT.
    assert counter[HitlStatus.APPROVED] == 1
    assert counter[HitlStatus.ABSENT] == len(threads) - 1


def test_status_reflects_filesystem(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    assert r.status("nope") is HitlStatus.ABSENT
    r.request("req-x", {"x": 1})
    assert r.status("req-x") is HitlStatus.PENDING
    r.resolve("req-x", approve=True, by=HitlChannel.DASHBOARD)
    assert r.status("req-x") is HitlStatus.APPROVED


def test_read_returns_body_from_any_subdir(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-r", {"x": "y"})
    body = r.read("req-r")
    assert body is not None
    assert body["payload"]["x"] == "y"
    r.resolve("req-r", approve=False, by=HitlChannel.SMTP)
    body2 = r.read("req-r")
    assert body2 is not None
    assert body2["payload"]["x"] == "y"


def test_read_absent_returns_none(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    assert r.read("nope") is None


def test_resolve_timeouts_moves_expired_requests(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    r.request("req-fast", {"x": 1}, timeout_seconds=0.01)
    r.request("req-slow", {"x": 2}, timeout_seconds=10.0)
    time.sleep(0.05)
    timed = r.resolve_timeouts()
    assert timed == ["req-fast"]
    assert r.status("req-fast") is HitlStatus.TIMED_OUT
    assert r.status("req-slow") is HitlStatus.PENDING


def test_resolve_timeouts_ignores_malformed_pending(tmp_path: Path) -> None:
    r = HitlResolver(tmp_path / "hitl")
    (tmp_path / "hitl" / "pending" / "broken.json").write_text(
        "{ not json", encoding="utf-8"
    )
    timed = r.resolve_timeouts()
    assert timed == []
