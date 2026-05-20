#!/usr/bin/env python3
"""PostToolUse Hook (Bash) — KIS dedup InFlightUnknown detector.

Per ADR-002 (R03-SR-A7 + R04-BI-A4): a NULL cached response within the
5-second dedup window means the broker call was attempted but the
process died before recording the response. Automatic retry is
forbidden; the situation MUST escalate to HITL.

This hook scans the tool output for InFlightUnknown markers and emits a
warning to stderr (exit 0 — non-blocking). The orchestrator is expected
to read journal events and trigger the HITL escalation; this hook only
ensures the operator never misses the signal.

Detection patterns:
    - `InFlightUnknown` (Python exception name)
    - `InFlightUnknownError` (subclass)
    - `dedup_key=<16hex>` + `response=NULL` co-occurrence
"""

from __future__ import annotations

import json
import re
import sys

_INFLIGHT_PATTERNS = [
    re.compile(r"\bInFlightUnknown(?:Error)?\b"),
    re.compile(
        r"dedup_key\s*=\s*[a-f0-9]{16}.*response\s*=\s*NULL",
        re.IGNORECASE | re.DOTALL,
    ),
]


def detect_in_output(text: str) -> bool:
    if not text:
        return False
    return any(p.search(text) for p in _INFLIGHT_PATTERNS)


def main() -> None:
    try:
        stdin_data = sys.stdin.read()
        if not stdin_data.strip():
            sys.exit(0)
        payload = json.loads(stdin_data)
        tool_output = payload.get("tool_response", {}) or {}
        # Common Claude Code tool_response shapes:
        #   {"output": "...", "stderr": "...", "exit_code": 0}
        text_blob = " ".join(
            str(tool_output.get(k, "")) for k in ("output", "stdout", "stderr", "text")
        )
    except (json.JSONDecodeError, KeyError, TypeError):
        sys.exit(0)

    if detect_in_output(text_blob):
        print(
            "KIS DEDUP InFlightUnknown DETECTED. HITL escalation REQUIRED.\n"
            "Per ADR-002: NEVER auto-retry. The orchestrator must escalate "
            "via the 5-channel HITL resolver.",
            file=sys.stderr,
        )
        # Non-blocking: exit 0. The orchestrator will see the journal event
        # and escalate; this hook is an additional operator-visibility net.
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        sys.exit(0)
