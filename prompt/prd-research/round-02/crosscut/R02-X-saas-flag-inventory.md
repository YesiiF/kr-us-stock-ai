---
id: R02-X-saas-flag-inventory
round: 2
teammate: X
axis_id: X
axis_name: Round-02 신규 SaaS-FLAG 인벤토리
canonical_axis: safety-gates
kind: crosscut
inventory_type: saas-flag
covers_teammates: [PI, LM, AT, AR, EM]
item_count: 9  # 2차 신규 식별
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  2차 라운드에서 신규 식별된 SaaS-FLAG 항목 통합. 1차 인벤토리 (6건)와 별도.
sources:
  - https://sunpeak.ai/blogs/what-are-claude-connectors/
  - 본 환경 ToolSearch에 노출된 deferred tools 목록
  - 본 환경 skill 목록 (loop, schedule)
linked:
  - R01-X-saas-flag-inventory
  - R02-X-anchor-check
  - R02-X-local-execution-matrix
saas_flag: true
notes: |
  1차 6건 + 2차 9건 = 누적 15건. 1차 항목 (QuantConnect, Bloomberg, Datadog, LangSmith, Pushover, OTel SaaS backends)과 중첩 2건 (LangSmith, Datadog) — 2차에서 재확인.
---

# R02-X-saas-flag-inventory: Round-02 신규 SaaS-FLAG

## 2차 라운드 신규 식별 9건

| # | 항목 | 발견 teammate / digest | 카테고리 | 대체 / 정책 |
|---|---|---|---|---|
| 1 | `mcp__claude_ai_Figma__*` (Anthropic cloud connector) | PI A6 | Claude Code MCP connector | `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제. 자동매매 세션 차단. |
| 2 | `mcp__claude_ai_Gmail__*` | PI A6 | Claude Code MCP connector | 동상. SMTP 로컬 대안. |
| 3 | `mcp__claude_ai_Google_Calendar__*` | PI A6 | Claude Code MCP connector | 동상. 일정은 로컬 SQLite + ICS. |
| 4 | `mcp__claude_ai_Notion__*` | PI A6 | Claude Code MCP connector | 동상. Markdown 로컬. |
| 5 | `mcp__claude_ai_Google_Drive__*` | PI A6 | Claude Code MCP connector | 동상. 로컬 FS / NAS. |
| 6 | `mcp__ide__*` (executeCode / getDiagnostics) | PI A6 | IDE 통합 (Claude Code 내장) | [LOCAL-PARTIAL] — IDE-Claude Code 통신 자체는 로컬, 모델 호출은 SaaS. |
| 7 | **Claude Code `/schedule` skill** (remote agent / cloud routine) | AR A1 | Anthropic 인프라 실행 | **read-only 작업만 허용**. 거래 의사결정/주문 금지. |
| 8 | **LangSmith** (cloud lock-in) | AR A6, EM A2 | LLM observability SaaS | **Langfuse self-host로 대체**. |
| 9 | **Datadog** (agent + SaaS) | AR A6 | Metric observability SaaS | **Prometheus + Grafana 로컬 대체**. |

## 1차 라운드와 중첩되거나 재확인된 항목

| 1차 항목 | 2차 처리 |
|---|---|
| LangSmith | 재확인 + Langfuse self-host 권장 (Langfuse는 MIT, Postgres+Clickhouse) |
| Datadog | 재확인 + Prometheus+Grafana 로컬 대체 |
| Pushover cloud | [LOCAL-PARTIAL] 인정 + ntfy self-host 우선 권장 |

## Anthropic API · Claude Code 자체의 본질적 SaaS 면적 (PRD 노출 명시 필요)

| 컴포넌트 | LOCAL 태그 | 노출 범위 |
|---|---|---|
| Claude API (모든 모델 호출) | [LOCAL-BLOCKED] + SaaS-FLAG | Anthropic 클라우드 추론. 추론 비용·rate limit 노출. |
| Prompt caching | [LOCAL-BLOCKED] | Anthropic 캐시 인프라. |
| 1M context | [LOCAL-BLOCKED] | API tier 의존. |
| `mcp__claude_ai_*` connectors | [LOCAL-BLOCKED] + SaaS-FLAG | **Anthropic 인프라에서 connection origination**. |
| `/schedule` skill | [LOCAL-BLOCKED] | Anthropic 측 cron 실행. |
| Telegram bot API | [LOCAL-PARTIAL] | 클라이언트 로컬, 메시지 Telegram 서버 경유. |

## 사용 가능한 외부 의존 (PRD 허용 목록 후보)

다음은 anchor ②와 가용성의 본질적 긴장 인정 하에 PRD에 명시할 후보:

| 외부 의존 | 사유 | 노출 범위 |
|---|---|---|
| Anthropic API | LLM 추론 핵심 | prompt + completion |
| Telegram Bot API | 알림 (모바일 push) | 알림 메시지 |
| 브로커 API (KIS, Alpaca, IBKR) | 주문 실행 | 주문·계좌 |
| 시장 데이터 (FMP, Polygon, Finnhub) | 시세·뉴스 | 종목 코드 |
| NTP | 시간 동기화 | — |
| IANA tz database | DST·timezone | — |
| OCSP/CRL | TLS handshake | — |

## 자기 점검

### 1층위 — 누락 확인
- ToolSearch에 노출된 모든 `mcp__claude_ai_*` 도구군 점검.
- Anthropic skill 목록의 `/schedule`은 명시 식별.
- 1차 인벤토리와 중첩 항목 (LangSmith, Datadog) 재확인.

### 2층위 — 정책 적용 시 무너지는 가정
- `ENABLE_CLAUDEAI_MCP_SERVERS=false`로 막아도 다른 분석·보조 세션에서 Gmail/Calendar 사용 시 무의식적 호출 위험 → 세션별 정책 분리 필요.
- LangSmith·Datadog 대체 (Langfuse·Prometheus self-host)가 운영 부담 ↑ — 1인 운영자 시간 budget 검토.

### 3층위 — 다루지 못한 면적
- Claude Code IDE 통합 (`mcp__ide__*`) 정확한 데이터 흐름 — round-02b 보충.
- 외부 의존 허용 목록의 사용자 동의 절차 (한국 자본시장법 측면) — round-04 후보.
- Plugin marketplace SaaS 면적 — `strictKnownMarketplaces` 설정 검증 필요.
