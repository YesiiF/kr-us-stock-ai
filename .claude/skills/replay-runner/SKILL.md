---
name: replay-runner
description: |
  Quarterly 4-scenario replay (GFC 2008-09, COVID 2020-02, 2022 bear,
  2024-08-05 JPY carry). Pass criteria: schema rate ≥ 99%, paper-backtest
  gap ≤ 0.5, Sharpe > baseline, max-DD < limit, kill-switch frequency
  within 1σ of expected.
paths: ["outputs/replay-*/**", ".workflow/tick-cache/historical/**"]
disable-model-invocation: false
---

# replay-runner skill

Orchestrates per-scenario replay against historical data, parameter-frozen
to the current workflow.md. Failure → Phase demotion recommendation
(user-confirms).

See ADR-007.
