"""Execution engine for the KR + US stock AI investment automation system.

This package implements the deterministic execution engine that drives
the agentic workflow defined in `prompt/workflow.md`.

Design principles (per `prompt/workflow-coding.md`):
    - Single-writer SOT discipline (state.yaml = Orchestrator only).
    - RLM (Recursive Language Model) pointer chain for cross-session memory.
    - Local execution only (no SaaS dependency in critical path).
    - English-internal, Korean user-facing (translated via @translator).
    - P1 hallucination prevention: deterministic logic in Python, creative
      work delegated to LLM only at well-defined boundaries.
"""

from __future__ import annotations

__version__ = "0.1.0"

__all__ = [
    "__version__",
]
