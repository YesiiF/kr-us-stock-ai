"""Tests for .claude/hooks/scripts/block_api_key_envvars.py."""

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
    / "block_api_key_envvars.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("block_api_key_envvars_mod", _HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["block_api_key_envvars_mod"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def hook():
    return _load_module()


@pytest.mark.parametrize(
    "command",
    [
        "export OPENAI_API_KEY=sk-abc",
        "export GEMINI_API_KEY=AIza...",
        "export GOOGLE_API_KEY=...",
        "export ANTHROPIC_API_KEY=sk-ant-...",
        "OPENAI_API_KEY=sk-xyz python run.py",
        "$env:GEMINI_API_KEY = 'AIza-...'",
        "setx ANTHROPIC_API_KEY sk-ant-...",
    ],
)
def test_blocks_known_envvar_patterns(hook, command: str) -> None:
    assert hook.check_command(command) is not None


@pytest.mark.parametrize(
    "command",
    [
        "ls",
        "python -m engine.workflow_engine next-step",
        "echo 'OPENAI_API_KEY mentioned in docs'",
        "cat README.md",
    ],
)
def test_does_not_block_unrelated_commands(hook, command: str) -> None:
    # `echo '...'` contains the string but not a real assignment pattern.
    # Our regex requires `=` after the var name.
    assert hook.check_command(command) is None


def test_empty_command_returns_none(hook) -> None:
    assert hook.check_command("") is None


def test_blocks_all_target_envvars(hook) -> None:
    targets = [
        "OPENAI_API_KEY",
        "GEMINI_API_KEY",
        "GOOGLE_API_KEY",
        "GOOGLE_AI_API_KEY",
        "ANTHROPIC_API_KEY",
        "AZURE_OPENAI_API_KEY",
        "CLAUDE_API_KEY",
    ]
    for var in targets:
        assert hook.check_command(f"export {var}=foo") is not None
