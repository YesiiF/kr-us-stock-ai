"""Tests for .claude/hooks/scripts/broker_circuit_breaker.py."""

from __future__ import annotations

import importlib.util
import sqlite3
import sys
from pathlib import Path

import pytest

_HOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / ".claude"
    / "hooks"
    / "scripts"
    / "broker_circuit_breaker.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("broker_circuit_breaker_mod", _HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["broker_circuit_breaker_mod"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def hook():
    return _load_module()


@pytest.mark.parametrize(
    "text",
    [
        "HTTP 401 Unauthorized",
        "HTTP 429 Too Many Requests",
        "HTTP 500 Internal Server Error",
        "Order rejected: insufficient funds",
        "session expired",
        "timeout after 30s",
        "Connection refused",
    ],
)
def test_detect_failure_true(hook, text: str) -> None:
    assert hook.detect_failure(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "Order accepted",
        "Fill at 79520",
        "",
        "HTTP 200 OK",
    ],
)
def test_detect_failure_false(hook, text: str) -> None:
    assert hook.detect_failure(text) is False


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("call to KIS broker failed", "kis"),
        ("alpaca rejected", "alpaca"),
        ("IBKR session expired", "ibkr"),
        ("Kiwoom error", "kiwoom"),
        ("ls server", "ls"),
        ("no broker mention", None),
        ("", None),
    ],
)
def test_detect_broker(hook, text: str, expected: str | None) -> None:
    assert hook.detect_broker(text) == expected


def test_record_call_creates_table_and_inserts(hook, tmp_path: Path) -> None:
    db = tmp_path / "metrics.sqlite"
    hook.record_call(db, "kis", failed=True)
    hook.record_call(db, "alpaca", failed=False)
    conn = sqlite3.connect(str(db))
    try:
        rows = list(conn.execute(
            "SELECT broker, failed FROM broker_calls ORDER BY ts"
        ))
    finally:
        conn.close()
    assert rows == [("kis", 1), ("alpaca", 0)]


def test_record_call_creates_parent_directory(hook, tmp_path: Path) -> None:
    db = tmp_path / "nested" / "dir" / "metrics.sqlite"
    hook.record_call(db, "kis", failed=False)
    assert db.exists()
