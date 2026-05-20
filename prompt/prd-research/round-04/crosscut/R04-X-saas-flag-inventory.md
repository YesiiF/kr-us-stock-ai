---
id: R04-X-saas-flag-inventory
round: 4
teammate: X
axis_id: X
axis_name: Round-04 SaaS-FLAG 인벤토리 — 신규 식별 1건 + 누적 정책 재확인
canonical_axis: safety-gates
kind: crosscut
inventory_type: saas-flag
covers_teammates: [BI, DI, LI, AI, OI]
item_count: 1  # 신규 식별 (Gemini ToS 위반)
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  4차 라운드(외부 연동)에서 신규 식별된 SaaS-FLAG 항목. round-01(6) + round-02(9) +
  round-03(0) 누적 15건 + 신규 1건 = 16건 인벤토리.
sources: []
linked:
  - R01-X-saas-flag-inventory
  - R02-X-saas-flag-inventory
  - R04-LI-full
saas_flag: true
notes: |
  Round-04 신규 식별 1건: Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY] —
  Google 2026-04 ToS enforcement 로 신규 카테고리 도입. 기술적 차단이 아닌 정책 차단.
---

# R04-X-saas-flag-inventory: Round-04 SaaS-FLAG (신규 1건, 누적 16건)

## 4차 라운드 신규 식별 1건

| # | 항목 | 발견 teammate | 카테고리 | 차단 사유 | 대체 정책 |
|---|---|---|---|---|---|
| 1 | **Gemini CLI oauth-personal 우회 호출** | LI A2/A4 | LLM CLI 우회 | **[LOCAL-BLOCKED-POLICY]** — Google 2026-04 ToS enforcement, third-party CLI 의 Gemini OAuth 재사용 = 계정 정지 위험 | (a) 옵션 A 채택 시 Gemini 미사용, (b) 옵션 C round-05 Vertex AI API key 의지 변경 검토 |

**신규 카테고리 도입**: `[LOCAL-BLOCKED-POLICY]` — vendor ToS 위반으로 인한 차단. 기존 `[LOCAL-BLOCKED]` (기술적 불가능) 와 구분.

## 사용자 escalation 결정 (옵션 A 채택)

| 시나리오 | 처리 |
|---|---|
| OpenAI Codex 우회 호출 (codex-plugin-cc 공식) | [LOCAL-PARTIAL] 인정 — 사용자 ChatGPT 구독 인증 |
| Anthropic Claude Code 본체 | [LOCAL-PARTIAL] 인정 — 호스트 CLI |
| Gemini CLI oauth-personal 우회 | **[LOCAL-BLOCKED-POLICY]** — 옵션 A 채택으로 차단 |
| Gemini Vertex AI API key | [LOCAL-BLOCKED] — 사용자 의지 (API key 금지) — 단 round-05 의지 변경 검토 |
| OpenAI API key 직접 호출 | [LOCAL-BLOCKED] — 사용자 의지 |

## 누적 인벤토리 재확인 (15건 → 16건)

### Round-01 식별 (6건) — round-04 정책 재확인

| 항목 | round-04 정책 |
|---|---|
| QuantConnect cloud backtest | [LOCAL-BLOCKED] 재확인. DI 가 vectorbt/Lean CLI local mode 권장. |
| Bloomberg Terminal API | [LOCAL-BLOCKED] 재확인. DI 가 FMP/Polygon/Finnhub + 직접 호출로 대체. |
| Datadog SaaS | [LOCAL-BLOCKED] 재확인. OI 가 Prometheus + Grafana 로컬. |
| LangSmith cloud | [LOCAL-BLOCKED] 재확인. OI 가 Langfuse self-host 권장. |
| Pushover cloud | [LOCAL-PARTIAL] 재확인. OI 가 ntfy self-host 우선. |
| OpenTelemetry SaaS backends | [LOCAL-BLOCKED] 재확인. OI 가 Tempo/Jaeger self-host. |

### Round-02 식별 (9건) — round-04 정책 재확인

