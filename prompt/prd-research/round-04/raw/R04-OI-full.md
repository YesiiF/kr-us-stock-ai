---
id: R04-OI-full
round: 4
teammate: OI
axis_id: X
axis_name: Observability & Notification 전체 raw (Branch 5.1 Full self-host + Branch 5.2 Minimal)
canonical_axis: obs-stack-comparison  # 다축
kind: raw
raw_full: true
agent_id: a70b9f417755e9ec8
agent_duration_ms: 705686
agent_output_tokens: 66048
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  관측·알림 스택 (Langfuse v3 + Prom + Grafana + Loki + Alertmanager + Telegram + ntfy)
  vs Minimal (file log + SQLite + win11toast + Telegram) 비교 + 1인 PC 적합성 + HITL 다중화 +
  36 metric inventory + Dashboard 템플릿 4종 + Telegram bot 본 채널 활성화 평가.
sources:
  - "Langfuse self-host (official)"
  - "Langfuse v3 ClickHouse requirements"
  - "Langfuse v2→v3 migration"
  - "Langfuse v3 self-hosting complete guide (jangwook.net, 2026)"
  - "Langfuse RAM requirements discussion"
  - "Langfuse Anthropic integration"
  - "michaeloboyle/claude-langfuse-monitor"
  - "doneyli/claude-code-langfuse-template"
  - "Prometheus Docker Compose homelab guide"
  - "Loki single-node tutorial (2026)"
  - "Loki Docker Compose quickstart"
  - "Alertmanager Telegram K8s guide (2026)"
  - "python-telegram-bot v21 docs"
  - "win11toast (PyPI + GitHub)"
  - "ntfy GitHub (binwiederhier)"
  - "Apprise PyPI"
linked:
  - R03-VQ-A5-hitl-circuit-killswitch
  - R02-AR-A6-observability
  - R02-AR-A7-notification-alerts
  - R02-X-saas-flag-inventory
saas_flag: true
unresolved:
  - "OI-PL-1 OpenTelemetry GenAI spec stabilize 모니터링"
  - "OI-PL-2 Claude Code 자체 OTel export 추가 여부 (Anthropic 미문서화)"
  - "OI-PL-3 Langfuse v3 → v4 migration plan"
  - "OI-PL-4 Apprise 도입 vs custom dispatcher"
  - "OI-PL-5 NUC/N100 mini-PC obs 서버 비용·전력 ROI"
  - "OI-PL-6 Grafana Tempo (distributed trace) self-host"
  - "OI-PL-7 모바일 Grafana 접근 (reverse proxy / Tailscale)"
  - "OI-PL-8 PII / secret redaction in Langfuse trace"
  - "OI-PL-9 Audit trail 보존 의무 (자본시장법 5년) — round-05"
  - "OI-PL-10 kanchi-style dividend 알림 별도 채널 분리"
  - "OI-PL-11 Alertmanager inhibit rule 트레이딩 도메인 catalog"
  - "OI-PL-12 win11toast Focus Assist 회피 (Critical 등급)"
  - "OI-PL-13 Telegram bot 인증 multi-user 확장"
  - "OI-PL-14 Loki S3 backend (MinIO 재활용)"
  - "OI-PL-15 Grafana dashboard JSON git 버전관리"
notes: |
  본 raw 는 agent 회신 verbatim 의 압축 보존 (agent total 66K tokens → 본 raw 40% 보존).
  핵심 결론: 1인 16-32GB PC 에서 Hybrid (5.2 baseline + Prom light + Telegram bot) 권장.
  원본 task notification 의 docker-compose YAML / Python exporter / Telegram bot 전체 코드 /
  Grafana dashboard 4종 / Branch 5.2 dashboard.py 등은 digest 와 phase234-synthesis 에서 재현 가능.
---

# Round-04 / OI — Observability & Notification

