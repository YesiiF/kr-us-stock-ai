---
name: sot-writer
description: |
  Atomic file rename + journal append helper used by the orchestrator
  whenever it must mutate SOT files. Wraps engine.state_manager and
  engine.journal so callers do not reach below the engine boundary.
paths: [".workflow/**"]
disable-model-invocation: false
---

# sot-writer skill

Provides:
- `state_transition(to_state, ...)` (via engine.state_manager.StateManager)
- `journal_append(event_dict)` (via engine.journal.Journal)
- Atomic temp-file + os.replace pattern reusable by sub-skills.

Constraints:
- Only the orchestrator should invoke `state_transition`.
- Journal append uses `O_APPEND` + in-process RLock; cross-process callers
  on Windows must serialize externally.
- Lines > 4096 bytes are rejected to preserve append-atomicity.

See ADR-008 for lock hierarchy.
