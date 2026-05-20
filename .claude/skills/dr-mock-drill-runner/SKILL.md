---
name: dr-mock-drill-runner
description: |
  Quarterly disaster-recovery mock drill. Measures actual RPO/RTO
  (targets 5m / 30m). 6 stages × 5m budget.
paths: ["outputs/dr-drill-*.yaml"]
disable-model-invocation: false
---

# dr-mock-drill-runner skill

See `.claude/agents/dr-mock-drill-runner.md` for the 6-stage sequence and
pass criteria.
