"""Tests for .claude/hooks/scripts/kis_dedup_check.py."""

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
    / "kis_dedup_check.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("kis_dedup_check_mod", _HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["kis_dedup_check_mod"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def hook():
    return _load_module()


@pytest.mark.parametrize(
    "text",
    [
        "Traceback ... InFlightUnknownError: dedup_key=abc123def4567890",
        "raised InFlightUnknown",
        "dedup_key=abcdef1234567890 ... response=NULL",
        "DEDUP_KEY=abcdef1234567890 response=null",
    ],
)
def test_detects_in_output(hook, text: str) -> None:
    assert hook.detect_in_output(text) is True


@pytest.mark.parametrize(
    "text",
    [
        "All orders placed successfully",
        "",
        "schema validated",
        "no errors",
    ],
)
def test_does_not_detect_clean_output(hook, text: str) -> None:
    assert hook.detect_in_output(text) is False