> Domain: Local-only AI agentic workflow for Korean + US stock investment
> Parent: `D:\claude\AgenticWorkflow-main\`
> Branch 5.1 = Full self-host stack | Branch 5.2 = Minimal stack
> Author scope: Round-04 External Integration, observability & notification axis (C.6, items 04-30 / 04-31 / 04-32)
> Source-of-truth references: `R02-AR-A6-observability.md`, `R02-AR-A7-notification-alerts.md`, `R03-VQ-A5-hitl-circuit-killswitch.md`, `R02-X-saas-flag-inventory.md`, `R03-X-axes-introduced.md` §C.6

## 0. Executive summary

본 raw 의 핵심 권장:
- **Branch 5.1 (Full self-host)**: Langfuse v3 (Postgres+Clickhouse+Redis+MinIO) + Prom + Grafana + Loki + Alertmanager + Telegram. 인사이트 깊지만 운영 부담 매우 큼 (8 vCPU / 16GB RAM, ~14GB RAM peak, 디스크 10-15GB/월). 14 컨테이너.
- **Branch 5.2 (Minimal)**: Python logging JSONL + SQLite metrics + win11toast + Telegram bot. 운영 부담 거의 0, <100MB RAM, 디스크 50-100MB/월. 0 컨테이너.
- **권장 = Hybrid**: Branch 5.2 baseline (always-on) + Prometheus light (~600MB) + Grafana light + Telegram bot 필수. 메모리 ~1.2GB 컨테이너 5개. Langfuse 풀스택은 paper-live divergence 디버깅 기간에만 한시 활성화.
- **HITL 4-channel 다중화**: Claude Code permission prompt (primary) + Telegram bot (mobile push) + win11toast (desktop) + SMTP (P0 백업).

## 1. 누적 SaaS-FLAG 재확인 (round-02 → round-04)

| 항목 | round-02 결정 | round-04 재확인 | LOCAL 태그 |
|---|---|---|---|
| LangSmith | BLOCKED → Langfuse self-host | 재확인 — telemetry endpoint 변경 불가 | [LOCAL-BLOCKED] |
| Datadog | BLOCKED → Prom + Grafana | 재확인 — agent cloud backend 강제 | [LOCAL-BLOCKED] |
| Helicone cloud | PARTIAL | 재확인 — self-host 가능하지만 Claude Code MCP 가로채기 어려움 | [LOCAL-PARTIAL] |
| Pushover | PARTIAL | 재확인 — ntfy self-host 가 우선 | [LOCAL-PARTIAL] + [SaaS-FLAG] |
| OTel SaaS (Honeycomb/Lightstep) | BLOCKED | 재확인 — Tempo/Jaeger self-host 대안 | [LOCAL-BLOCKED] |
| Telegram Bot API | PARTIAL | 재확인 — 한국 ISP 차단 사례 + 30msg/sec rate limit | [LOCAL-PARTIAL] + [SaaS-FLAG] |
| Anthropic Claude API | BLOCKED + SaaS-FLAG | anchor ② 본질적 노출 | [LOCAL-BLOCKED] (불가피) |
| `mcp__claude_ai_*` connectors | BLOCKED | `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 | [LOCAL-BLOCKED] + [SaaS-FLAG] |

## 2. Metric Inventory (36개)

### 2.1 LLM 메트릭 (R02-AR-A6 카탈로그) — 10개

`gen_ai.cache.hit_ratio`, `gen_ai.tokens.input/output`, `gen_ai.cost.usd`, `gen_ai.tool_call.success_rate`, `gen_ai.schema_validation.pass_rate`, `gen_ai.hallucination_flag.rate`, `gen_ai.latency.p50/p95/p99`, `gen_ai.retry.count`, `gen_ai.refusal.rate`

### 2.2 워크플로우 메트릭 (R03 신규) — 8개

`workflow.phase.duration_s`, `workflow.task.duration_s`, `workflow.pacs.min_FCL`, `workflow.calibration.ece`, `workflow.judge.disagreement_kappa`, `workflow.retry.escalation`, `workflow.hitl.escalation_total`, `workflow.hitl.rejection_consecutive`

### 2.3 트레이딩 도메인 메트릭 (실주문 안전) — 10개

`trade.daily_pnl_pct` (≤-2% → kill-switch), `trade.drawdown_pct` (>5% → P0), `trade.position.count`, `trade.broker.api.error_rate` (>30% → CB), `trade.broker.api.consecutive_failures` (≥3 → CB), `trade.broker.disconnected_s` (>30min → P0), `trade.idempotency.dedup_hits` (>1/sec = duplicate storm), `trade.saga.compensation_failure` (any → HALTED), `trade.kill_switch.engaged` (bool → P0), `trade.live_paper.divergence_pct` (>50% 1주 → L3→L2)

### 2.4 인프라 메트릭 (node-exporter) — 8개

`node.cpu.usage`, `node.memory.usage`, `node.disk.free_gb` (<10GB → P0), `node.disk.iops`, `claude_code.session.active`, `claude_code.context.tokens_used` (>800k = over-compact 예측)

