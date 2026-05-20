---
name: multi-judge
description: |
  LLM family-separated judging for BR-5/4 critical decisions. Three
  judges: Anthropic Claude Opus + Qwen3-32B local + Llama 3.1 70B local.
  Reports per-judge verdict + κ agreement. κ < 0.4 → auto BR downgrade.
paths: ["outputs/thesis-*.yaml", "outputs/orders-*.yaml"]
disable-model-invocation: false
---

# multi-judge skill

Anti-bias by family separation: never the same model family judging itself.

Outputs:
```yaml
judges:
  - {family: anthropic, verdict: APPROVE, confidence: 0.82}
  - {family: qwen, verdict: APPROVE, confidence: 0.71}
  - {family: llama, verdict: REJECT, confidence: 0.55}
kappa: 0.38           # below 0.4 → BR downgrade signal
consensus: SPLIT
```

See `R03-VQ-A6` and ADR-007 implications.
