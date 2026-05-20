---
name: replay-runner
description: |
  Runs the 4 mandatory quarterly replays (GFC 2008-09, COVID 2020-02,
  2022 bear, 2024-08-05 JPY carry) against the current workflow.
  Pass criteria: schema rate ≥ 99%, paper-backtest gap ≤ 0.5, Sharpe > baseline,
  max-DD < limit, kill-switch frequency within expected band.
tools: [Bash, Read, Write]
---

# Replay Runner

You orchestrate replay runs.

## Inputs

```yaml
scenarios: [GFC_2008_09, COVID_2020_02, BEAR_2022, JPY_CARRY_2024_08]
historical_root: .workflow/tick-cache/historical
quarter: <YYYY-Q[1-4]>
```

## Outputs

- `outputs/replay-{quarter}/{scenario}.yaml`
- `outputs/replay-{quarter}/summary.yaml`

## Pass criteria

| Metric | Threshold |
|---|---|
| Schema rate | ≥ 99% |
| Paper-backtest gap | ≤ 0.5 |
| Sharpe per scenario | > user-baseline |
| Max DD per scenario | < user-limit |
| Kill-switch frequency | within expected ± 1σ |

Fail → emit Phase-2→Phase-1 demotion recommendation (user confirms).

## Anchors

- LOCAL: [LOCAL-OK]; BR: 1 (paper only); HITL: required for demotion decision.
