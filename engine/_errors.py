"""Custom exceptions for the execution engine.

Hierarchy::

    EngineError                          (base)
        SOTViolationError                (SOT invariant breach)
            ConcurrentWriteError         (lock acquisition failure / race)
            StateTransitionForbiddenError (transitions.yaml violation)
        DedupError                       (idempotency layer)
            InFlightUnknownError         (NULL cached response -> HITL escalation)
        JournalError                     (append-only journal)
        HITLError                        (human-in-the-loop)
        SagaCompensationError            (rollback failure)

Each error includes structured context for logging and `journal/` recording.
"""

from __future__ import annotations

from typing import Any


class EngineError(Exception):
    """Base class for all engine errors.

    Attributes:
        context: Structured context for logging / journal.
    """

    def __init__(self, message: str, *, context: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.context: dict[str, Any] = context or {}

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.args[0]!r}, context={self.context!r})"


class SOTViolationError(EngineError):
    """Raised when a Source-of-Truth invariant is breached.

    Examples:
        - Non-orchestrator process attempting to write `state.yaml`.
        - State transition not present in `transitions.yaml`.
        - Lock acquisition timeout indicating two writers contend.
    """


class ConcurrentWriteError(SOTViolationError):
    """Raised when lock acquisition times out (two writers contend)."""


class StateTransitionForbiddenError(SOTViolationError):
    """Raised when a transition is not present in transitions.yaml.

    Attributes:
        from_state: Source state.
        to_state: Target state.
    """

    def __init__(
        self,
        from_state: str,
        to_state: str,
        *,
        allowed: list[str] | None = None,
    ) -> None:
        super().__init__(
            f"Forbidden transition {from_state} -> {to_state}",
            context={"from": from_state, "to": to_state, "allowed": allowed or []},
        )
        self.from_state = from_state
        self.to_state = to_state


class DedupError(EngineError):
    """Raised by the dedup layer for non-trivial cases."""


class InFlightUnknownError(DedupError):
    """Raised when a dedup row exists but cached response is NULL.

    This is the Knight-Capital avoidance case: the broker call was attempted
    but the process died before recording the response. Automatic retry is
    forbidden; the situation must be escalated to HITL.

    Attributes:
        dedup_key: The 16-character deterministic key.
        broker: Broker identifier (kis / alpaca / ibkr / kiwoom / ls).
    """

    def __init__(self, dedup_key: str, broker: str) -> None:
        super().__init__(
            f"In-flight unknown for {broker}: dedup_key={dedup_key}",
            context={"dedup_key": dedup_key, "broker": broker},
        )
        self.dedup_key = dedup_key
        self.broker = broker


class JournalError(EngineError):
    """Raised when journal append fails (filesystem / serialization)."""


class HITLError(EngineError):
    """Raised when HITL resolution encounters a fatal issue."""


class SagaCompensationError(EngineError):
    """Raised when a compensation step itself fails during rollback.

    This is unrecoverable automatically; HITL escalation mandatory.
    """
