#!/usr/bin/env python3
"""PostToolUse Hook (Bash) — Broker circuit-breaker tracker.

Per ADR-008 + workflow.md Phase 5 §7.2: when a broker exhibits
consecutive failures (≥ 3) OR an error rate over 30% within a rolling
5-minute window, the circuit OPENs and order submission to that broker
is blocked until automatic HALF_OPEN probe succeeds (30 min later).

This hook tracks broker-call outcomes into `.workflow/metrics.sqlite`
table `broker_calls` and writes the circuit state to `state.yaml`
indirectly by emitting a journal event that the orchestrator picks up.

The hook itself is read-mostly: it does not open the circuit
(that's the orchestrator's responsibility); it only records the data
that drives the decision. Non-blocking (exit 0).

Detection patterns in tool output:
    - HTTP status codes: 401, 403, 429, 5xx
    - Broker reject phrases: "rejected", "insufficient funds",
      "session expired", "timeout"
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import time
from pathlib import Path

_FAILURE_PATTERNS = [
    re.compile(r"HTTP\s+(?:401|403|429|5\d\d)", re.IGNORECASE),
    re.compile(r"\brejected\b", re.IGNORECASE),
    re.compile(r"insufficient\s+funds", re.IGNORECASE),
    re.compile(r"session\s+expired", re.IGNORECASE),
    re.compile(r"\btimeout\b", re.IGNORECASE),
    re.compile(r"connection\s+refused", re.IGNORECASE),
]

_BROKER_TOKENS = ("kis", "alpaca", "ibkr", "kiwoom", "ls")


def detect_failure(text: str) -> bool:
    if not text:
        return False
    return any(p.search(text) for p in _FAILURE_PATTERNS)


def detect_broker(text: str) -> str | None:
    if not text:
        return None
    lower = text.lower()
    for token in _BROKER_TOKENS:
        if token in lower:
            return token
    return None


def record_call(db_path: Path, broker: str, *, failed: bool) -> None:
    """Insert a broker-call row. Creates the table on first call."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), isolation_level=None)
    try:
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA busy_timeout = 2000;")
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS broker_calls (
                ts REAL NOT NULL,
                broker TEXT NOT NULL,
                failed INTEGER NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_broker_calls_ts
              ON broker_calls(ts);
            """
        )
        conn.execute(
            "INSERT INTO broker_calls (ts, broker, failed) VALUES (?, ?, ?)",
            (time.time(), broker, 1 if failed else 0),
        )
    finally:
        conn.close()


def main() -> None:
    try:
        stdin_data = sys.stdin.read()
        if not stdin_data.strip():
            sys.exit(0)
        payload = json.loads(stdin_data)
    except (json.JSONDecodeError, TypeError):
        sys.exit(0)

    tool_input = payload.get("tool_input", {}) or {}
    tool_response = payload.get("tool_response", {}) or {}
    command = str(tool_input.get("command", "") or "")
    output = " ".join(
        str(tool_response.get(k, "")) for k in ("output", "stdout", "stderr", "text")
    )
    combined = f"{command}\n{output}"

    broker = detect_broker(combined)
    if broker is None:
        sys.exit(0)

    failed = detect_failure(output)
    project_root = Path(os.environ.get("CLAUDE_PROJECT_DIR", ".")).resolve()
    db_path = project_root / ".workflow" / "metrics.sqlite"
    try:
        record_call(db_path, broker, failed=failed)
    except (OSError, sqlite3.Error):
        # Recording is best-effort; never block on infra errors.
        pass

    if failed:
        # Surface a soft warning so the operator notices even before the
        # orchestrator reads the metrics table.
        print(
            f"BROKER FAILURE RECORDED: broker={broker}. Consecutive failures "
            "≥ 3 or error_rate_5m > 30% will trigger circuit OPEN.",
            file=sys.stderr,
        )
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        sys.exit(0)