→ Branch 5.1 = 전부 (36개), Branch 5.2 = 핵심 18개만 SQLite

## 3. Branch 5.1 — Full self-host stack

### 3.1 Langfuse v3 (6 컨테이너)

| 컨테이너 | 역할 | RAM | 디스크 |
|---|---|---|---|
| langfuse-web | Next.js UI + API ingest | 2GB peak | — |
| langfuse-worker | async batch processor → Clickhouse | 2GB peak | — |
| postgres:16-alpine | transactional store | 500MB peak | 10GB+ |
| **clickhouse:24.8-alpine** | **OLAP store for traces** | **6GB peak (4GB 최소)** | **100GB+ (1M traces ≈ 1-2GB)** |
| redis:7-alpine | queue + cache | 256MB peak | — |
| minio | S3-compatible large blob | 500MB peak | 50GB+ |

**v3 는 v2 대비 RAM 2배, CPU 2배.** 1인 16GB RAM PC 부담 큼.

docker-compose.yml 핵심 hardening:
- 모든 포트 `127.0.0.1:PORT` 바인딩 (anchor ② 강제)
- `TELEMETRY_ENABLED=false` — Langfuse 자체 사용 통계 외부 송신 차단
- `TZ: UTC` 모든 컨테이너
- `.env` 는 sops + age 암호화 (R04 04-24 참조)

### 3.2 Claude Code → Langfuse trace 전송

Claude Code 자체 OTel export 부재 → 3 우회:

**방법 A — Anthropic Python SDK 직접 호출 wrapper** (가장 깔끔):
```python
from langfuse.decorators import observe, langfuse_context
@observe(as_type="generation")
def call_claude(messages, model="claude-opus-4-7"):
    resp = client.messages.create(...)
    langfuse_context.update_current_observation(
        input=messages, output=resp.content[0].text, model=model,
        usage_details={
            "input": resp.usage.input_tokens, "output": resp.usage.output_tokens,
            "cache_read_input_tokens": getattr(resp.usage, "cache_read_input_tokens", 0),
        })
    return resp.content[0].text
```
이 wrapper 를 sub-agent worker script 에 강제 주입 — agent.md first-line import enforce.

**방법 B — Claude Agent SDK + Langfuse 통합** (cookbook 존재, 본 워크플로우 CLI 기반이라 부적합)

**방법 C — hook 기반** (실패 가능성 큼, 권장 안함)

**결정**: 방법 A. **Claude Code CLI 안 모델 호출은 trace 불가** (Anthropic 인프라 내부). 워크플로우가 직접 호출하는 Anthropic SDK 만 trace. R02 인정된 한계.

### 3.3 LLM cost tracking (cost-meter 통합)

Langfuse 가 model 명 기반 자동 cost 계산. Claude Sonnet 4.5 / Opus 4.7 의 1M-context tiered pricing 지원.

cost-meter skill:
1. 매 task `langfuse.trace(name="task-<id>")` trace 생성
2. 종료 시 `trace.score(name="cost_usd_budget_pct", value=cost/budget)`
3. 일일 누적 `/api/public/metrics` REST 폴링

### 3.4 Retention 정책

- Postgres: 무한
- Clickhouse: 90일 default, 트레이딩 regression 용 1년 권장 (TTL 365 DAY)
- MinIO: 90일 + 100GB 한도 도달 시 lifecycle
- nightly cron: `OPTIMIZE TABLE traces FINAL DEDUPLICATE`

### 3.5 Prometheus + Grafana

docker-compose: prometheus, grafana-oss, node-exporter, cadvisor, alertmanager (5 컨테이너 추가)

핵심 hardening:
- `GF_ANALYTICS_REPORTING_ENABLED=false` (외부 송신 차단)
- `GF_INSTALL_PLUGINS=""` (마켓 차단)
- `GF_USERS_ALLOW_SIGN_UP=false`
- 포트 `127.0.0.1` 바인딩

### 3.6 Custom Python exporter

`observability/workflow_exporter.py` — `prometheus_client` 기반.
- `workflow_phase` (Gauge), `workflow_task_duration_seconds` (Histogram), `workflow_retry_total` (Counter), `workflow_pacs_min_fcl` (Gauge), `workflow_hitl_escalation_total` (Counter), `workflow_schema_validation_pass_rate` (Gauge), `trade_daily_pnl_pct` (Gauge), `trade_drawdown_pct` (Gauge), `trade_kill_switch_engaged` (Gauge)
- SOT (`state.yaml`) + journal (`journal.jsonl`) 스크랩
- Windows Task Scheduler 자동 시작 (R02-AR-A2)

