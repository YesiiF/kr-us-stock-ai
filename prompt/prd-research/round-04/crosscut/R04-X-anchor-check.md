---
id: R04-X-anchor-check
round: 4
teammate: X
axis_id: X
axis_name: Round-04 ABSOLUTE ANCHOR 점검 결과
canonical_axis: safety-gates
kind: crosscut
inventory_type: anchor-check
covers_teammates: [BI, DI, LI, AI, OI]
item_count: 3
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  본 차수의 ABSOLUTE ANCHOR ①(품질) / ②(로컬 실행 불변, OpenAI/Gemini 구독 CLI 추가 제약) /
  ③(승인 후 산출) 각각에 대해 5 teammate 산출물이 위반 없이 작성됐는가.
sources: []
linked:
  - R04-BI-full
  - R04-DI-full
  - R04-LI-full
  - R04-AI-full
  - R04-OI-full
saas_flag: false
notes: |
  Anchor ② 위반 0건. Anchor ② 추가 제약 (OpenAI/Gemini CLI 내부 호출만) 은 LI 가
  ToS 충돌을 발견하여 사용자 escalation → 옵션 A 채택으로 해결.
---

# R04-X-anchor-check: Round-04 ABSOLUTE ANCHOR 점검

## Anchor ① — 품질 절대우선

| Teammate | 공식 문서 인용 | 의사 코드/구조 | 실패 모드 + 복구 | LOCAL 태그 | 합격 |
|---|---|---|---|---|---|
| BI | 50+ 공식 repo/docs (KIS open-trading-api, alpaca-py, ib_async, kiwoom-restful, LS REST 등) | 5 broker MCP wrapper sketch + KIS bracket simul + dedup pattern | broker reject code matrix + circuit breaker + Saga compensation | 6 broker × LOCAL 태그 + `mcp__claude_ai_*` BLOCKED | ✅ |
| DI | 13+ source 공식 docs (FRED ToU, FMP pricing, Polygon pricing, Finnhub rate, SEC EDGAR 10/s ban policy 등) | per-source endpoint + auth + schema + cache pattern | rate limit budget + Polygon Advanced vs Finnhub WS 비교 + yfinance fragility flag | 30+ source LOCAL 매트릭스 | ✅ |
| LI | 8 sources (codex-plugin-cc repo, Gemini CLI ToS, gemini-cli enforcement 사례, Anthropic 정책 변경 등) | Codex CLI 호출 패턴 + 로컬 LLM (Ollama/vLLM) 패턴 + bypass 메커니즘 3종 | Gemini ToS 위반 → 계정 정지 시나리오 + 옵션 A/B/C/D | LOCAL 매트릭스 + Gemini [LOCAL-BLOCKED-POLICY] | ✅ |
| AI | 16+ sources (sops + age + YubiKey 문서, keyring readthedocs, KIS 포털, IBKR ToS, LaunchDaemon docs, Win Task Scheduler S4U 등) | sops 설정 + secrets.sops.yaml 구조 + decryption hook + keyring wrapper | macOS LaunchDaemon 차단 + Win S4U credential 손실 + 5분 응급 revoke runbook + DR 30분 RTO | 시크릿 종류 × 저장소 × LOCAL 매트릭스 | ✅ |
| OI | 25+ sources (Langfuse v3 self-host, Prometheus Last9, Loki tutorial, win11toast, ntfy, python-telegram-bot, Alertmanager Telegram k8s 등) | docker-compose 6+ 컨테이너 + Python exporter + workflow_exporter.py + Telegram bot 전체 코드 | Langfuse OOM-kill 위험 + Clickhouse 메모리 + Telegram CN governance + Focus Assist 차단 | LOCAL 매트릭스 (cloud vs self-host vs minimal) | ✅ |

→ Anchor ① 위반 0건. 모두 공식 문서 + 의사 코드 + 실패 모드 + LOCAL 매트릭스 4 요소 충족.

## Anchor ② — 로컬 실행 불변 (OpenAI/Gemini 추가 제약 포함)

| 항목 | 5 teammate 적용 여부 |
|---|---|
| 모든 선택지 [LOCAL-OK/PARTIAL/BLOCKED] 태그 | ✅ 5/5 |
| LOCAL-BLOCKED 근거 명시 | ✅ 5/5 |
| 트레이딩 핵심 경로 SaaS 의존 차단 | ✅ 5/5 |
| Cloud sync 폴더 (OneDrive/iCloud) 시크릿/SOT 금지 명시 | AI ✅, OI ✅ |
| Anthropic API [SaaS-FLAG] 명시 (불가피) | 5/5 |
| `mcp__claude_ai_*` BLOCKED | BI ✅, OI ✅ |
| **OpenAI Codex 구독 CLI 우회 호출만 [LOCAL-PARTIAL]** | LI ✅ — codex-plugin-cc 공식 |
| **OpenAI API key 직접 호출 [LOCAL-BLOCKED]** | LI ✅ |
| **Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY]** | LI ✅ — 신규 식별 |
| **Gemini API key 직접 호출 [LOCAL-BLOCKED]** | LI ✅ |
| 외부 dead-man receiver BLOCKED | OI ✅ |
| LangSmith / Datadog cloud BLOCKED | OI ✅ — round-02 재확인 |

