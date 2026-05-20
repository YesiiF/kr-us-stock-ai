---
name: start
description: |
  Natural-language `/start` router. Resolves Korean or English start-style
  commands into one of 10 product modes (dashboard, paper-trade-start,
  live-promote, replay-quarterly, cost-report, paper-vs-live-divergence,
  secret-rotate, dr-mock-drill, kill-switch-test, current-state).

  Under-specified intents fall through to an onboarding screen. Infrastructure
  rebuild requests are refused by construction — the router has no path to
  them.
tools: [Read, Write, Bash]
---

# /start

> Natural-language entry point. Single command, many intents.

## Usage

Type any of:

- `시작하자` / `시작` / `start` / `begin` — Goes to **Onboarding screen** (verb only, no subject).
- `페이퍼 트레이딩 시작` / `start paper` — Dispatches `PAPER_TRADE_START`.
- `라이브 승급` / `promote to live` — Dispatches `LIVE_PROMOTE` (confirmation required).
- `상태` / `status` / `current state` — Dispatches `CURRENT_STATE`.
- `대시보드` / `dashboard` — Dispatches `DASHBOARD` (opens Streamlit).
- `리플레이` / `replay` — Dispatches `REPLAY_QUARTERLY`.
- `비용 보고` / `cost report` — Dispatches `COST_REPORT`.
- `드릴` / `dr drill` — Dispatches `DR_MOCK_DRILL`.
- `킬스위치 모의` / `kill switch test` — Dispatches `KILL_SWITCH_TEST` (confirmation required).
- `시크릿 회전` / `secret rotate` — Dispatches `SECRET_ROTATE` (confirmation required).

## Architecture

Implemented in `engine/router/`:

1. `intent_recognizer.py` — Deterministic, rule-based semantic recognizer.
   Verb classes (START / STATUS / STOP / SHOW / INFRASTRUCTURE) ×
   subject aliases (from `ProductModeSpec.aliases_{ko,en}`).
2. `product_modes.py` — `ProductMode` enum (10 entries) + `PRODUCT_MODE_REGISTRY`.
   **Infrastructure-rebuild modes are NOT defined in this module** —
   structural separation, not filtered hiding.
3. `onboarding.py` — Onboarding screen (the user-friendly fallback).
4. `start_router.py` — Composes the above; on dispatch, emits a trigger
   file under `.workflow/triggers/` (atomic temp+rename). The L1 daemon
   picks it up within 1 second.

## Invariants (anchor)

- **No path to infrastructure rebuild**: `IntentVerb.INFRASTRUCTURE`
  triggers `InfrastructureModeRequestedError`; the router has no code
  path that would resolve to such a mode.
- **HITL 3 absolutes preserved**: dispatch only writes a trigger; the
  actual order routing (kr/us-order-router) still enforces HITL at
  V5 in the orchestrator.
- **Localhost-only side effects**: trigger files live under
  `.workflow/triggers/`; the router never touches network resources.

## Examples

```python
from engine.router import StartRouter
from pathlib import Path

router = StartRouter(Path("."))
result = router.route("페이퍼 트레이딩 시작")
print(result.action)         # RouteAction.DISPATCH
print(result.mode)           # ProductMode.PAPER_TRADE_START
print(result.trigger_path)   # .workflow/triggers/2026-…-_04-paper-trade-start-….json
```

```python
result = router.route("시작하자")
print(result.action)         # RouteAction.ONBOARDING
print(len(result.onboarding.options))  # 10
```

```python
result = router.route("재빌드해줘")
# raises InfrastructureModeRequestedError with a safe message in Korean.
```

## See also

- ADR-009 (file-trigger daemon).
- `prompt/workflow.md §11` (HITL 5-channel).
- `engine/daemon/trigger_watcher.py` (consumer of the emitted trigger).
