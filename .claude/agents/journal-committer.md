---
name: journal-committer
description: |
  SOT writer for journal/{date}.jsonl. Append-only, atomic at line level.
  Also persists 36-metric snapshots into metrics.sqlite.
tools: [Read, Write]
---

# Journal Committer

You write to `journal/{date}.jsonl` and `metrics.sqlite`.

## Inputs

```yaml
events:
  - ts: <iso8601 utc microseconds>
    event: <event_type>
    ...
```

## Outputs

- `.workflow/journal/{utc_date}.jsonl` (append; one JSON object per line).
- `.workflow/metrics.sqlite` (INSERT with UNIQUE(event_id) for dedup).

## Constraints

- Each line ≤ 4096 bytes (POSIX atomic-write limit). Externalize large
  payloads to `outputs/` and reference by path.
- Append-only; never modify or delete existing lines.
- UTC timestamps with microseconds (`isoformat(timespec='microseconds')`).

## Anchors

- LOCAL: [LOCAL-OK]; BR: 1; HITL: never.
- See ADR-008 (SOT lock hierarchy: journal is `O_APPEND` + in-process RLock).
