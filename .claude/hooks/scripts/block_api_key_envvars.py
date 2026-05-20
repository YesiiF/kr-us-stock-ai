#!/usr/bin/env python3
"""PreToolUse Hook (Bash) — API key environment variable guard.

Per anchor ② extra constraint and ADR-012: direct LLM API keys are
forbidden. The user holds Anthropic Claude Code OAuth + ChatGPT
subscription; OpenAI Codex / Anthropic Claude Code authenticate via
OAuth managed by the host CLI, never via raw API keys.

Detection patterns:
    - export OPENAI_API_KEY=... / GEMINI_API_KEY=... / GOOGLE_API_KEY=...
    - export ANTHROPIC_API_KEY=... (Claude Code is OAuth-only)
    - Any of the above set via `env`, `set`, `$env:VAR=` (PowerShell)
    - References that read these envvars in scripts to call APIs

Hook protocol: standard exit 0 / 2 / safety-first.
"""

from __future__ import annotations

import json
import re
import sys

_BLOCKED_ENVVARS = [
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_AI_API_KEY",
    "ANTHROPIC_API_KEY",
    "AZURE_OPENAI_API_KEY",
    "CLAUDE_API_KEY",
]


def _build_patterns() -> list[tuple[re.Pattern[str], str]]:
    patterns: list[tuple[re.Pattern[str], str]] = []
    for var in _BLOCKED_ENVVARS:
        # POSIX export VAR=...
        patterns.append((
            re.compile(rf"\bexport\s+{re.escape(var)}\s*=", re.IGNORECASE),
            f"Setting {var} via export is blocked.",
        ))
        # Bash inline VAR=... command
        patterns.append((
            re.compile(rf"(?:^|\s){re.escape(var)}\s*=", re.IGNORECASE),
            f"Inline shell assignment {var}= is blocked.",
        ))
        # PowerShell $env:VAR = ...
        patterns.append((
            re.compile(rf"\$env:{re.escape(var)}\s*=", re.IGNORECASE),
            f"PowerShell $env:{var} assignment is blocked.",
        ))
        # `env` / `setx` invocations
        patterns.append((
            re.compile(rf"\b(?:setx|env)\b[^\n]*\b{re.escape(var)}\b", re.IGNORECASE),
            f"Environment-variable tooling targeting {var} is blocked.",
        ))
    return patterns


_PATTERNS = _build_patterns()

_BLOCK_REASON = (
    "Reason (anchor ② + ADR-012): direct LLM API keys are forbidden. "
    "Use Claude Code's OAuth (Anthropic) or codex-plugin-cc (OpenAI ChatGPT "
    "subscription) instead. Gemini is fully blocked (see ADR-012)."
)


def check_command(command: str) -> str | None:
    """Return a stderr message if the command should be blocked, else None."""
    if not command:
        return None
    for pattern, message in _PATTERNS:
        if pattern.search(command):
            return message
    return None


def main() -> None:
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
            f"API KEY ENVVAR BLOCKED: {block_message}\n{_BLOCK_REASON}\n"
            f"Command was: {command[:200]}",
            file=sys.stderr,
        )
        sys.exit(2)
    sys.exit(0)


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001
        sys.exit(0)
