---
name: journal-committer
description: |
  Append-only JSONL writer + metrics.sqlite updater. The structured
  decision-log surface for every agent.
paths: [".workflow/journal/**", ".workflow/metrics.sqlite"]
disable-model-invocation: false
---

# journal-committer skill

`append(event: dict)` → atomic JSONL line into `journal/{utc_date}.jsonl`.
Auto-stamps ts (UTC microsecond precision). Rejects oversize lines.

`record_metric(name: str, value: float, tags: dict)` → INSERT into
`metrics.sqlite` with UNIQUE(name, recorded_at) dedup.

See engine/journal.py for implementation.
