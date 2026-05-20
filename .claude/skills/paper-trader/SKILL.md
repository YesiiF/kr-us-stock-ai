---
name: paper-trader
description: |
  Routes orders to broker paper accounts. Same logic as live order
  routers; output flagged `paper: true`. Mandatory during Phase 1.
paths: ["outputs/paper-order-response-*.json"]
disable-model-invocation: true
---

# paper-trader skill

`disable-model-invocation: true` — same posture as kr/us-order-router.
Even paper orders go through HITL because paper-HITL ↔ live-HITL
divergence is a Phase 1→2 promotion-gate concern. LLM never auto-invokes
this skill; the orchestrator calls it after `hitl/approved/{req_id}.json`
exists.

HITL still mandatory on 3 absolutes during paper — divergence between
paper-HITL and live-HITL behavior is itself a promotion-gate concern.
