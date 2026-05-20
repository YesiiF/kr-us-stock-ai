"""L1 daemon — `.workflow/triggers/` poller + orchestrator spawn.

Per ADR-009 (D3-α file-trigger daemon): the dashboard writes
`.workflow/triggers/{ts}-{skill}.json` atomically; this daemon polls
the directory (default 1s), parses the trigger, and spawns the
orchestrator subprocess via `python -m engine.workflow_engine` (the
orchestrator decides the actual subagent invocation).

After successful spawn, the trigger file is moved into
`.workflow/triggers/processed/` so the same trigger is never picked up
twice. On parse failure, it goes to `.workflow/triggers/dlq/`.

This module exposes a `TriggerWatcher` class with both a single-shot
`scan_once` (testable) and a `run_forever` loop (for the daemon process).
"""

from __future__ import annotations

import contextlib
import json
import os
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from engine._errors import EngineError
from engine.journal import Journal


@dataclass(frozen=True)
class Trigger:
    """Parsed contents of a trigger file."""

    path: Path
    skill: str
    requested_at: float
    requested_by: str
    session_id: str
    extra: dict[str, object]


def _atomic_move(src: Path, dst_dir: Path) -> Path:
    dst_dir.mkdir(parents=True, exist_ok=True)
    dst = dst_dir / src.name
    os.replace(src, dst)
    return dst


def parse_trigger(path: Path) -> Trigger:
    """Parse a trigger JSON file. Raises EngineError on malformed input."""
    if not path.exists():
        raise EngineError(
            f"trigger file vanished: {path}",
            context={"path": str(path)},
        )
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        raise EngineError(
            f"trigger file not JSON: {path} — {e}",
            context={"path": str(path)},
        ) from e

    if not isinstance(raw, dict):
        raise EngineError(
            f"trigger root must be a mapping: {path}",
            context={"path": str(path)},
        )

    skill = raw.get("skill")
    if not isinstance(skill, str) or not skill.strip():
        raise EngineError(
            f"trigger missing 'skill': {path}",
            context={"path": str(path)},
        )

    return Trigger(
        path=path,
        skill=skill,
        requested_at=float(raw.get("requested_at", time.time())),
        requested_by=str(raw.get("requested_by", "unknown")),
        session_id=str(raw.get("session_id", "")),
        extra={
            k: v
            for k, v in raw.items()
            if k not in ("skill", "requested_at", "requested_by", "session_id")
        },
    )


Spawner = Callable[[Trigger], int]
"""Callable that spawns the orchestrator for a trigger and returns its exit code.

In production: builds `python -m engine.workflow_engine ...` argv list +
`subprocess.run`. In tests: a stub callable.
"""


class TriggerWatcher:
    """Polls `.workflow/triggers/` and dispatches each trigger to a spawner.

    Args:
        project_root: Project root containing `.workflow/`.
        spawner: Callable that handles each trigger. Tests pass a stub;
            production uses `default_spawner`.
        poll_interval_seconds: Polling cadence.
    """

    def __init__(
        self,
        project_root: Path,
        *,
        spawner: Spawner,
        poll_interval_seconds: float = 1.0,
    ) -> None:
        self.project_root = project_root
        self.triggers_dir = project_root / ".workflow" / "triggers"
        self.processed_dir = self.triggers_dir / "processed"
        self.dlq_dir = self.triggers_dir / "dlq"
        self.triggers_dir.mkdir(parents=True, exist_ok=True)
        self.poll_interval_seconds = poll_interval_seconds
        self._spawner = spawner
        self._journal = Journal(project_root / ".workflow" / "journal")
        self._stopped = False

    def scan_once(self) -> list[Trigger]:
        """One polling pass. Returns triggers picked up this scan."""
        picked: list[Trigger] = []
        for path in sorted(self.triggers_dir.glob("*.json")):
            # Skip files still being written: writers must use temp+rename,
            # so a *.json.tmp is never visible. Files starting with `.` are
            # treated as hidden.
            if path.name.startswith("."):
                continue
            try:
                trigger = parse_trigger(path)
            except EngineError as e:
                self._journal.append({
                    "event": "trigger_parse_failed",
                    "path": str(path),
                    "error": str(e),
                })
                with contextlib.suppress(OSError):
                    _atomic_move(path, self.dlq_dir)
                continue
            try:
                rc = self._spawner(trigger)
            except Exception as e:  # noqa: BLE001
                self._journal.append({
                    "event": "trigger_spawn_failed",
                    "skill": trigger.skill,
                    "session_id": trigger.session_id,
                    "error": f"{type(e).__name__}: {e}",
                })
                with contextlib.suppress(OSError):
                    _atomic_move(path, self.dlq_dir)
                continue

            self._journal.append({
                "event": "trigger_spawned",
                "skill": trigger.skill,
                "session_id": trigger.session_id,
                "exit_code": rc,
                "requested_by": trigger.requested_by,
            })
            try:
                _atomic_move(path, self.processed_dir)
            except OSError as e:
                # If we can't move, the next scan will pick it up again
                # which is wrong. Surface as a journal warning.
                self._journal.append({
                    "event": "trigger_post_move_failed",
                    "skill": trigger.skill,
                    "session_id": trigger.session_id,
                    "error": f"{type(e).__name__}: {e}",
                })
            picked.append(trigger)
        return picked

    def stop(self) -> None:
        self._stopped = True

    def run_forever(self) -> None:  # pragma: no cover (real-process loop)
        while not self._stopped:
            self.scan_once()
            time.sleep(self.poll_interval_seconds)