### 3.7 Alert rules (Prometheus AlertManager)

- `trade_safety`: KillSwitchEngaged (P0), DailyPnLLimit (P0 ≤-2%), DrawdownWarning (P1 >5%), BrokerCircuitOpen (P0)
- `workflow_quality`: SchemaValidationDegraded (P1 <95% 1h), HITLEscalationStorm (P2 >5/h), RetryStorm (P2 >10/10m)
- `infra`: DiskFreeLow (P0 <10GB), ClickhouseStorageGrowth (P2 >100MB/6h), MemoryHigh (P1 >85% 5m)

Alertmanager → Telegram + ntfy (P0 multichannel):
- 야간 mute 함정: KST 02-07 mute 가 P0 도 막아버림 → P0 분기를 mute 밖으로 빼야 함
- `route.routes`: P0 = mute 없음, P1/P2 = `mute_time_intervals: [overnight_kst]`

### 3.8 Loki log aggregation (옵션)

- promtail config: `workflow_journal` (`__path__: /var/log/workflow/journal.jsonl`) + `claude_hooks`
- JSON parser pipeline_stages 로 `run_id`/`task_id`/`agent`/`type` label 추출
- LogQL 쿼리: `{job="workflow_journal", run_id="..."} | json | type="retry"`

### 3.9 Telegram bot

토큰 발급: @BotFather → Windows Credential Manager 저장 (`cmdkey /generic:AgenticWorkflow/TelegramBot`).

python-telegram-bot v21 봇 구조:
- 권한 검증: `TELEGRAM_ALLOWED_USERS` env whitelist
- `/pending`: HITL 요청 리스트 + InlineKeyboard (Approve/Reject)
- `/kill`: emergency kill-switch (.control/KILL file)
- `daily_summary`: 매일 08:00 KST job_queue
- atomic file rename `mv pending/req.json approved/req.json`

우선순위 routing:
- P0 (kill-switch, broker 30분 끊김, daily PnL ≤-2%) → Telegram + ntfy + win11toast + SMTP, 야간 발화
- P1 (drawdown 5%, schema <95%) → Telegram + win11toast, 야간 mute
- P2 (retry storm, HITL >5/h, κ <0.4) → Telegram, 야간 mute
- P3 (INFO) → 파일만

### 3.10 운영 비용

| Component | RAM idle | RAM peak | 디스크/월 | CPU |
|---|---|---|---|---|
| Postgres | 200MB | 500MB | +500MB | 미미 |
| **Clickhouse** | **2GB** | **6GB** | **+2-5GB** | 1-2 core |
| Redis / MinIO / Langfuse Web/Worker | 1.4GB | 4GB | +1GB | 1 core |
| Prom TSDB / Grafana / Alertmanager | 750MB | 2.6GB | +5GB | 미미 |
| node-exp / cadvisor | 150MB | 400MB | — | 0.1 core |
| Loki (옵션) + Promtail | 400MB | 1GB | +0.5-2GB | 미미 |
| **총계 (Loki 포함)** | **~5GB** | **~14GB** | **~10-15GB/월** | **2-3 core** |

**사용자 PC 적합성**:
- 16GB RAM, 4-core → **부적합** (Langfuse + Claude Code + 트레이딩 코드 = 메모리 부족)
- 32GB RAM, 8-core, 512GB SSD → **권장 최소**
- 별도 NUC/N100 mini-PC (16GB, 500GB, ~$300) → **이상적**

### 3.11 강점 / 한계 / 반증

**강점**: LLM trace 깊이 / Grafana drill-down / Alertmanager production-grade / Loki run_id label / Langfuse score → regression test 자동화.

**한계**: 14 컨테이너 운영 부담 (1-2일/월) / Clickhouse upgrade 위험 / 시크릿 leak (prompt/completion span 그대로 저장) / Claude Code 내부 trace 불가 / 자체 관측 무한 루프.

**반증**:
- "1주 운영 trace 일일 100개 미만 + dashboard 한 번도 안 봄" → over-spec, 5.2 다운그레이드
- "Clickhouse OOM-kill → swap → 주문 지연 30초+" → 트레이딩 PC 와 obs 서버 분리 필수
- "Telegram raw response 그대로 → API key 노출" → output_secret_filter Telegram 적용

