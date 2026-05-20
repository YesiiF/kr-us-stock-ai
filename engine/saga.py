"""Saga compensation library.

Implements the Saga pattern for partial-recovery workflows: each forward
step is paired with a compensation callable. If any forward step raises,
the saga rolls back by invoking the compensations of completed steps in
reverse order.

Failure modes (per `R02-AT-A6` / ADR-008):
    - A compensation step itself failing is unrecoverable automatically.
      We raise `SagaCompensationError` and stop further compensation;
      the orchestrator must escalate to HITL.
    - Compensation is "best effort to undo"; for trading, slippage means
      perfect rollback is not always possible. Callers must record the
      actual outcome in `journal/`.

Example::

    saga = Saga()
    saga.add(
        name="place_order",
        forward=lambda: place_order(...),
        compensation=lambda: cancel_pending(...),
    )
    saga.add(
        name="update_position",
        forward=lambda: update_positions(...),
        compensation=lambda: rollback_positions(...),
    )
    saga.execute()  # raises original or compensation error
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

from engine._errors import EngineError, SagaCompensationError


@dataclass
class SagaStep:
    """One forward / compensation pair."""

    name: str
    forward: Callable[[], object]
    compensation: Callable[[], object]


@dataclass
class StepOutcome:
    """Per-step outcome after `Saga.execute`."""

    name: str
    status: str  # "completed" | "compensated" | "skipped" | "failed-forward"
    error: str | None = None
    compensation_error: str | None = None


@dataclass
class Saga:
    """A composable saga.

    Attributes:
        steps: Ordered list of (forward, compensation) pairs.
        outcomes: Populated by `execute`.
    """

    steps: list[SagaStep] = field(default_factory=list)
    outcomes: list[StepOutcome] = field(default_factory=list)

    def add(
        self,
        *,
        name: str,
        forward: Callable[[], object],
        compensation: Callable[[], object],
    ) -> Saga:
        """Append a step; returns self for chaining."""
        self.steps.append(
            SagaStep(name=name, forward=forward, compensation=compensation)
        )
        return self

    def execute(self) -> list[StepOutcome]:
        """Run forwards; on failure compensate in reverse.

        Returns:
            ``outcomes`` list. Each completed step has status ``"completed"``;
            any compensated step has status ``"compensated"``. The failing
            step itself has status ``"failed-forward"``. Steps not yet reached
            have status ``"skipped"``.

        Raises:
            EngineError: Re-raises the forward step's exception if forward
                failed and compensation completed cleanly. The original
                exception type is preserved as ``__cause__``.
            SagaCompensationError: If a compensation step itself failed.
                The list of partial outcomes is still recorded on ``self``.
        """
        self.outcomes = [
            StepOutcome(name=s.name, status="skipped") for s in self.steps
        ]

        completed_indices: list[int] = []
        forward_exception: Exception | None = None
        failed_index: int | None = None

        for idx, step in enumerate(self.steps):
            try:
                step.forward()
            except Exception as e:  # noqa: BLE001
                forward_exception = e
                failed_index = idx
                self.outcomes[idx] = StepOutcome(
                    name=step.name,
                    status="failed-forward",
                    error=f"{type(e).__name__}: {e}",
                )
                break
            self.outcomes[idx] = StepOutcome(name=step.name, status="completed")
            completed_indices.append(idx)

        if forward_exception is None:
            return self.outcomes

        # Failure: compensate in reverse for completed steps only.
        compensation_failures: list[tuple[int, Exception]] = []
        for idx in reversed(completed_indices):
            step = self.steps[idx]
            try:
                step.compensation()
                self.outcomes[idx] = StepOutcome(
                    name=step.name, status="compensated"
                )
            except Exception as ce:  # noqa: BLE001
                compensation_failures.append((idx, ce))
                self.outcomes[idx] = StepOutcome(
                    name=step.name,
                    status="completed",  # remains "did" the forward
                    compensation_error=f"{type(ce).__name__}: {ce}",
                )

        if compensation_failures:
            first_idx, first_err = compensation_failures[0]
            raise SagaCompensationError(
                f"Compensation failed for step '{self.steps[first_idx].name}': "
                f"{first_err}",
                context={
                    "failed_forward": self.steps[failed_index].name
                    if failed_index is not None
                    else None,
                    "compensation_failures": [
                        self.steps[i].name for i, _ in compensation_failures
                    ],
                },
            ) from first_err

        # Compensation clean; re-raise the forward error wrapped if needed.
        if isinstance(forward_exception, EngineError):
            raise forward_exception
        raise EngineError(
            f"Saga forward step '{self.steps[failed_index].name}' failed: "  # type: ignore[index]
            f"{forward_exception}",
            context={
                "failed_step": self.steps[failed_index].name  # type: ignore[index]
                if failed_index is not None
                else None,
            },
        ) from forward_exception
