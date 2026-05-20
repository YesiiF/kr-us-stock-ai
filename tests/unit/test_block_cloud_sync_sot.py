"""Tests for .claude/hooks/scripts/block_cloud_sync_sot.py."""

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
    / "block_cloud_sync_sot.py"
)


def _load_module():
    spec = importlib.util.spec_from_file_location("block_cloud_sync_sot_mod", _HOOK_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["block_cloud_sync_sot_mod"] = module
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def hook():
    return _load_module()


@pytest.mark.parametrize(
    "path",
    [
        r"C:\Users\foo\OneDrive\project\.workflow\state.yaml",
        r"C:\Users\foo\OneDrive - Acme\project\.workflow\dedup.sqlite",
        r"/Users/foo/Library/Mobile Documents/com~apple~CloudDocs/project/.workflow/state.yaml",
        r"/Users/foo/iCloud Drive/project/.workflow/journal/2026-05-19.jsonl",
        r"C:\Users\foo\Dropbox\project\.workflow\transitions.yaml",
        r"/home/foo/Dropbox/project/.workflow/metrics.sqlite",
        r"/home/foo/Google Drive/project/.workflow/state.yaml",
    ],
)
def test_blocks_sot_paths_inside_cloud_sync(hook, path: str) -> None:
    assert hook.check_path(path) is not None


@pytest.mark.parametrize(
    "path",
    [
        r"D:\project\.workflow\state.yaml",                # local disk, ok
        r"/home/foo/project/.workflow/state.yaml",         # local Linux, ok
        r"C:\Users\foo\Documents\notes.md",                # not SOT
        r"C:\Users\foo\OneDrive\photos\image.png",         # cloud sync but not SOT
        r"D:\project\outputs\order.yaml",                  # outputs are not SOT files
        "",                                                # empty
    ],
)
def test_does_not_block_unrelated_paths(hook, path: str) -> None:
    assert hook.check_path(path) is None


def test_detects_wal_sidecar(hook) -> None:
    p = r"C:\Users\foo\OneDrive\project\.workflow\dedup.sqlite-wal"
    assert hook.check_path(p) is not None


def test_detects_rlm_pointer_files(hook) -> None:
    p = r"C:\Users\foo\OneDrive\project\.workflow\rlm\pointers\sess1.yaml"
    assert hook.check_path(p) is not None
