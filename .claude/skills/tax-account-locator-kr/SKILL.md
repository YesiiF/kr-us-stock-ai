---
name: tax-account-locator-kr
description: |
  Routes a KR trade to the appropriate account (general / ISA / 연금계좌)
  per current Korean tax rules. Deferred-dependent on round-05 legal review.
paths: ["outputs/orders-kr-*.yaml"]
disable-model-invocation: false
---

# tax-account-locator-kr skill

**Phase 2 stub**: defaults to "general" account until round-05 completes
the legal review of ISA / 연금계좌 eligibility per security type.

When activated, will route to:
- ISA (Individual Savings Account) when symbol is ISA-eligible and within
  annual contribution cap.
- 연금계좌 (Pension account) when symbol is retirement-eligible and within cap.
- General account otherwise.
