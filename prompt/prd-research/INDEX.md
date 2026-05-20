# PRD Research Index

> 한국 + 미국 주식 AI 투자 시스템(로컬 Claude Code 기반)의 PRD 작성을 위한 다차수 심층조사 저장소.
> 본 INDEX는 차수·teammate·축 매트릭스의 진입점이다. 새 조사가 들어올 때마다 갱신한다.

## 운영 원칙 (변경 금지)

1. **로컬 실행 불변**: orchestration·SOT·시크릿·로그는 사용자 PC에만 거주. 외부 API의 로컬 호출은 허용. SaaS 호스팅 가정 발견 시 즉시 `_meta/SaaS-FLAG.md` 또는 round별 `crosscut/RXX-X-saas-flag-inventory.md`에 기록·표시.
2. **PRD 본문 작성 금지**: 본 저장소는 조사 자료만 담는다. PRD 본문은 별도 위치.
3. **raw와 digest 분리**: raw는 teammate 원본 보고서 verbatim. digest는 teammate × axis 추출. crosscut은 cross-teammate 인벤토리(결론 단정 아님, 사실 정리).
4. **확장 규칙**: 새 조사 차수는 `round-NN/` 폴더로 추가. 같은 구조(raw / digest / crosscut + `_round-meta.yaml`) 재사용.

## 조사 차수 매트릭스

| 차수 | 상태 | 종류 | teammate 수 | digest 파일 수 | 생성 시점 |
|---|---|---|---|---|---|
| round-01 | ✅ 완료 | 광범위 1차 조사 (PRD 방향 도출용) | 4 (WA, SE, OA, SS) | 23 | 2026-05-17 |
| round-02 | ✅ 완료 | 기술·이론 축 심층조사 | 5 (PI, LM, AT, AR, EM) | 41 | 2026-05-17 |
| round-03 | ✅ 완료 | **코딩·구현 기술 축 심층조사** | 5 (WS, OC, SH, VQ, SR) | 37 | 2026-05-19 |
| round-04 | ✅ 완료 | **외부 연동 기술 축 심층조사** (KIS·키움·Alpaca·IBKR·LS / DART·SEC·FMP·Polygon·Finnhub / Anthropic·Codex·로컬 LLM / sops·YubiKey·OS keyring / Langfuse·Prom·Telegram) | 5 (BI, DI, LI, AI, OI) | 34 | 2026-05-19 |
| round-05 | ⬜ 미실행 | (예정: 법·세·규제 + Gemini Vertex AI 의지 변경 검토) | - | - | - |
| round-02b | ⬜ 후보 | (보완: Claude Code 미해소 사양 + 도메인 fine-tune — round-03/04 누적 25+ 후보) | - | - | - |
| round-04b | ⬜ 후보 | (보조: KIS WebSocket H0STCNI0 / 키움 REST 정확 사양 / BOK ECOS rate / yfinance 마이그레이션 — 10 항목) | - | - | - |
| round-06 | ⬜ 후보 | (이론 보충: 인과·bandit·security·평가 빈틈 + per-symbol FSM ROI + Guard DSL) | - | - | - |

**round-03 재정의 (2026-05-19)**: 사용자 슬래시 시퀀스 (`/01-1-research`) 의 3차 = 코딩·구현 기술 결정에 따라 기존 "round-03: 외부 연동" 계획이 round-04 로 시프트. round-04 신규 = 외부 연동, round-05 신규 = 법·세·규제. round-06 (이론 보충) = 기존 round-05 재명명.

**round-04 결정 (2026-05-19)**: LI 영역에서 **Gemini CLI oauth-personal 우회 = Google 2026-04 ToS 위반** 발견 → 사용자 escalation 옵션 A 채택 (Codex add-on, Gemini 차단, round-05 Vertex AI API key 의지 변경 검토). 신규 LOCAL 카테고리 `[LOCAL-BLOCKED-POLICY]` 도입.

round-02b·04b·06는 round-02/03/04 산출에서 식별된 후속 후보이며 사용자 승인 후 진행 (round-02/crosscut/R02-X-new-research-candidates.md + round-03/crosscut/R03-X-axes-introduced.md §D-E + round-04/crosscut/R04-X-axes-introduced.md §C-F).

## teammate 식별자

본 저장소에서 사용하는 표준 약어:

