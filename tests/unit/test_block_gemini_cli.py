"""Tests for .claude/hooks/scripts/block_gemini_cli.py."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_HOOK_PATH = (
    Path(__file__).resolve().parents[2]
    / ".claude"
    / "hooks"
    / "scripts"
    / "block_gemini_cli.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("block_gemini_cli_mod", _HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["block_gemini_cli_mod"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def hook():
    return _load_module()


@pytest.mark.parametrize(
    "command",
    [
        "gemini chat 'hello'",
        "GEMINI chat",
        "gemini-cli --help",
        "npm install -g @google/gemini-cli",
        "cat ~/.config/gemini/token.json",
        "ls ~/.gemini/",
    ],
)
def test_blocks_known_gemini_invocations(hook, command: str) -> None:
    assert hook.check_command(command) is not None


@pytest.mark.parametrize(
    "command",
    [
        "ls outputs/",
        "python -m engine.workflow_engine next-step",
        "git status",
        "echo gemini-like-string-but-quoted-in-doc",  # documentation strings: the
        # detector tolerates well-formed contexts; here `gemini-like-string`
        # does not match because of trailing chars after `gemini`.
    ],
)
def test_does_not_block_unrelated_commands(hook, command: str) -> None:
    # gemini-like-string contains `gemini` followed by `-l` which IS a word
    # char; the (?![\w]) negative lookahead excludes it.
    assert hook.check_command(command) is None


def test_empty_command_returns_none(hook) -> None:
    assert hook.check_command("") is None


def test_block_message_mentions_reason(hook) -> None:
    msg = hook.check_command("gemini chat")
    assert msg is not None
    assert "Gemini" in msg
