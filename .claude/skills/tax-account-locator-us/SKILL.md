---
name: tax-account-locator-us
description: |
  Routes a US trade for tax categorization: qualified dividend eligibility,
  REIT/BDC handling, W-8BEN treaty considerations. Deferred-dependent on
  round-05 tax review.
paths: ["outputs/orders-us-*.yaml"]
disable-model-invocation: false
---

# tax-account-locator-us skill

**Phase 2 stub**: tags orders with `tax_category` only; no routing yet.

When activated, will:
- Flag REITs / BDCs for higher ordinary-income withholding.
- Tag qualified-dividend eligible holdings.
- Apply W-8BEN treaty rate where applicable.
