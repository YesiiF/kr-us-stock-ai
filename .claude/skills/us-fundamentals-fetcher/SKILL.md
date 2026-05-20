---
name: us-fundamentals-fetcher
description: |
  Parses SEC EDGAR XBRL into fundamentals.sqlite. SEC's 10 req/sec hard
  cap is enforced via token bucket; User-Agent mandatory on every request.
paths: [".workflow/filings/sec-edgar/**", ".workflow/fundamentals.sqlite"]
disable-model-invocation: false
---

# us-fundamentals-fetcher skill

Use the SEC bulk download endpoint when fetching historical batches.
Sample-level fetches use the per-CIK endpoints with UA header.
