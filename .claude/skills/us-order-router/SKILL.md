---
name: us-order-router
description: |
  US order placement (Alpaca / IBKR). Alpaca uses native client_order_id;
  IBKR uses dedup SQLite. HITL required (3 absolutes).
paths: ["outputs/orders-us-*.yaml", "outputs/us-order-response-*.json"]
disable-model-invocation: true
---

# us-order-router skill

`disable-model-invocation: true`. Invoked only post-HITL.

Alpaca: `client_order_id = uuid4()` (native idempotency).
IBKR: dedup SQLite per the KR pattern + OCA group for stop-loss.
