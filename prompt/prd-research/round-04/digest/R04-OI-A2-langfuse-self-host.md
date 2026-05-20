---
id: R04-OI-A2-langfuse-self-host
round: 4
teammate: OI
axis_id: A2
axis_name: Langfuse v3 self-host (Branch 5.1 — 6 컨테이너)
canonical_axis: langfuse-self-host
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§3.1 Langfuse + §3.2 Claude Code → Langfuse trace + §3.4 Retention"]
tradeoffs: ["LLM trace 깊이 vs RAM ~14GB peak (16GB PC 부담)"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "Langfuse v3 self-host 6 컨테이너 + Claude Code 통합 + retention 정책."
sources: []
linked: [R04-OI-full, R04-OI-A9-stack-comparison, R02-LM-A7-prompt-caching]
saas_flag: false
---

# OI A2 — Langfuse v3 Self-Host

## 6 컨테이너

| 컨테이너 | RAM peak | 디스크 | 역할 |
|---|---|---|---|
| langfuse-web | 1.5GB | — | Next.js UI + API ingest |
| langfuse-worker | 1.5GB | — | async batch → Clickhouse |
| postgres:16 | 500MB | 10GB+ | transactional store |
| **clickhouse:24.8** | **6GB (4GB 최소)** | **100GB+ (1M traces ≈ 1-2GB)** | OLAP traces |
| redis:7 | 256MB | — | queue + cache |
| minio | 500MB | 50GB+ | S3-compatible blob (>1MB prompt) |

**v3 = v2 대비 RAM 2배 + CPU 2배** (Postgres 1개 끝 → Clickhouse + Redis + S3 강제).

## docker-compose hardening

- 모든 포트 `127.0.0.1:PORT` 바인딩 (anchor ② 강제)
- `TELEMETRY_ENABLED=false` (Langfuse 자체 사용 통계 외부 송신 차단)
- `TZ: UTC` 모든 컨테이너 (non-UTC 시 쿼리 빈 결과)
- `.env` sops + age 암호화 (R04-AI-A2)

## Claude Code → Langfuse 통합 (3 방법)

| 방법 | 가능 여부 |
|---|---|
| A. Anthropic Python SDK wrapper (`@observe`) | **권장** — 본 워크플로우 코드 직접 Anthropic SDK 호출만 trace |
| B. Claude Agent SDK 통합 (cookbook) | CLI 기반 본 워크플로우 부적합 |
| C. hook 기반 PostToolUse | tool I/O 만 노출 — model invocation 안 보임. 권장 X |

→ **방법 A. Claude Code CLI 내부 모델 호출 trace 불가 (Anthropic 인프라 내부, R02 인정)**.

## Cost tracking

Langfuse 가 model 명 기반 자동 cost 계산. Claude Sonnet 4.5 / Opus 4.7 1M-context tiered pricing 지원.

cost-meter skill:
1. 매 task `langfuse.trace(name="task-<id>")` trace 생성
2. 종료 시 `trace.score(name="cost_usd_budget_pct", value=cost/budget)`
3. 일일 누적 `/api/public/metrics` REST 폴링

## Retention

- Postgres: 무한
- Clickhouse: 90일 default → **트레이딩 regression 용 1년 권장** (`TTL toDateTime(timestamp) + INTERVAL 365 DAY`)
- MinIO: 90일 + 100GB lifecycle
- nightly: `OPTIMIZE TABLE traces FINAL DEDUPLICATE`

## 한계

- Claude Code CLI 내부 trace 불가 — Python sub-agent 만 추적
- 시크릿 leak: prompt/completion span 그대로 저장 → redaction layer 의무 (output_secret_filter 통합)
- Clickhouse upgrade 위험 (v2→v3 사례)
- 1인 16GB PC 부담 큼
