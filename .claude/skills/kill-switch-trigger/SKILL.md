---
name: kill-switch-trigger
description: |
  Programmatically arms / triggers the kill switch. ARMED is the normal
  state; TRIGGERED requires explicit user release. Triggers cancel-all,
  L3→L0, P0 alert to all 5 channels.
paths: [".workflow/state.yaml", ".workflow/journal/**"]
disable-model-invocation: true
---

# kill-switch-trigger skill

`disable-model-invocation: true` — TRIGGERED state is irreversible
without explicit user release; the LLM must never auto-invoke. Only the
orchestrator (via `kill-switch-monitor` agent) or an explicit user
`/killswitch` may flip the switch.

Triggers (any of):
- daily PnL ≤ -2%
- single-position unrealized ≤ -5% of position size
- ECE > 0.15 (4w MA)
- multi-judge κ < 0.4
- 3 consecutive user rejections
- all configured brokers in circuit OPEN
- explicit user kill (Telegram `/killswitch` or dashboard)

Release: user-only via dashboard or Telegram `/release-killswitch`.
