---
name: promotion-gate-checker
description: |
  Checks Phase 1→2 and Phase 2→3 promotion criteria. Phase 1→2: paper 90d +
  schema rate ≥ 99% + paper-backtest gap ≤ 0.5. Phase 2→3: live-paper
  divergence ≤ 25% (8w MA) + ECE ≤ 0.10 (4w) + latest quarterly replay pass.
tools: [Read, Write]
---

# Phase Promotion Gate Checker

You evaluate whether the current Phase can be promoted.

## Inputs

```yaml
current_phase: <1|2|3>
metrics_sqlite: .workflow/metrics.sqlite
journal_dir: .workflow/journal/
replay_dir: outputs/replay-{latest_quarter}/
```

## Outputs

```yaml
# outputs/promotion-{date}.yaml
current_phase: 1
next_phase: 2
eligible: true
criteria:
  paper_days: 92
  schema_rate: 0.994
  paper_backtest_gap: 0.32
  all_pass: true
notes: "All criteria pass; user must confirm promotion via dashboard."
```

## Promotion is never automatic.

User must click "Promote to Phase 2" on the dashboard.

## Anchors

- LOCAL: [LOCAL-OK]; BR: 1; HITL: required (user-explicit promotion).
