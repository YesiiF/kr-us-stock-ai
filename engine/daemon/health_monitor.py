"""L1 daemon — component heartbeat + auto-restart.

Per workflow.md §7.5: every 5 minutes, the heartbeat pings each
component (daemon itself, dashboard process, MCP supervisor, Telegram
bot). On failure, the monitor attempts an auto-restart (delegated to a
restart callback) and emits a P1 alert via the journal.

Reachability checks are pluggable — the constructor takes a mapping of
component name → `Probe` callable. A probe returns True / False; True
means the component is alive, False means it should be restarted.

The monitor itself is **read-only on SOT** except for journal appends.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from engine.journal import Journal


class ComponentStatus(StrEnum):
    """Health state for one component."""

    GREEN = "green"
    YELLOW = "yellow"  # restart attempted, recovered
    RED = "red"        # restart attempted, still down


@dataclass(frozen=True)
class ComponentHealth:
    """Outcome of one probe cycle."""

    name: str
    status: ComponentStatus
    last_probe_ok: bool
    restart_attempted: bool
    timestamp: float


Probe = Callable[[], bool]
"""Returns True if the component is alive, False otherwise."""

RestartFn = Callable[[str], bool]
"""Attempts to restart `name`; returns True on success."""


@dataclass
class HealthMonitor:
    """Heartbeat + auto-restart for L1 components.

    Args:
        project_root: For journal path resolution.
        probes: Mapping of component name → probe callable.
        restart: Callable invoked on probe failure. Returns True on success.
        interval_seconds: Probe cadence (default 300s = 5 min).
    """

    project_root: Path
    probes: Mapping[str, Probe]
    restart: RestartFn
    interval_seconds: float = 300.0
    _journal: Journal | None = field(default=None, init=False, repr=False)
    _stopped: bool = field(default=False, init=False, repr=False)

    def __post_init__(self) -> None:
        self._journal = Journal(self.project_root / ".workflow" / "journal")

    # ----------------------------------------------------------------- Public

    def probe_once(self) -> list[ComponentHealth]:
        """Run all probes; restart on failure; return per-component health."""
        results: list[ComponentHealth] = []
        now = time.time()
        for name, probe in self.probes.items():
            ok = self._safe_probe(probe)
            if ok:
                self._emit("component_healthy", name)
                results.append(
                    ComponentHealth(
                        name=name,
                        status=ComponentStatus.GREEN,
                        last_probe_ok=True,
                        restart_attempted=False,
                        timestamp=now,
                    )
                )
                continue

            self._emit("component_down", name)
            recovered = self._safe_restart(name)
            status = (
                ComponentStatus.YELLOW if recovered else ComponentStatus.RED
            )
            self._emit(
                "component_restart_attempted",
                name,
                extra={"recovered": recovered},
            )
            results.append(
                ComponentHealth(
                    name=name,
                    status=status,
                    last_probe_ok=False,
                    restart_attempted=True,
                    timestamp=now,
                )
            )
        return results

    def stop(self) -> None:
        self._stopped = True

    def run_forever(self) -> None:  # pragma: no cover (real-process loop)
        while not self._stopped:
            self.probe_once()
            time.sleep(self.interval_seconds)

    # ----------------------------------------------------------------- Helpers

    def _safe_probe(self, probe: Probe) -> bool:
        try:
            return bool(probe())
        except Exception:  # noqa: BLE001
            return False

    def _safe_restart(self, name: str) -> bool:
        try:
            return bool(self.restart(name))
        except Exception:  # noqa: BLE001
            return False

    def _emit(
        self,
        event: str,
        name: str,
        *,
        extra: dict[str, object] | None = None,
    ) -> None:
        assert self._journal is not None
        payload: dict[str, object] = {"event": event, "component": name}
        if extra:
            payload.update(extra)
        self._journal.append(payload)