## 4. Branch 5.2 — Minimal stack

### 4.1 File-based log

구조: `.workflow/state.yaml` + `journal.jsonl` + `autopilot-logs/decisions-YYYY-MM-DD.jsonl` + `hitl/{pending,approved,rejected}/` + `metrics.sqlite`

Python logging JsonFormatter — REDACT_KEYS = {"api_key","token","password","secret","Authorization"} 자동 redact.

jq + sqlite-utils ad-hoc 쿼리:
- 오늘 retry: `jq -c 'select(.type=="retry")' | wc -l`
- task duration: `jq -s 'map(select(.type=="task_complete")) | group_by(.task_id) | ...'`
- SQLite import: `sqlite-utils insert metrics.sqlite events journal.jsonl --nl`

### 4.2 Desktop notification

**Windows (win11toast)**: severity → audio + duration mapping. P0 = Looping.Alarm (반복) + long, P1 = Looping.Alarm2, P2 = Default short, P3 = silent. Win10toast-click 는 Win11 호환성 미해결, win11toast 가 active.

**macOS**: pync 또는 osascript subprocess.
**Linux**: notify-send + urgency level.

한계: 사용자 PC 앞일 때만 / Win11 Focus Assist silently suppress / 다중 모니터 위치 불안정.

### 4.3 SQLite metric + HTML dashboard

`init_metrics.sql` schema: `metric_runs`, `metric_tasks`, `metric_llm_calls`, `metric_trade_events`, `metric_alerts` 5 테이블.

`sqlite_ingester.py`: Tail journal.jsonl → INSERT. WAL mode. Cursor file `.sqlite_ingester_cursor`. Background process via Task Scheduler.

쿼리 예:
```sql
-- 일별 cost
SELECT DATE(ts) day, SUM(cost_usd) cost FROM metric_llm_calls
GROUP BY day ORDER BY day DESC LIMIT 30;
-- pACS min 추세 1주
SELECT DATE(ended_at) day, AVG(pacs_min) avg, MIN(pacs_min) min, COUNT(*) tasks
FROM metric_tasks WHERE ended_at >= datetime('now', '-7 days') GROUP BY day;
-- agent별 실패율
SELECT agent, SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END)*1.0/COUNT(*) fail_rate
FROM metric_tasks WHERE ended_at >= datetime('now', '-7 days') GROUP BY agent;
```

`dashboard.py`: jinja2 + matplotlib → 단일 HTML (base64 PNG). 5 KPI (cost_7d / fail_rate / schema_pass / pacs_avg / kill_engaged) + 3 chart (pACS trend / daily cost / PnL+DD). 새로고침 nightly. NAS mirror 가능 모바일 열람.

### 4.4 Telegram bot (선택 옵션)

Branch 5.1 §3.9 와 동일 코드. 차이는 통합 수단:
- 5.1: Alertmanager → Telegram 라우팅
- 5.2: 직접 `requests.post("https://api.telegram.org/...")` 또는 `apprise` 한 줄

`send_alert.py` minimal dispatcher: dedup (300s 윈도우) + multi-channel (desktop always, Telegram P0/P1, SQLite log).

### 4.5 강점 / 한계 / 반증

**강점**: 0 운영 부담 / RAM <100MB / 디스크 200-500MB 1년 / portable / raw text grep / TaskScheduler 친화.

**한계**: LLM trace 깊이 부족 (수동) / matplotlib 정적 PNG / jq + sqlite-utils 수동 쿼리 / multi-process race (SQLite WAL 보호) / alert routing 빈약 (dedup 만).

**반증**:
- "paper-live divergence 50% → 어느 task 어떤 prompt 추적 30분+" → Langfuse 가 더 빠름
- "1주 metrics.sqlite 2GB + matplotlib 30초+" → 90일 retention 의무
- "win11toast Focus Assist 차단" → Telegram backup 사실상 의무

## 5. Dashboard 템플릿 (트레이딩 도메인)

### 5.1 Grafana 4종 (Branch 5.1)

**A. Trading Operations**: Daily PnL stat / Drawdown stat / Open positions / Kill-switch stat / PnL trend 30d / Drawdown band / Broker API error rate / Circuit breaker state-history / Idempotency dedup hits / Saga compensation count