| 약어 | 풀네임 | 역할 | 도입 차수 |
|---|---|---|---|
| WA | Workflow Architect | 워크플로우 구조 설계 | round-01 |
| SE | Scenario Explorer | 사용 시나리오 지형 스캔 | round-01 |
| OA | Operator Analyst | 사용자 행동·운용성 분석 | round-01 |
| SS | Sustainability Strategist | 지속 운영·확장·관찰가능성 | round-01 |
| PI | Platform-Internals Investigator | Claude Code 플랫폼 자체 사양·한계 | round-02 |
| LM | LLM-Stack & Tool-Calling Analyst | 모델·추론·도구호출·구조화 출력·라우팅·RAG | round-02 |
| AT | Agent-Theory Expert | 오케스트레이션·플래닝·메모리·고전 원칙·안전 정렬 | round-02 |
| AR | Automation-Runtime Engineer | 스케줄링·샌드박싱·실패복구·관측·재해복구 | round-02 |
| EM | Evaluation-Methodology Specialist | 에이전트/LLM/트레이딩 평가·승급 게이트·회귀 테스트 | round-02 |
| WS | Workflow Script Architect | workflow.md 구조 (Declarative vs Procedural) | round-03 |
| OC | Agent Orchestration Coder | orchestrator-subagent 패턴 (Centralized vs Distributed) | round-03 |
| SH | Skills & Hooks Developer | Skill 카탈로그 / Hook 매핑 / Custom commands (General vs Specific) | round-03 |
| VQ | Verification & Quality Coder | 5계층 검증 + Blast-radius (Strict vs Selective) | round-03 |
| SR | State & Recovery Coder | SOT 스키마 + FSM (File-Based vs Structured FSM) | round-03 |
| BI | Broker Integration Specialist | 6 broker (KIS/Alpaca/IBKR/키움/LS) — stdio MCP vs vendor lib | round-04 |
| DI | Data Integration Specialist | 30+ data source — Heavy cache vs On-demand | round-04 |
| LI | LLM Integration Specialist | Multi-LLM CLI 우회 vs Anthropic + 로컬 LLM | round-04 |
| AI | Authentication & Security Integration | sops + age vs OS keychain (Hybrid) | round-04 |
| OI | Observability & Notification Integration | Langfuse self-host vs Minimal (file + SQLite + Telegram) | round-04 |
| X | Crosscut (cross-teammate 정리 단위) | SaaS-FLAG / unverified / parking-lot / anchor-check 등 | (모든 차수 공통) |

차후 추가될 가능성 있는 teammate(미예약, 발생 시 신규 약어 부여):
- LA — Legal/Tax Analyst (round-05 신규)
- RA — Risk Auditor

## 조사 축 분류 체계

`_meta/axes-taxonomy.md` 참조. round별 축 ID는 그 round 내부에서만 유효(차수별 축이 다를 수 있음). cross-round 비교는 `_meta/axes-taxonomy.md`의 canonical axes로 매핑한다. round-02에서 신규 canonical 30개 추가됨 (플랫폼·기술 / 에이전트 이론 / 자동화 런타임 / 평가·검증 4 카테고리). round-03에서 신규 canonical 18개 추가 (코딩·구현 카테고리). round-04에서 신규 canonical 20개 추가 (외부 연동 카테고리 — Broker / Data / LLM / Auth / Observability + 신규 메타 LOCAL-BLOCKED-POLICY).

## 디렉토리 트리

```
prd-research/
├── INDEX.md                          (← 이 파일)
├── _meta/
│   ├── schema.md                     모든 파일 공통 frontmatter 정의
│   ├── axes-taxonomy.md              조사 축 분류 체계 + canonical 매핑
│   └── naming-convention.md          파일명 규칙
├── round-01/
│   ├── _round-meta.yaml              1차 조사 메타
│   ├── raw/                          teammate 원본 보고서 verbatim
│   ├── digest/                       teammate × axis 정제 요약
│   └── crosscut/                     cross-teammate 인벤토리 (사실 정리)
├── round-02/
│   ├── _round-meta.yaml              2차 조사 메타 (기술·이론 축)
│   ├── raw/                          5명 teammate 원본 보고서 (PI/LM/AT/AR/EM)
│   ├── digest/                       41개 axis 정제 요약
│   └── crosscut/                     5개 인벤토리 (anchor·SaaS·LOCAL 매트릭스·fact 검증·신규 후보)
├── round-03/
│   ├── _round-meta.yaml              3차 조사 메타 (코딩·구현 기술 축)
│   ├── raw/                          5명 teammate 원본 보고서 (WS/OC/SH/VQ/SR)
│   ├── digest/                       37개 axis 정제 요약
│   └── crosscut/                     5개 인벤토리
├── round-04/
│   ├── _round-meta.yaml              4차 조사 메타 (외부 연동 기술 축)
│   ├── raw/                          5명 teammate 원본 보고서 (BI/DI/LI/AI/OI)
│   ├── digest/                       34개 axis 정제 요약
│   └── crosscut/                     5개 인벤토리 (anchor + SaaS-FLAG + LOCAL 매트릭스 + axes-introduced + Phase 2/3/4 통합)
└── round-NN/ ...                     이후 차수
```

