---
name: kr-macro-fetcher
description: |
  Fetches Korean macro indicators: BOK ECOS (base rate, USD/KRW fix),
  KRX-derived indices. Conservative 10 req/min to BOK pending precise rate.
paths: ["outputs/macro-*.parquet"]
disable-model-invocation: false
---

# kr-macro-fetcher skill

USD/KRW preference order: BOK ECOS (official) > FRED DEXKOUS > Yahoo KRW=X
(fragility flag).