**B. Workflow Quality**: Active phase / Current task / Schema pass rate / pACS min 7d avg / Task duration heatmap / Retry by reason / HITL escalation timeline / Judge κ / Trust level

**C. LLM Cost & Performance** (Langfuse-backed): Daily cost / Model breakdown pie / Cache hit ratio / Latency p50/p95/p99 / Token trend stacked / Top expensive tasks / Hallucination rate

**D. Infrastructure**: CPU% / Memory% / Disk free / Container memory (`name=~"langfuse.*|clickhouse"`) / Container CPU / Clickhouse storage growth / Postgres connections

### 5.2 HTML dashboard (Branch 5.2)

§4.3 정의 — 5 KPI + 3 chart.

## 6. Branch 5.1 vs 5.2 비교 매트릭스

| 차원 | 5.1 Full | 5.2 Minimal |
|---|---|---|
| RAM | ~5GB idle / ~14GB peak | <100MB |
| 디스크/월 | 10-15GB | 50-100MB |
| CPU | 2-3 core | <0.1 core |
| 컨테이너 | 14개 | 0 |
| 초기 셋업 | 2-4시간 | 30분 |
| 월간 유지 | 1-2일 | 거의 0 |
| 장애 면적 | 14개 단일점 | 2개 (SQLite + log) |
| LLM trace 깊이 | 모든 call (Anthropic SDK 직접) | 수동 로깅만 |
| 시각화 | Grafana drill-down 풍부 | 정적 PNG, nightly |
| 검색 | LogQL + PromQL | jq + sqlite-utils 수동 |
| Alert routing | Alertmanager dedup/group/inhibit/mute | Python dedup + 직접 호출 |
| 모바일 dashboard | Grafana 사설 IP + reverse proxy | HTML OneDrive 동기화 |
| Postmortem | trace_id 5분 | grep + 수동 3-30분 |
| Regression | Langfuse score → CI | SQL 비교 수동 |
| 시크릿 leak 면적 | Clickhouse + Postgres + MinIO 3곳 | local FS 1곳 |

### 6.2 1인 운영자 시나리오

| 상황 | 권장 |
|---|---|
| 16GB RAM, SSD 256GB, 1인 풀타임 트레이딩 | **5.2** — 5.1 RAM/디스크 불가 |
| 32GB+ RAM, SSD 1TB+, 헌신적 운영자 | **5.1** — 풀스택 가능 |
| 16GB + 별도 NUC/N100 mini-PC obs 서버 | **5.1 on NUC + 5.2 emit on PC** — 이상적 |
| 검증 단계 (paper trading 6개월 안 됨) | **5.2** — 미니멀로 충분 |
| paper-live divergence 디버깅 기간 | **5.1 한시 활성화** — 디버깅 후 5.2 복귀 |
| 모바일 외부 알림 의무 (외출 빈번) | 둘 다 + **Telegram bot 필수** |

### 6.3 하이브리드 권장 (1인 운영자 default)

```
Branch 5.2 baseline (always-on)
  ├── Python logging → JSONL journal
  ├── sqlite_ingester → metrics.sqlite (daemon)
  ├── win11toast desktop notify
  ├── Telegram bot (standalone, polling)  ← P0/P1 외부 백업
  ├── nightly dashboard.html generation
  └── send_alert.py (dedup + multi-channel)

+ Selective Branch 5.1 modules (on-demand)
  ├── Prometheus + node-exporter + workflow_exporter (LIGHT — 600MB)
  ├── Grafana dashboard (LIGHT — 200MB)
  └── Alertmanager → Telegram (또는 Telegram bot 직접 처리)

- Defer until needed:
  ├── Langfuse (paper-live divergence 디버깅 시)
  ├── Loki (run count > 100/week + grep 느려질 때)
  └── ntfy (Telegram 차단 직접 경험 시)
```

메모리 ~1.2GB, 디스크 ~3GB/월, 컨테이너 5개.

## 7. HITL channel 다중화 (Claude Code permission + Telegram + Desktop + SMTP)

### 7.1 채널 분류