**Anchor ② 추가 제약 (사용자 합의) 처리**:
- 사용자 의지: OpenAI + Gemini 모두 구독 CLI 호출만, API key 금지
- 조사 결과: **OpenAI Codex 우회 = 공식 가능, Gemini 우회 = ToS 위반**
- 처리: 사용자 escalation → 옵션 A 채택 (Codex add-on, Gemini 차단)
- 신규 [LOCAL-BLOCKED-POLICY] 카테고리 도입 — vendor ToS 위반으로 인한 차단

→ Anchor ② 위반 0건. 신규 SaaS-FLAG 1건 (Gemini CLI oauth-personal 우회) 식별 + 차단.

## Anchor ③ — 승인 후 산출

| 산출물 | 위치 | 형식 |
|---|---|---|
| 5 teammate raw 보고서 | `round-04/raw/R04-*-full.md` | verbatim 보존 |
| 5 teammate digest | `round-04/digest/R04-*-A*-*.md` | teammate × axis 추출 |
| 종합 결론 (A/B/C + Phase 2/3/4) | `round-04/crosscut/R04-X-phase234-synthesis.md` | 선택지·근거·트레이드오프 |
| PRD.md 본문 | (없음) | anchor ③ 정신 유지 |
| Gemini escalation 결정 적재 | `_round-meta.yaml` + 본 crosscut | 옵션 A 채택 명시 |
| round-05 + 02b + 06 + 04b 후보 | `R04-X-axes-introduced.md` §C | 사전 정의만 |

→ Anchor ③ 위반 0건. 사용자 escalation 정상 처리.

## 자기 점검 3층위

### 1층위 (사실 확인)

본 차수 산출이 슬래시 명령의 "외부 연동 축" 범위와 일치하는가:
- BI broker 6종 연동 ✅
- DI 시장 데이터 30+ 소스 ✅
- LI LLM 다중 벤더 연동 ✅
- AI 시크릿 관리·인증·DR ✅
- OI 관측·알림 인프라 ✅

→ 5/5 일치.

### 2층위 (구조 분석)

본 결과로 PRD §10 외부 연동 섹션 구성 시 무너질 지점:
- (i) BI MCP wrapper 실제 paper trading 검증 미수행 → PR 시 회귀 테스트 의무.
- (ii) DI BOK ECOS / KRX OTP / 키움 REST 정확 사양 일부 미확정 → round-04b 후속.
- (iii) LI Codex burn rate 실측 미실시 → 운영 1개월 후 retrospective.
- (iv) AI YubiKey firmware update 정책 별도 SOP 필요.
- (v) OI Anthropic Claude Code 자체 OTel export 부재 — 본 워크플로우 코드만 trace 가능.

### 3층위 (역방향 점검 — 다루지 않은 것)

본 차수가 다루지 않은 외부 연동 축:
1. **자본시장법 audit trail 보존** (자동주문 5년) — round-05 법·규제
2. **개인정보 국외이전** (Telegram 트레이딩 메타데이터) — round-05
3. **KR 양도세 + W-8BEN + qualified dividend 자동화** — round-05 세무
4. **다중 PC 동기화 (노트북 + 데스크탑) 환경별 시크릿 매니지먼트** — AI 가 부분 다룸, 본격은 round-04b
5. **NUC/N100 mini-PC obs 서버 비용·전력 ROI** — OI 가 언급, 미정량
6. **OpenAI Codex 사용량 ChatGPT 구독 한도** — LI 가 언급, 실측 미실시
7. **broker IP allowlist + 동적 IP/DDNS 자동화** — BI 가 언급, 한국 broker 정책 정독 필요
8. **멀티 account (개인 + ISA + 법인) dedup namespace 확장** — BI 파킹 P-6
9. **Gemini Vertex AI API key 합법 경로 비용 모델** — 사용자 의지 변경 시 round-05

이 9개 항목은 본 차수 범위 외이지만 PRD §10 작성 시 명시적 "본 PRD 다루지 않음" 또는
"후속 round 에서 다룸" 으로 표기 필요.
