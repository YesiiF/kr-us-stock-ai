---
id: R04-OI-A4-loki-aggregation
round: 4
teammate: OI
axis_id: A4
axis_name: Loki + Promtail log aggregation (옵션)
canonical_axis: loki-log-aggregation
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§3.3 Loki log aggregation"]
tradeoffs: ["Elasticsearch 대비 디스크 10-100배 절약 vs full-text 약함 (label-based)"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: medium  # 옵션 — 도입 보류 가능
source_question: "Loki + Promtail JSONL journal + hook log 통합 검색. 도입 보류 vs 활성화."
sources: []
linked: [R04-OI-full, R04-OI-A3-prometheus-grafana]
saas_flag: false
---

# OI A4 — Loki Log Aggregation (옵션)

## 도입 판단

**도입 시점**:
- 1주+ 안정 운영 후
- Postmortem 시 "어느 sub-agent 가 무엇 했는지" 추적 빈번

**보류 시점**:
- 1인 운영 + `grep` + `jq` 충분
- 디스크 빠듯

## docker-compose

```yaml
services:
  loki:
    image: grafana/loki:3.2.0
    ports: ["127.0.0.1:3100:3100"]
    volumes: ["./loki/loki-config.yml:/etc/loki/loki-config.yml:ro", "loki-data:/loki"]

  promtail:
    image: grafana/promtail:3.2.0
    volumes:
      - "./promtail/promtail-config.yml:/etc/promtail/promtail-config.yml:ro"
      - "${WORKFLOW_ROOT}/.workflow:/var/log/workflow:ro"
      - "${WORKFLOW_ROOT}/.claude/context-snapshots:/var/log/claude:ro"
```

## promtail-config.yml (핵심)

```yaml
scrape_configs:
  - job_name: workflow_journal
    static_configs:
      - targets: [localhost]
        labels: {job: workflow_journal, __path__: /var/log/workflow/journal.jsonl}
    pipeline_stages:
      - json: {expressions: {ts: timestamp, level: level, run_id: run_id,
                             task_id: task_id, agent: agent, type: type, phase: phase}}
      - labels: {run_id:, task_id:, agent:, type:, phase:}
      - timestamp: {source: ts, format: RFC3339Nano}
  - job_name: claude_hooks
    # ... similar pattern
```

## LogQL 쿼리 예

```logql
# Run 단위 trace
{job="workflow_journal", run_id="2026-05-19-001"} | json

# 특정 task retry 이력
{job="workflow_journal", task_id="screen-momentum"} | json | type="retry"

# Agent별 실패 수 24h
sum by (agent) (count_over_time({job="workflow_journal"} | json | type="task_failed" [24h]))

# Kill-switch 이후 1시간
{job=~".+"} |= "kill_switch" | json
```

## RAM/디스크

- Loki: 300MB idle / 800MB peak / +500MB-2GB/월
- Promtail: 100MB / 200MB / —

## 파킹

Loki S3 backend (MinIO 재활용) — Langfuse MinIO 와 통합하면 디스크 절약 (OI-PL-14).