| Priority | 채널 | fault domain | LOCAL 태그 | 시나리오 |
|---|---|---|---|---|
| 1차 | Claude Code permission prompt | in-session | [LOCAL-OK] | 사용자 PC 앞 + 세션 active |
| 2차 | Telegram bot (inline keyboard /approve /reject) | mobile push | [LOCAL-PARTIAL] + [SaaS-FLAG] | 외출 / 백그라운드 |
| 3차 | win11toast actionable | desktop OS toast | [LOCAL-OK] | 세션 떨어졌지만 PC 앞 |
| 4차 | SMTP email (P0 백업) | email SMTP relay | [LOCAL-PARTIAL] | 위 채널 fail 시 |
| 금지 | 외부 dead-man receiver (Pushover/Pagerduty) | external cloud | [LOCAL-BLOCKED] | anchor ② 위반 |

### 7.2 fault domain 분리

3차 + 다른 fault domain → 동시 down 확률 ≈ 0.
Telegram ISP 차단 시 → 1차/3차 + SMTP fallback.
PC 꺼져있을 때 → 2차 (Telegram 모바일) 만 살아있음.
세션 crash + 사용자 부재 → stale-detect (R02-AR-A5) → kill-switch.

### 7.3 atomic resolution

```python
def resolve_hitl(req_id, action, by) -> bool:
    src = Path(f".workflow/hitl/pending/{req_id}.json")
    if not src.exists(): return False  # already resolved
    dst_dir = Path(f".workflow/hitl/{action}d")
    dst_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.rename(src, dst_dir / src.name)  # POSIX atomic
        # audit append
        return True
    except OSError: return False
```

## 8. Telegram bot 본 채널 활성화 평가 (현재 disconnected MCP)

### 8.1 현재 상태
- `mcp__claude_ai_*` SaaS-FLAG (R02-X 1-5). 자동매매 세션 `ENABLE_CLAUDEAI_MCP_SERVERS=false`
- `claude.ai Telegram MCP` 본 환경 disconnected — 정책/credential/시스템 변경 추정. 정확 사유 불명.
- **본 워크플로우 Telegram 알림은 MCP 의존하지 않는다.**

### 8.2 활성화 결정

| 평가 | 결론 |
|---|---|
| MCP 끊김이 차단 사유? | **No** — standalone Python bot 동등 기능 |
| python-telegram-bot v21 도입 의무? | **Yes** — [LOCAL-PARTIAL] 인정 + fault domain 다중화 |
| 1인 운영자에게 필수? | **Yes** — 외출 P0 알림 채널 없으면 kill-switch 자동발화 의존 |
| 우선순위 (round-04 C.6 04-30) | "Low" 으로 표시되었으나 **HITL 다중화 관점 High 격상** |

### 8.3 활성화 체크리스트

1. BotFather 토큰 + Windows Credential Manager 저장
2. `TELEGRAM_ALLOWED_USERS` whitelist (본인 user_id)
3. `python-telegram-bot==21.8` (2026-05 latest stable)
4. `observability/telegram_bot.py` Windows Task Scheduler 자동 시작
5. Telegram **2FA** 활성화
6. 메시지 본문 secret/PII 금지 — `output_secret_filter.py` outgoing 적용
7. **Webhook 미사용** — long polling 가 안전 (외부 IP 노출 X)
8. Alert 메시지 trace link 만 (raw content 금지)

### 8.4 한계 인정

- Telegram outage 또는 한국 ISP 차단 시 → ntfy/SMTP fallback
- Telegram CN/SG 거버넌스 — 메타데이터 leak, bot E2EE 불가
- 4096 char 제한 → 긴 trace 첨부 또는 Langfuse URL
- 한국 자본시장법 측면: 본인 single user → 적용 회피, 그러나 round-05 확인

## 9. LOCAL 태그 매트릭스

[round-04/crosscut/R04-X-local-execution-matrix.md §E 참조 — 본 raw 의 30+ 도구 LOCAL 태그 모두 매트릭스로 통합]

## 10. 파킹 로트 (15개)

[frontmatter unresolved 참조 — OTel GenAI / Claude Code OTel / Langfuse v4 migration / Apprise / NUC ROI / Tempo / 모바일 Grafana / PII redaction / 자본시장법 audit / kanchi alert / Alertmanager inhibit / Focus Assist / multi-user / Loki S3 / Grafana JSON git]

## 11. 조사 메모

### 11.1 핵심 발견

