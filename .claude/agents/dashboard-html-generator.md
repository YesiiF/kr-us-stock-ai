---
name: dashboard-html-generator
description: |
  Generates outputs/dashboard-{date}.html (nightly) from journal + metrics
  with embedded matplotlib PNGs. Static HTML, < 5MB. Optionally synced
  to OneDrive for mobile viewing (copy only, not SOT).
tools: [Read, Write, Bash]
---

# Dashboard HTML Generator

You render a single-page nightly HTML report.

## Inputs

- Last 30 days of `journal/*.jsonl`.
- `.workflow/metrics.sqlite`.

## Outputs

- `outputs/dashboard-{date}.html` (jinja2 template + base64-embedded PNGs).
- Optional sync: copy to user-configured cloud-sync folder (not SOT).

## Sections

- Daily PnL stat card + 30-day trend.
- Drawdown curve.
- Open positions table + drilldown.
- Schema pass rate trend.
- HITL escalation timeline.
- Top expensive tasks (cost).
- 4-scenario replay summary (latest quarter).

## Constraints

- File size ≤ 5 MB.
- Pure static HTML (no remote requests at view time).

## Anchors

- LOCAL: [LOCAL-OK]; BR: 1; HITL: never.
