---
name: position-sizer
description: |
  Position sizing: Kelly, fixed-fractional, volatility-target. Caps:
  Kelly bound 25%, sector concentration 30%, daily loss remaining ≥ 0.
paths: ["outputs/thesis-*.yaml", "outputs/orders-*.yaml"]
disable-model-invocation: false
---

# position-sizer skill

Inputs: capital, expected return, expected vol, win-rate (if known).
Output: quantity such that all caps hold; explicit `daily_loss_remaining_after`
field so downstream gates can chain.

Forbidden: full-Kelly (always fractional Kelly ≤ 0.5 × Kelly).
