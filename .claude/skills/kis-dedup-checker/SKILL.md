---
name: kis-dedup-checker
description: |
  Wraps engine.dedup_manager.DedupManager with the 5-second window
  protocol. Mandatory in front of every KIS / Kiwoom / LS broker call
  (Alpaca's native client_order_id covers idempotency natively).
paths: [".workflow/dedup.sqlite"]
disable-model-invocation: false
---

# kis-dedup-checker skill

Deterministic key: `sha256(broker|workflow_id|task_id|attempt)[:16]`.

Outcomes:
- `(is_new=True, cached=None)` → caller proceeds; must `save_response` on
  success.
- `(is_new=False, cached=<dict>)` → idempotent retry; return cached.
- raises `InFlightUnknownError` → process died with NULL response;
  **HITL escalation only, never auto-retry** (Knight Capital 2012).

See ADR-002.
