"""L1 Daemon layer — 24/7 background processes.

Daemons:
    trigger_watcher: Polls `.workflow/triggers/` (1s); for each trigger,
        spawns the orchestrator subprocess and moves the trigger to
        `processed/`. Decouples dashboard process lifetime from
        orchestrator runs.
    health_monitor: Periodically pings configured components; on failure,
        attempts auto-restart + emits a P0 alert via the journal.
"""

from __future__ import annotations

from engine.daemon.health_monitor import (
    ComponentHealth,
    ComponentStatus,
    HealthMonitor,
)
from engine.daemon.trigger_watcher import (
    Trigger,
    TriggerWatcher,
)

__all__ = [
    "ComponentHealth",
    "ComponentStatus",
    "HealthMonitor",
    "Trigger",
    "TriggerWatcher",
]
