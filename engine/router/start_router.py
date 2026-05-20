"""StartRouter — turns a natural-language command into a routing decision.

Decision tree::

    1. recognizer.recognize(command) -> Intent
    2. if intent.verb == INFRASTRUCTURE: raise InfrastructureModeRequestedError
    3. if intent.mode is not None: dispatch that ProductMode
    4. else: return onboarding screen (Onboarding.default())

The router DOES NOT spawn the orchestrator subprocess. It writes a
trigger file under `.workflow/triggers/` (atomic temp+rename) which the
L1 daemon picks up — this preserves the daemon's role as the single
spawn point (ADR-009 file-trigger daemon).

For unit-testability the trigger emission is delegated to a callable so
tests can inject a stub.
"""

from __future__ import annotations

import json
import os
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from engine._errors import EngineError
from engine.router.intent_recognizer import Intent, IntentRecognizer, IntentVerb
from engine.router.onboarding import Onboarding
from engine.router.product_modes import (
    PRODUCT_MODE_REGISTRY,
    ProductMode,
    ProductModeSpec,
    spec_for,
)


class RouteAction(StrEnum):
    """What the router decided to do for the given command."""

    DISPATCH = "dispatch"          # ProductMode resolved → trigger emitted
    ONBOARDING = "onboarding"      # show the onboarding screen
    NEEDS_CONFIRMATION = "needs-confirmation"  # destructive mode — extra gate
    REFUSED_INFRASTRUCTURE = "refused-infrastructure"


@dataclass(frozen=True)
class RouteResult:
    """Outcome of a single `route` call."""

    action: RouteAction
    intent: Intent
    mode: ProductMode | None = None
    mode_spec: ProductModeSpec | None = None
    trigger_path: Path | None = None
    onboarding: Onboarding | None = None
    message_ko: str = ""


class InfrastructureModeRequestedError(EngineError):
    """Raised when the user's command requests a rebuild of infrastructure.

    By design, /start has NO route to infrastructure rebuild. The error
    surfaces this clearly so callers can show an explanation.
    """


TriggerEmitter = Callable[[Path, ProductModeSpec], Path]
"""Function that writes the trigger file and returns its path."""


def default_trigger_emitter(triggers_dir: Path, spec: ProductModeSpec) -> Path:
    """Write `.workflow/triggers/{ts}-{skill}-{uuid}.json` atomically."""
    triggers_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y-%m-%dT%H-%M-%S")
    safe = spec.trigger_skill.replace("/", "_").lstrip("_")
    name = f"{ts}-{safe}-{uuid.uuid4().hex[:8]}.json"
    path = triggers_dir / name
    body = {
        "skill": spec.trigger_skill,
        "product_mode": spec.mode.value,
        "requested_at": time.time(),
        "requested_by": "/start",
        "session_id": uuid.uuid4().hex,
    }
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(body, ensure_ascii=False, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)
    return path


class StartRouter:
    """Resolve a natural-language /start command to a routing decision.

    Args:
        project_root: Project root containing `.workflow/`.
        recognizer: Optional injected recognizer (testing).
        trigger_emitter: Optional injected emitter (testing).
    """

    def __init__(
        self,
        project_root: Path,
        *,
        recognizer: IntentRecognizer | None = None,
        trigger_emitter: TriggerEmitter | None = None,
    ) -> None:
        self.project_root = project_root
        self.triggers_dir = project_root / ".workflow" / "triggers"
        self._recognizer = recognizer or IntentRecognizer()
        self._emit = trigger_emitter or default_trigger_emitter

    def route(
        self,
        command: str,
        *,
        confirmed: bool = False,
    ) -> RouteResult:
        """Route a single natural-language command.

        Args:
            command: Raw user input.
            confirmed: True if the user has already passed the
                ``needs-confirmation`` gate on a previous call for the
                same intent. Required for modes with
                ``confirmation_required=True``.

        Returns:
            A RouteResult describing the next step.

        Raises:
            InfrastructureModeRequestedError: If the user asked for
                infrastructure rebuild. Callers must show the safe message
                and not attempt to fulfill the request.
        """
        intent = self._recognizer.recognize(command)

        if intent.verb is IntentVerb.INFRASTRUCTURE:
            msg = (
                "Infrastructure 재빌드는 /start 의 모드가 아닙니다. "
                "(개발자 의도라면 prompts/03_workflow_coding/ 시퀀스를 직접 실행하세요.)"
            )
            raise InfrastructureModeRequestedError(
                msg,
                context={"command": command, "normalized": intent.normalized},
            )

        if intent.mode is None:
            return RouteResult(
                action=RouteAction.ONBOARDING,
                intent=intent,
                onboarding=Onboarding.default(),
                message_ko=(
                    "어떤 작업을 시작할지 명확하지 않아 안내 화면을 표시합니다. "
                    "아래 모드 중 하나를 선택하거나 더 구체적으로 입력해 주세요."
                ),
            )

        spec = spec_for(intent.mode)

        if spec.confirmation_required and not confirmed:
            return RouteResult(
                action=RouteAction.NEEDS_CONFIRMATION,
                intent=intent,
                mode=intent.mode,
                mode_spec=spec,
                message_ko=(
                    f"`{spec.label_ko}` 은 영향이 큰 모드입니다. "
                    "동일 명령을 confirmed=True 로 한 번 더 호출하거나, "
                    "대시보드에서 명시 승인 후 진행하세요."
                ),
            )

        trigger_path = self._emit(self.triggers_dir, spec)
        return RouteResult(
            action=RouteAction.DISPATCH,
            intent=intent,
            mode=intent.mode,
            mode_spec=spec,
            trigger_path=trigger_path,
            message_ko=(
                f"`{spec.label_ko}` 트리거 발급됨: `{trigger_path.name}` "
                "(L1 daemon 이 1초 polling 으로 픽업)."
            ),
        )

    @staticmethod
    def list_product_modes() -> tuple[ProductMode, ...]:
        """Static helper — exact set of modes the router may resolve to.

        Useful for tests that want to assert the set has no infrastructure
        leakage.
        """
        return tuple(spec.mode for spec in PRODUCT_MODE_REGISTRY)
