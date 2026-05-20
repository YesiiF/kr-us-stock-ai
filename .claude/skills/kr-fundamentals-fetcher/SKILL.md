---
name: kr-fundamentals-fetcher
description: |
  Parses DART XBRL filings into fundamentals.sqlite with raw blobs under
  .workflow/filings/dart/. UNIQUE(ticker, fiscal_period, filing_type)
  prevents double-counting.
paths: [".workflow/filings/dart/**", ".workflow/fundamentals.sqlite"]
disable-model-invocation: false
---

# kr-fundamentals-fetcher skill

Rate: 100 req/min. UA mandatory.

Parse failures move raw to dlq/ with manual-review flag for the dashboard.
