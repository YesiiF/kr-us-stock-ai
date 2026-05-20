---
id: R03-X-saas-flag-inventory
round: 3
teammate: X
axis_id: X
axis_name: Round-03 SaaS-FLAG 인벤토리 — 신규 식별 0건, 누적 정책 재확인
canonical_axis: safety-gates
kind: crosscut
inventory_type: saas-flag
covers_teammates: [WS, OC, SH, VQ, SR]
item_count: 0  # 신규 식별
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  3차 라운드(코딩·구현 기술)에서 신규 식별된 SaaS-FLAG 항목.
  round-01(6건) + round-02(9건) 누적 15건 인벤토리에 추가될 항목 있는가.
sources: []
linked:
  - R01-X-saas-flag-inventory
  - R02-X-saas-flag-inventory
saas_flag: true
notes: |
  Round-03 신규 식별 0건. 5 teammate 모두 round-02 누적 SaaS-FLAG 인벤토리를
  그대로 인용·재확인. 트레이딩 핵심 경로(주문/SOT/시크릿/로그)에서 누적 15건
  모두 차단 정책 유지. 일부 도구는 보조 경로(EOD 분석·저널 사본 동기화)
  에서 LOCAL-PARTIAL 인정 가능.
---

# R03-X-saas-flag-inventory: Round-03 SaaS-FLAG (신규 식별 0건)

## 3차 라운드 신규 식별

없음. 5 teammate 모두 round-02 누적 인벤토리(15건)를 인용하며, 본 차수의
코딩·구현 패턴 결정에서 신규 SaaS-FLAG 항목 도입 없이 모든 권장안이
구성 가능함을 확인.

## 누적 인벤토리 재확인 (15건)

### Round-01 식별 (6건) — round-03 적용 정책

| 항목 | round-03 정책 |
|---|---|
| QuantConnect cloud backtest | [LOCAL-BLOCKED]. 로컬 vectorbt/Lean CLI local mode 권장 (round-04 결정). |
| Bloomberg Terminal API | [LOCAL-BLOCKED]. FMP/Finnhub/Polygon 로컬 API + KIS/EDGAR 직접 호출로 대체. |
| Datadog SaaS | [LOCAL-BLOCKED]. Prometheus + Grafana 로컬 (R02-AR-A6). |
| LangSmith cloud | [LOCAL-BLOCKED]. Langfuse self-host (MIT, Postgres+Clickhouse). |
| Pushover cloud | [LOCAL-PARTIAL]. ntfy self-host 우선 권장. SH `notification-router` skill에서 desktop toast = [LOCAL-OK] 우선. |
| OpenTelemetry SaaS backends | [LOCAL-BLOCKED]. OTel collector 로컬 + Jaeger/Tempo self-host. |

### Round-02 신규 식별 (9건) — round-03 적용 정책

| 항목 | round-03 정책 |
|---|---|
| `mcp__claude_ai_Figma__*` | 트레이딩 핵심 경로 제외. UI 디자인 작업 무관. |
| `mcp__claude_ai_Gmail__*` | 트레이딩 결정 경로 제외. SMTP 로컬 대안. |
| `mcp__claude_ai_Google_Calendar__*` | 트레이딩 결정 경로 제외. 일정은 로컬 SQLite + ICS. |
| `mcp__claude_ai_Notion__*` | **저널 사본 동기화만 허용** (선택). 결정은 로컬 Markdown. SH §B.3 명시. |
| `mcp__claude_ai_Google_Drive__*` | 트레이딩 결정 경로 제외. 로컬 FS / NAS. |
| `mcp__ide__*` (executeCode / getDiagnostics) | [LOCAL-PARTIAL]. IDE-Claude Code 통신 로컬, 모델 호출 SaaS. 개발 단계만, 운영 trading 워크플로우 제외. |
| Claude Code `/schedule` cloud routine | **read-only 작업만 허용**. 거래 의사결정·주문 발행 금지. AR-A1 인용. OC §A1.2 적용. |
| LangSmith | round-01과 중첩 — Langfuse self-host 권장. |
| Datadog | round-01과 중첩 — Prometheus+Grafana 로컬. |

### Anthropic API 본질적 SaaS 면적 (PRD 노출 명시 필요)

| 컴포넌트 | LOCAL 태그 | round-03 적용 |
|---|---|---|
| Claude API 모델 호출 (Opus/Sonnet/Haiku) | [LOCAL-BLOCKED] + [SaaS-FLAG] | 본 시스템 작동 필수. PRD §16 "Anthropic API는 모델 추론 only"로 노출. |
| Prompt caching (cache_control) | [LOCAL-BLOCKED] | Anthropic 캐시 인프라. LM-A7 5분 TTL. |
| 1M context | [LOCAL-BLOCKED] | API tier 의존. task당 fresh session 권장으로 의존도 감소. |
| Claude Code Max 5x/20x 구독 | [LOCAL-BLOCKED] | OAuth + cloud. 모델 호출 의존 그대로. |

## 보조 채널 (LOCAL-PARTIAL 허용 범위)

본 차수 5 teammate 가 보조 채널로 인정한 도구 (트레이딩 결정 경로 외):

| 도구 | 사용 범위 | 위치 |
|---|---|---|
| Telegram bot | 사용자 알림 outbound only (kill-switch alert 등) | SH G19 notification-router, R02-AR-A7 |
| Desktop notification (Windows toast / macOS NC) | OS-native, primary 알림 | SH G19, [LOCAL-OK] |
| `mcp__claude_ai_Notion__*` | **저널 사본 동기화 only** (사용자 옵션) | SH §B.3 |
| Telegram bot (다른 채널) | (telegram MCP 연결 끊김 — 본 세션 confirmed) | 일시 불가 |

## 정책 종합 (PRD §16 LOCAL 정책으로 흘러갈 결론)

1. **트레이딩 결정 경로** (workflow.md → orchestrator → screener → risk-gate → order → journal): 모든 도구 [LOCAL-OK] 강제. 누적 SaaS-FLAG 15건 차단.
2. **모델 추론**: Anthropic API 의존 명시적 노출 ([SaaS-FLAG] 표기 단, 본 시스템 작동 필수).
3. **관측·모니터링**: Prometheus + Grafana + Langfuse self-host (LangSmith/Datadog 금지).
4. **알림**: Desktop toast primary + Telegram bot 선택. Pushover SaaS 회피.
5. **백테스트**: 로컬 vectorbt/Lean CLI (QuantConnect cloud 금지).
6. **저널 사본**: Notion 동기화 사용자 옵션 (필수 아님). 결정 SOT 자체는 로컬.
7. **OpenAI·Gemini 연동** (round-04에서 본격): 사용자 합의 — "Claude Code CLI 내부 호출만" — API key 방식 금지.

## 검증 hook 통합 권장

`setup_init.py` (이미 존재) 에 본 차수 발견 항목 추가 검증:
- (a) SOT 경로가 cloud sync 폴더 (OneDrive/iCloud/Dropbox) 안에 있으면 경고/거부.
- (b) `mcp__claude_ai_*` 트레이딩 핵심 경로 호출 패턴 검출 시 차단.
- (c) `/schedule` 으로 등록된 routine 이 SOT 쓰기 권한 가지면 차단.

(a) 는 SR §파킹로트 8 에 명시. (b) (c) 는 OC §파킹로트 7 + SH §A1.4 OPS 패턴.
