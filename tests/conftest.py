"""Shared pytest fixtures."""

from __future__ import annotations

from collections.abc import Generator
from pathlib import Path

import pytest


@pytest.fixture
def workflow_dir(tmp_path: Path) -> Generator[Path, None, None]:
    """Return an isolated `.workflow/`-equivalent directory."""
    d = tmp_path / "workflow"
    d.mkdir()
    return d
