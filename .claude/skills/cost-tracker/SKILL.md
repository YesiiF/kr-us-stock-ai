---
name: cost-tracker
description: |
  Daily aggregator for LLM cost (Anthropic + Codex + amortized local HW)
  + broker fees + data-API subscriptions. Triggers Opus→Sonnet→Haiku
  downgrade on monthly-cap breach.
paths: ["outputs/cost-*.yaml", ".workflow/metrics.sqlite"]
disable-model-invocation: false
---

# cost-tracker skill

Aggregation cycle: per-task, per-day, per-month.

Caps (user-configurable, defaults):
- LLM monthly: $200.
- Data-API monthly: $51 (FMP Starter + Polygon Free).

On breach: emit downgrade signal + P1 alert + journal note. The router
layer reads the signal and downgrades. This skill does not change LLM
selection directly.