| 항목 | round-04 정책 |
|---|---|
| `mcp__claude_ai_Figma__*` | [LOCAL-BLOCKED] 재확인. BI/OI 명시. |
| `mcp__claude_ai_Gmail__*` | [LOCAL-BLOCKED] 재확인. |
| `mcp__claude_ai_Google_Calendar__*` | [LOCAL-BLOCKED] 재확인. |
| `mcp__claude_ai_Notion__*` | [LOCAL-BLOCKED] 재확인 (저널 사본 동기화만 [LOCAL-PARTIAL]). |
| `mcp__claude_ai_Google_Drive__*` | [LOCAL-BLOCKED] 재확인. |
| `mcp__ide__*` (executeCode/getDiagnostics) | [LOCAL-PARTIAL] 재확인 — 운영 trading 워크플로우 제외. |
| Claude Code `/schedule` cloud routine | [LOCAL-PARTIAL] 재확인 — read-only 작업만. |
| LangSmith (중첩) | [LOCAL-BLOCKED] 재확인. |
| Datadog (중첩) | [LOCAL-BLOCKED] 재확인. |

### Anthropic API 본질적 SaaS 면적 (재확인)

| 컴포넌트 | LOCAL 태그 | round-04 적용 |
|---|---|---|
| Claude API 모델 호출 | [LOCAL-BLOCKED] + [SaaS-FLAG] | LI / OI 인정 — 본 시스템 작동 필수, PRD §10/§16 명시 |
| Prompt caching | [LOCAL-BLOCKED] | OI 인정 |
| 1M context | [LOCAL-BLOCKED] | LI 인정 — task당 fresh session 권장 |
| Claude Code Max 구독 | [LOCAL-BLOCKED] | LI 인정 |

## 외부 endpoint 정책 (LOCAL-PARTIAL 정의 확장)

Round-04 에서 broker / data / Telegram 등 외부 endpoint 다수 확인. 본 시스템은 **endpoint cloud + key/library local** 케이스를 [LOCAL-PARTIAL] 로 인정:

| 카테고리 | 예 | LOCAL 태그 | 근거 |
|---|---|---|---|
| Broker API endpoint | KIS / Alpaca / IBKR | [LOCAL-OK] | broker = trading party, anchor ② SaaS 정의 외 |
| Data endpoint | DART / SEC EDGAR / FMP / Polygon / Finnhub | [LOCAL-PARTIAL] | endpoint cloud, key/lib local |
| Macro endpoint | FRED / BOK ECOS | [LOCAL-PARTIAL] | 동일 |
| Telegram Bot API | api.telegram.org | [LOCAL-PARTIAL] + [SaaS-FLAG] | 외부 fault domain, 옵션 |
| LLM cloud API | Anthropic / OpenAI / Gemini | [LOCAL-BLOCKED] for API key / [LOCAL-PARTIAL] for subscription CLI | 정책 + 사용자 제약 |

## 정책 종합 (PRD §16 LOCAL 정책 입력)

1. **트레이딩 결정 경로**: 누적 16 SaaS-FLAG 차단. broker/data endpoint 는 [LOCAL-PARTIAL] 인정.
2. **모델 추론**: Anthropic [SaaS-FLAG] (불가피) + Codex 옵션 [LOCAL-PARTIAL] + Gemini [LOCAL-BLOCKED-POLICY].
3. **관측·모니터링**: Langfuse self-host + Prometheus + Grafana 로컬 (LangSmith/Datadog 금지).
4. **알림**: Desktop primary + Telegram 선택 + ntfy self-host (Pushover 회피).
5. **백테스트**: 로컬 vectorbt/Lean CLI (QuantConnect cloud 금지).
6. **저널 사본**: Notion 동기화 사용자 옵션 (필수 X). 결정 SOT 로컬.
7. **OpenAI 구독 CLI 우회** (codex-plugin-cc): [LOCAL-PARTIAL] 사용자 ChatGPT 구독 활용.
8. **Gemini**: 차단 (옵션 A). round-05 Vertex AI API key 의지 변경 검토 옵션 C 보존.

## 검증 hook 통합 권장 (round-04 추가)

`setup_init.py` (이미 존재) + `block_destructive_commands.py` 확장:
- (a) Gemini CLI 호출 패턴 detect 시 차단 (ToS 위반 자동 방어).
- (b) OpenAI/Gemini/Anthropic API key 환경변수 detect 시 경고 (사용자 의지 위반).
- (c) `mcp__claude_ai_*` 트레이딩 핵심 경로 호출 시 차단 (round-02 정책).
- (d) `/schedule` SOT 쓰기 권한 detect 시 차단 (round-02 정책).
- (e) Cloud sync 폴더 (OneDrive/iCloud/Dropbox) 내 SOT 또는 시크릿 detect 시 차단 (round-04 AI/SR 보강).
- (f) Telegram bot outgoing message 에 output_secret_filter.py 사전 적용 (round-04 AI).
