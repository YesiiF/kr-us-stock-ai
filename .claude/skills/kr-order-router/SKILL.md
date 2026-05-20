---
name: kr-order-router
description: |
  KR order placement (KIS / Kiwoom / LS) via stdio MCP wrapper. HITL
  required (3 absolutes). KIS dedup mandatory. Knight Capital avoidance.
paths: ["outputs/orders-kr-*.yaml", "outputs/kr-order-response-*.json"]
disable-model-invocation: true
---

# kr-order-router skill

`disable-model-invocation: true`: this skill is invoked only by the
orchestrator after `hitl/approved/{req_id}.json` exists.

Sequence: dedup_check → place_order → save_response → journal_append.

See `.claude/agents/kr-order-router.md` for the agent's invariants and
the Knight Capital protocol.