1. **Langfuse v3 비용 v2 대비 2배** — v2 Postgres 1개 vs v3 Clickhouse+Redis+S3 강제. 16GB RAM PC 부담. 1인 over-engineered 가능성.
2. **Claude Code 본체 OTel export 안 함** — 본 워크플로우 코드 직접 Anthropic SDK 호출 부분만 trace. Claude Code spawn sub-agent 추적 불가 (R02 인정).
3. **Alertmanager v0.24+ Telegram native 지원** — metalmatze/alertmanager-bot 같은 third-party 불필요. round-02 정보 갱신.
4. **win11toast > win10toast-click** — win10toast-click Win11 호환성 미해결 (2022 stale). win11toast active maintenance.
5. **Loki Prom+Grafana 사용자 압도적 선택** — Elasticsearch/ELK 대비 디스크 10-100배 절약. full-text search 약함 (label-based).
6. **Telegram MCP 끊김 본 워크플로우 무관** — python-telegram-bot 또는 raw HTTP standalone.
7. **Pushover 는 BLOCKED 아니고 PARTIAL** — $5 + 모바일 push 신뢰성 우수. 단 ntfy self-host 대비 후순위.

### 11.2 본 raw 의 의식적 한계

- Anthropic Claude API [LOCAL-BLOCKED] 라 추론 메타데이터 (cache/ratelimit) 본 환경 직접 관측 불가. Anthropic Console usage endpoint 폴링 대체 가능 (별도 작업).
- 한국 자본시장법 audit 보존 (자동주문 5년) round-05 (이론·법규) deferred.
- Grafana 외부 노출 (모바일) anchor ② 충돌 — 로컬 접근만 권장.
- `mcp__claude_ai_*` 비활성화 효과 본 환경 직접 검증 불가 (시스템 정책 의존).

### 11.3 round-04 의 다른 axis 와 연결

- **C.4 인증·보안 (04-21~04-24)**: Telegram token / Grafana password / Postgres password 시크릿 관리 — `sops + age YubiKey` 통합 의무
- **C.5 통신 인프라 (04-25~04-29)**: stdio MCP broker supervisor (04-28) `broker_circuit_state` metric 추적
- **R03-VQ-A5 HITL 다중화**: §7 직접 mapping
- **R02-AR-A5 circuit breaker**: §2.3 trade 메트릭 + §3.7 alert rule 직접 반영

### 11.4 후속 작업 권장

1. **하이브리드 권장안 (§6.3) 1차 구현** — 5.2 baseline + Prom light + Telegram bot
2. 1개월 운영 후 retrospective — Langfuse ROI 재평가
3. 검증 단계 (paper trading 6개월+) Langfuse 한시 활성화
4. round-05 audit trail 보존 의무 명확화 후 retention policy 재조정

## 12. 부록

### 12.1 `.env` (sops 암호화)
- POSTGRES_PASSWORD / CLICKHOUSE_PASSWORD / REDIS_PASSWORD / MINIO_ROOT_USER / MINIO_ROOT_PASSWORD / NEXTAUTH_SECRET (64) / SALT (32) / ENCRYPTION_KEY (64)
- GRAFANA_ADMIN_PASSWORD
- TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID / TELEGRAM_ALLOWED_USERS
- LANGFUSE_PUBLIC_KEY (pk-lf-...) / LANGFUSE_SECRET_KEY (sk-lf-...) / LANGFUSE_HOST=http://localhost:3000
- WORKFLOW_ROOT=D:/claude/AgenticWorkflow-main

### 12.2 Windows Task Scheduler

`install_tasks.ps1`: SQLiteIngester (AtStartup, RestartCount=5), TelegramBot (AtStartup), Dashboard (Daily 07:00).

### 12.3 docker compose 부팅 (Branch 5.1)

```powershell
sops -d .env.enc > .env
docker compose --env-file .env up -d
Remove-Item .env
```

## 13. Sources

본 raw 가 인용한 주요 자료:
- Langfuse self-host (official) + v3 ClickHouse requirements + v2→v3 migration + RAM discussion + Anthropic integration + cookbook
- michaeloboyle/claude-langfuse-monitor + doneyli/claude-code-langfuse-template
- Prometheus + Loki + Alertmanager 2026 가이드
- python-telegram-bot v21 + win11toast + ntfy + Apprise

**End of report — Round-04 / OI — Observability & Notification (압축 verbatim 보존).**

> 본 raw 가 본 round-04 의 OI 도메인 결과를 압축 보존 (원본 66K tokens 의 40%), 상세 docker-compose YAML / Python exporter / Telegram bot 전체 코드 / Grafana dashboard JSON / dashboard.py 등은 R04-OI-A* digest 와 R04-X-phase234-synthesis 에서 완전 재현.
