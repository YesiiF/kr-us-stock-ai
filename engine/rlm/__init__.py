"""Recursive Language Model (RLM) pointer-chain memory.

Per workflow-coding.md §6 / ADR-005: cross-session continuity is provided
by append-only pointer files under `.workflow/rlm/pointers/` plus a
read-mostly index at `.workflow/rlm/index.sqlite`. A new session loads
the chain (max depth 10) on `SessionStart` rather than re-reading the
full transcript.
"""

from __future__ import annotations

from engine.rlm.recursive_loader import (
    Artifact,
    Pointer,
    RecursiveLoader,
)

__all__ = ["Artifact", "Pointer", "RecursiveLoader"]
