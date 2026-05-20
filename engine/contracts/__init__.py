"""Contract loaders and verification data models.

A *contract* specifies how a task's output is verified across the V0-V5
layers (lint / schema / rule / smoke / LLM judge / HITL). Contracts live
under `contracts/{task_id}.contract.yaml` and are loaded by
`engine.run_verification`.
"""

from __future__ import annotations

from engine.contracts.loader import (
    Contract,
    ContractLoader,
    HitlSpec,
    JudgeSpec,
    LintSpec,
    RuleSpec,
    SchemaSpec,
    SmokeSpec,
    VerificationSpec,
)

__all__ = [
    "Contract",
    "ContractLoader",
    "HitlSpec",
    "JudgeSpec",
    "LintSpec",
    "RuleSpec",
    "SchemaSpec",
    "SmokeSpec",
    "VerificationSpec",
]
