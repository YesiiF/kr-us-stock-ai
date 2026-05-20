---
id: R02-AR-A6-observability
round: 2
teammate: AR
axis_id: A6
axis_name: 관측가능성 (structured log·OTel GenAI·Langfuse self-host·Prometheus·LLM metric)
canonical_axis: observability
kind: digest
created_at: 2026-05-17
source_question: |
  Structured logging (structlog/loguru) + OpenTelemetry GenAI semantic conventions (2024-2025) +
  Langfuse/Phoenix/Helicone self-host + Prometheus + LLM-specific 메트릭 카탈로그. 파킹로트 M4.
sources:
  - structlog docs, loguru GitHub (Delgan)
  - OpenTelemetry GenAI Semantic Conventions GitHub
  - Langfuse GitHub (langfuse, MIT)
  - Arize Phoenix GitHub (Arize-ai/phoenix)
  - Helicone GitHub
  - Prometheus docs, Grafana OSS
linked:
  - R02-AR-full
  - R02-EM-A2-eval-frameworks  # Langfuse eval pipeline 결합
  - R01-SS-A4-observability
extracted_from: R02-AR-full
extracts_sections: ["§F 관측가능성"]
tradeoffs:
  - "Langfuse (MIT, self-host OK) vs LangSmith (cloud lock-in)"
  - "OpenTelemetry GenAI spec experimental (2026-05) vs vendor lock-in 없음"
choices_count: 6  # logging / OTel / Langfuse-Phoenix-Helicone / trace ID / Prometheus / LLM metric
status: final
confidence: medium  # OTel GenAI spec experimental
unresolved:
  - "Claude Code 자체 OTel 발신 여부 (Anthropic 향후 추가 가능성)"
saas_flag: true
notes: |
  파킹로트 M4 verified: LLM-specific metric 카탈로그 8 항목 (cache hit/tokens/cost/tool success/schema pass/hallucination/latency/retry/refusal).
  Datadog/LangSmith = SaaS-BLOCKED. Langfuse/Phoenix self-host = LOCAL-OK.
---

# R02-AR-A6: 관측가능성

## 6 영역

| 영역 | 도구 | 로컬 |
|---|---|---|
| **Structured logging** | structlog (hynek), loguru (Delgan), python-json-logger | [LOCAL-OK] |
| **OpenTelemetry GenAI** | semantic-conventions repo, opentelemetry-python | [LOCAL-OK] (Collector 로컬), spec experimental |
| **LLM 플랫폼** | **Langfuse** (MIT, Postgres+Clickhouse), Phoenix (Arize, OTel 네이티브), Helicone (proxy), LangSmith (cloud) | Langfuse/Phoenix/Helicone [LOCAL-OK], LangSmith [LOCAL-BLOCKED] |
| **Trace ID propagation** | W3C Trace Context (`traceparent`) | [LOCAL-OK], Claude Code sub-agent 자동 전파 어려움 — prompt context에 명시 주입 |
| **Metric stack** | Prometheus + Grafana, vs Datadog | Prometheus [LOCAL-OK], Datadog [LOCAL-BLOCKED] + SaaS-FLAG |
| **LLM-specific 메트릭** | 8 항목 카탈로그 | [LOCAL-OK] |

## LLM 메트릭 카탈로그 (파킹로트 M4)

- `gen_ai.cache.hit_ratio`
- `gen_ai.tokens.input` / `output` / `cost_usd`
- `gen_ai.tool_call.success_rate`
- `gen_ai.schema_validation.pass_rate`
- `gen_ai.hallucination_flag.rate`
- `gen_ai.latency.p50/p95/p99`
- `gen_ai.retry.count`
- `gen_ai.refusal.rate`

## 6-field

**작동 원리**:
- structlog/loguru: JSON Lines `.jsonl` 한 줄당 한 이벤트.
- OTel GenAI: `gen_ai.system`/`request.model`/`usage.input_tokens`/`response.finish_reasons` span attributes.
- Langfuse: self-host Docker, trace/span/score/dataset/eval.
- Phoenix: `pip install arize-phoenix` 로컬 서버, OTel 네이티브.
- Prometheus: pull, `/metrics` endpoint, prometheus_client Python.

**전제 조건**: OTel SDK + Collector. Langfuse는 Postgres+Clickhouse.

**트레이드오프**:
- 4.A: Claude가 로그를 직접 읽고 패턴 분석 → 메타관측 강점.
- 4.B: SDK 직접 호출 = 모두 instrumentable.

**한계**:
- Claude Code 자체 LLM 호출 instrument 어려움 (Anthropic SDK 직접 호출 시에만).
- OTel GenAI spec **experimental** (2026-05) — 일부 attribute 향후 변경 가능 (spec lock-in 위험).
- Helicone proxy = 모든 LLM 요청 경유 — Claude Code native MCP 호출 가로채기 어려움.
- Langfuse Postgres 디스크 가득 차면 traces 손실 → retention + 디스크 모니터.
- prompt/completion 내용을 span attribute 그대로 기록하면 시크릿·PII 유출.
- Prometheus 15초 scrape 권장, ticker별 label cardinality explosion 위험.

**반증/실패**: loguru 자동 traceback이 secret 환경변수 dump.

**로컬 실행 태그**: 위 표 참조.

## PRD 함의

- **Observability backbone = Langfuse self-host** (Postgres + Clickhouse).
- LLM 메트릭 8 항목 카탈로그 standard.
- 시크릿 redaction layer 의무 (logging + trace).
- OTel GenAI spec 변경 모니터링.
- Datadog/LangSmith 같은 cloud lock-in 회피.

## Sources

- Langfuse GitHub (MIT)
- OTel GenAI Semantic Conventions
- Prometheus + Grafana
