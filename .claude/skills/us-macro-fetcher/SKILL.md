---
name: us-macro-fetcher
description: |
  Fetches US macro indicators from FRED: 10y treasury, VIX, DXY,
  oil, gold, M2, CPI. Rate: 120 req/min (FRED free, key required).
paths: ["outputs/macro-*.parquet"]
disable-model-invocation: false
---

# us-macro-fetcher skill

Cache historical series locally; only request incremental updates.