## round-01 핵심 진입점

- `round-01/_round-meta.yaml` — 1차 조사 전체 메타
- `round-01/raw/R01-{WA,SE,OA,SS}-full.md` — 4명 원본 보고서
- `round-01/crosscut/R01-X-anchor-check.md` — Anchor ② 점검 결과(violations 없음 확인)
- `round-01/crosscut/R01-X-saas-flag-inventory.md` — 차단해야 할 SaaS 도구 목록 (6건, round-02에서 추가 식별 별도 파일)
- `round-01/crosscut/R01-X-unverified-facts.md` — PRD 작성 전 검증 필요 사실 9항 (round-02에서 #3~#7 verified 표시로 갱신)
- `round-01/crosscut/R01-X-assumptions-needed.md` — 사용자에게 받아야 할 정보 12항
- `round-01/crosscut/R01-X-parking-lot-merged.md` — 4 teammate 파킹 로트 통합 (round-02 처리 항목 차수 표에 기록됨)

## round-02 핵심 진입점

- `round-02/_round-meta.yaml` — 2차 조사 전체 메타 (5 teammate, 41 axis, branch 쌍)
- `round-02/raw/R02-{PI,LM,AT,AR,EM}-full.md` — 5명 원본 보고서
- `round-02/digest/` — teammate × axis 41개 정제
  - PI: A1 hooks / A2 subagent-fork / A3 claudemd / A4 settings / A5 skill / A6 mcp / A7 compaction / A8 sandbox
  - LM: A1 pricing / A2 inference / A3 models / A4 tool-calling / A5 structured-output / A6 routing / A7 caching / A8 rag
  - AT: A1 paradigms / A2 planning-reflection / A3 multi-agent / A4 memory / A5 tool-theory / A6 determinism / A7 classical / A8 safety
  - AR: A1 scheduling / A2 process / A3 sandbox / A4 file-lock / A5 failure-recovery / A6 observability / A7 alerts / A8 disaster-recovery
  - EM: A1 benchmarks / A2 eval-frameworks / A3 llm-judge / A4 stat-foundations / A5 perf-metrics / A6 paper-to-live / A7 regression-test / A8 trust-metrics / A9 meta-cost
- `round-02/crosscut/R02-X-anchor-check.md` — Anchor ② 점검 (`mcp__claude_ai_*` SaaS-FLAG 신규 확정 + `/schedule` cloud routine 식별)
- `round-02/crosscut/R02-X-saas-flag-inventory.md` — 2차 신규 식별 SaaS-FLAG 인벤토리 (1차 6건과 별도)
- `round-02/crosscut/R02-X-local-execution-matrix.md` — 모든 선택지의 LOCAL-OK/PARTIAL/BLOCKED 종합 매트릭스
- `round-02/crosscut/R02-X-cross-round-fact-verification.md` — 1차 미해결 #1~#9 검증 결과 (#3~#7 verified)
- `round-02/crosscut/R02-X-new-research-candidates.md` — 2차에서 새로 식별된 후속 조사 후보 20개 (round-02b/03/04/05 분류)

## round-03 핵심 진입점

- `round-03/_round-meta.yaml` — 3차 조사 전체 메타 (5 teammate, 37 axis, Phase 1+2+3+4 통합)
- `round-03/raw/R03-{WS,OC,SH,VQ,SR}-full.md` — 5명 원본 보고서 (verbatim)
- `round-03/digest/` — teammate × axis 37개 정제
  - WS (Workflow Script): A1 style / A2 task-definition / A3 exit-criteria / A4 orchestrator-claudemd-split / A5 implementation-complexity / A6 counter-examples / A7 hybrid-pattern
  - OC (Orchestration): A1 pattern / A2 subagent-isolation / A3 task-graph-runner / A4 fork-session-scenario / A5 agent-teams-limits / A6 sot-writer-policy / A7 hybrid-4layer
  - SH (Skills & Hooks): A1 catalog-strategy / A2 frontmatter / A3 listing-budget / A4 hook-event-mapping / A5 hook-chain / A6 slash-commands / A7 hybrid-4layer
  - VQ (Verification): A1 verification-layers (V0-V5) / A2 blast-radius (BR-1-5) / A3 strict-policy / A4 selective-policy / A5 hitl-circuit-killswitch / A6 judge-bias-controls / A7 workflow-regression / A8 risk-proportional-hybrid
  - SR (State & Recovery): A1 sot-schema-design / A2 3-media-separation / A3 file-based-state / A4 fsm-transitions / A5 resume-from-disk / A6 saga-compensation / A7 kis-dedup / A8 hybrid-control-data
- `round-03/crosscut/R03-X-anchor-check.md` — Anchor ①②③ 점검 (위반 0건)
- `round-03/crosscut/R03-X-saas-flag-inventory.md` — 신규 식별 0건, 누적 15건 재확인 정책
- `round-03/crosscut/R03-X-local-execution-matrix.md` — 코딩·구현 layer 도구 LOCAL 종합 (A-F 6 카테고리)
- `round-03/crosscut/R03-X-axes-introduced.md` — 신규 canonical axis 18 + round-04 전달 32 + round-02b 추가 7 + round-05 후보 8
- `round-03/crosscut/R03-X-phase234-synthesis.md` — Phase 2 4관점 토론 + Phase 3 3시나리오 + Phase 4 통합 + PRD 골격 권장 (anchor ③ 정신 보존)

## round-04 핵심 진입점

- `round-04/_round-meta.yaml` — 4차 조사 전체 메타 (5 teammate, 34 axis, Gemini escalation 결정)
- `round-04/raw/R04-{BI,DI,LI,AI,OI}-full.md` — 5명 원본 보고서 (BI/OI compressed verbatim, DI/LI/AI full verbatim)
- `round-04/digest/` — teammate × axis 34개 정제
  - BI (Broker): A1 survey / A2 mcp-wrapper-default / A3 vendor-lib-direct / A4 idempotency-matrix / A5 brackets-matrix / A6 mcp-supervisor / A7 hitl-broker
  - DI (Data): A1 source-matrix / A2 heavy-cache / A3 on-demand / A4 rate-cost-matrix / A5 replay-sourcing
  - LI (LLM): A1 subscription-cli-catalog / A2 multi-llm-bypass / A3 anthropic-local / A4 **gemini-tos-escalation** / A5 llm-role-mapping
  - AI (Auth & Security): A1 secret-inventory / A2 sops-age-yubikey / A3 os-keychain / A4 hybrid-storage / A5 token-rotation / A6 emergency-revoke / A7 secret-filter-extension / A8 dr-rpo-rto
  - OI (Observability): A1 metric-inventory / A2 langfuse-self-host / A3 prometheus-grafana / A4 loki-aggregation / A5 sqlite-html-dashboard / A6 telegram-standalone / A7 desktop-notification / A8 hitl-multi-channel / A9 stack-comparison
- `round-04/crosscut/R04-X-anchor-check.md` — Anchor ①②③ 점검 (위반 0건)
- `round-04/crosscut/R04-X-saas-flag-inventory.md` — **신규 1건 식별 (Gemini CLI ToS 위반 [LOCAL-BLOCKED-POLICY])**, 누적 16건
- `round-04/crosscut/R04-X-local-execution-matrix.md` — A-F 6 카테고리 매트릭스 (Broker / Data / LLM / Auth / Obs + 공통 BLOCKED 17건)
- `round-04/crosscut/R04-X-axes-introduced.md` — 신규 canonical 20 + round-05 10 후보 + round-04b 10 후보 + round-02b 5 추가 + round-06 8 후보
- `round-04/crosscut/R04-X-phase234-synthesis.md` — Phase 2 4관점 토론 + Phase 3 3시나리오 + Phase 4 통합 + PRD §10 골격 + Balanced default 권장

## 변경 이력

- 2026-05-17: 저장소 초기 생성 (round-01 적재).
- 2026-05-17: round-02 적재 (기술·이론 축 심층조사). teammate 5명 신규 도입 (PI/LM/AT/AR/EM). canonical axes 30개 추가. 1차 미해결 #3~#7 verified.
- 2026-05-19: round-03 적재 (코딩·구현 기술 축 심층조사). teammate 5명 신규 도입 (WS/OC/SH/VQ/SR). canonical axes 18개 추가. round-03 재정의 (외부연동 → round-04 시프트). Phase 2/3/4 통합 보관. round-04 전달 사항 32건 정리.
- 2026-05-19: round-04 적재 (외부 연동 기술 축 심층조사). teammate 5명 신규 도입 (BI/DI/LI/AI/OI). canonical axes 20개 추가. **사용자 escalation 결정 — Gemini CLI ToS 위반 발견 후 옵션 A 채택 (Codex add-on, Gemini 차단, round-05 Vertex AI 검토)**. 신규 LOCAL 카테고리 `[LOCAL-BLOCKED-POLICY]` 도입. round-05/04b/06 후보 33+ 정리.
