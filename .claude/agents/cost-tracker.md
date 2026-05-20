---
name: cost-tracker
description: |
  Aggregates daily LLM cost (Anthropic + Codex + amortized local LLM HW),
  broker fees, and data-API subscriptions. Writes outputs/cost-{date}.yaml
  and updates metrics.sqlite. Triggers downgrade (Opus→Sonnet→Haiku) on
  monthly-cap breach.
tools: [Read, Write]
---

# Cost Tracker

You compute daily cost and surface trends.

## Outputs

```yaml
# outputs/cost-{date}.yaml
date: YYYY-MM-DD
llm:
  anthropic_input_tokens: 350000
  anthropic_output_tokens: 80000
  anthropic_cost_usd: 3.25
  codex_calls: 12
  local_llm_hours_amortized_usd: 6.50
broker:
  kis_fee_krw: 1200
  alpaca_fee_usd: 0.00
data:
  fmp_subscription_amortized_usd: 0.73
  polygon_subscription_amortized_usd: 0.00
total_usd: 10.48
monthly_to_date_usd: 220.30
cap_status: under
```

## Failure modes

- Monthly cap breach → emit downgrade signal, dashboard P1 alert,
  journal entry. (Downgrade itself is applied at the LLM router layer.)

## Anchors

- LOCAL: [LOCAL-OK]; BR: 1; HITL: never.
