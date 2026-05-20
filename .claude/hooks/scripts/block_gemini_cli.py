#!/usr/bin/env python3
"""PreToolUse Hook (Bash) — Gemini CLI ToS guard.

Per ADR-012: Gemini CLI oauth-personal third-party reuse is a 2026-04
Google ToS violation. Detected patterns trigger an exit-2 block.

Detection patterns (deterministic — no LLM judgment):
    - bare `gemini` command (with word boundary)
    - `gemini-cli`, `@google/gemini-cli`
    - access to `~/.config/gemini/`, `~/.gemini/` directories
    - `npm install -g gemini`, `pipx install gemini`, etc.

Approved alternative (option A): OpenAI Codex via `codex-plugin-cc`.
Vertex AI API key (option C) is a separate user-decision (round-05).

Hook protocol:
    - Reads PreToolUse JSON from stdin.
    - exit 2 + stderr message → blocks the command + tells Claude why.
    - exit 0 → command proceeds.
    - Safety-first: any unexpected error exits 0 (never block Claude).
"""

from __future__ import annotations

import json
import re
import sys

# Each tuple: (compiled_regex, stderr_message_for_claude).
# Bare `gemini` matches only when not followed by a word char OR hyphen, so
# `gemini-cli` (handled separately) and `gemini-like-other-thing` (not us)
# don't both match the bare pattern. `gemini-cli` is its own pattern.
_BLOCKED_PATTERNS: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"(?<![\w/-])gemini(?![\w-])", re.IGNORECASE),
        "Direct invocation of the Gemini CLI is blocked.",
    ),
    (
        re.compile(r"\bgemini-cli\b", re.IGNORECASE),
        "gemini-cli invocation is blocked.",
    ),
    (
        re.compile(r"@google/gemini-cli", re.IGNORECASE),
        "@google/gemini-cli installation is blocked.",
    ),
    (
        re.compile(r"~/\.(?:config/)?gemini(?:/|$)", re.IGNORECASE),
        "Access to Gemini CLI's OAuth credential directory is blocked.",
    ),
    (
        re.compile(r"gcloud\s+auth\s+application-default\s+login.*gemini", re.IGNORECASE),
        "Gemini-targeted gcloud OAuth flow is blocked.",
    ),
]

_BLOCK_REASON = (
    "Reason (ADR-012): Gemini CLI oauth-personal reuse violates Google's "
    "2026-04 ToS and risks account suspension. Use OpenAI Codex via "
    "codex-plugin-cc (option A) instead. Vertex AI API key (option C) is "
    "pending round-05 user decision."
)


def check_command(command: str) -> str | None:
    """Return a stderr message if the command should be blocked, else None."""
    if not command:
        return None
    for pattern, message in _BLOCKED_PATTERNS:
        if pattern.search(command):
            return message
    return None


def main() -> None:
    """Read PreToolUse JSON from stdin and decide block / pass."""
    try:
        stdin_data = sys.stdin.read()
        if not stdin_data.strip():
            sys.exit(0)
        payload = json.loads(stdin_data)
        command = payload.get("tool_input", {}).get("command", "") or ""
    except (json.JSONDecodeError, KeyError, TypeError):
        sys.exit(0)

    block_message = check_command(command)
    if block_message:
        print(
            f"GEMINI CLI BLOCKED: {block_message}\n{_BLOCK_REASON}\n"
            f"Command was: {command[:200]}",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        # Safety-first: unexpected errors must not block Claude.
        sys.exit(0)
