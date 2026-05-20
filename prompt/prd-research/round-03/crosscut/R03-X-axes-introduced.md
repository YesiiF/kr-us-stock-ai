---
id: R03-X-axes-introduced
round: 3
teammate: X
axis_id: X
axis_name: Round-03 신규 도입 canonical axis 및 round-04 전달 사항
canonical_axis: scenario-landscape  # 다축
kind: crosscut
inventory_type: axes-introduced  # 신규 slug
covers_teammates: [WS, OC, SH, VQ, SR]
item_count: 18  # 신규 canonical 후보
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-03에서 5 teammate × 37 digest 가 새로 도입한 코딩·구현 layer 의
  canonical axis 후보 정리. `_meta/axes-taxonomy.md` 의 round-03 매핑 입력.
  round-04 외부연동에 전달할 미해결 사항도 함께 정리.
sources: []
linked:
  - R02-X-new-research-candidates
  - R01-X-parking-lot-merged
  - R03-WS-full
  - R03-OC-full
  - R03-SH-full
  - R03-VQ-full
  - R03-SR-full
saas_flag: false
notes: |
  본 인벤토리는 `_meta/axes-taxonomy.md` 의 "코딩·구현 (round-03에서 도입)"
  카테고리 신규 추가 입력. round-04 발주 시 본 문서의 "round-04 전달 사항"
  절을 그대로 사용.
---

# R03-X-axes-introduced: Round-03 신규 canonical axes + round-04 전달

## A. 본 차수에서 도입된 canonical axes (코딩·구현 카테고리)

`_meta/axes-taxonomy.md` 의 "### 코딩·구현 (round-03에서 도입)" 절에 추가될 항목.

### A.1 Workflow Script layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `workflow-script-style` | workflow.md 스타일 spectrum | Declarative(intent + exit) vs Procedural(step + agent + I/O + verification) |
| `task-definition-format` | Task 정의 포맷 | goal-manifest vs ordered-step + 의존성 표현 + fork/join marker |
| `exit-criteria-evaluation` | Exit criteria 평가 | predicate vocabulary(produced/covers/quantitatively/consistent_with/human_attested) + Pydantic/Python evaluator |
| `workflow-orchestrator-split` | Orchestrator–workflow split rule | CLAUDE.md(정책) vs workflow.md(목표) 경계, autonomy bounds |

### A.2 Orchestration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `orchestration-pattern` | 오케스트레이션 패턴 (Claude Code 제약 기준) | Centralized(R02-AT-A3 5/5) vs file-mediated swarm — direct agent messaging 불가 |
| `subagent-isolation-strategy` | Subagent 격리 전략 | `isolation: worktree` vs `context: fork` + nested 불가 + 단방향 회신 |
| `task-graph-runner` | Task graph 실행기 | claim-based pull + dependency resolution + 3-source completion verification |
| `fork-session-usage` | `/fork-session` 사용 패턴 | 시나리오 분기 + 결과 회수(file polling) + parent 불변 |

### A.3 Skills & Hooks layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `skill-catalog-strategy` | Skill 카탈로그 전략 | General-purpose vs Workflow-specific + 4-Layer hybrid |
| `skill-listing-budget` | Skill listing budget 관리 | 1% (~2K @200K context) 한계 + `paths:` 스코핑 + description 1,536 char cap |
| `hook-event-mapping-domain` | Hook event domain 매핑 | 트레이딩 도메인 hook 17개 매핑 + exit 2 강제 + 30s timeout |
| `slash-command-design` | Slash command 디자인 | command-as-workflow-entry + argument-hint + allowed-tools 좁히기 |

### A.4 Verification layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `verification-layer` | 5계층 검증 분류 | V0 Existence / V1 Schema / V2 Property / V3 Semantic / V4 Judge / V5 Regression |
| `blast-radius-classification` | Blast-radius 분류 | BR-5(실주문)/BR-4(decision)/BR-3(screener)/BR-2(summary)/BR-1(cache) |
| `judge-bias-controls` | Judge bias 통제 | self-preference / position / verbosity / multi-judge κ 회피 |
| `retry-budget-escalation` | 재시도 예산 + escalation | RB1-RB3 + ULW I-3 + DLQ + HITL escalation |

### A.5 State & Recovery layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `state-file-schema` | SOT 파일 스키마 | state.yaml + outputs/ + checkpoints/ + JSONL journal + Parquet tick-cache + dedup.sqlite |
| `fsm-transitions-declaration` | FSM transition 선언 | transitions.yaml + guards + forbidden + Saga compensation |
| `saga-compensation-trading` | 트레이딩 Saga 보상 | 부분 복구 수용 + 슬리피지 한계 인정 + HITL escalation |
| `client-side-idempotency-dedup` | 클라이언트 측 idempotency | broker idempotency 미지원 → SQLite WAL 5초 윈도우 + deterministic key |

### A.6 메타 패턴 (5 영역 공통)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `hybrid-layered-architecture` | 4-Layer 하이브리드 메타 패턴 | "검증된 인프라(고전 5 패턴) 위에 modern agentic" — R02-AT-A7 §5. 5 영역 모두 독립 재발견 |

## B. 본 차수 teammate × axis 매핑 (axes-taxonomy.md 입력)

### Round-03 axis ID → canonical 매핑

| teammate | round-03 ID | round-03 이름 | canonical_axis |
|---|---|---|---|
| WS | A1 | Workflow.md 스타일 spectrum (Declarative vs Procedural) | `workflow-script-style` |
| WS | A2 | Task 정의·의존성·fork/join 표현 | `task-definition-format` |
| WS | A3 | Exit criteria + verification predicates | `exit-criteria-evaluation` |
| WS | A4 | Orchestrator role + CLAUDE.md/workflow.md split | `workflow-orchestrator-split` |
| WS | A5 | 구현 복잡도 비교 (1.1 vs 1.2) | `pipeline-unit` (다축) |
| WS | A6 | 한계·반증 사례 | `safety-gates` (다축) |
| WS | A7 | Hybrid 패턴 H-1/H-2/H-3 | `hybrid-layered-architecture` |
| OC | A1 | 오케스트레이션 패턴 (Centralized vs Distributed) | `orchestration-pattern` |
| OC | A2 | Subagent 디스패치·격리 전략 | `subagent-isolation-strategy` |
| OC | A3 | Task Management System 활용 (claim-pull/3-source 검증) | `task-graph-runner` |
| OC | A4 | `/fork-session` 시나리오 분기 + 결과 회수 | `fork-session-usage` |
| OC | A5 | Agent Teams 활용 + EXPERIMENTAL 한계 | `multi-teammate` |
| OC | A6 | SOT writer 정책 + file-mediated handoff | `data-persistence-sot` (다축) |
| OC | A7 | 4-Layer 하이브리드 아키텍처 | `hybrid-layered-architecture` |
| SH | A1 | Skill 카탈로그 (general 20 vs specific 24) | `skill-catalog-strategy` |
| SH | A2 | SKILL.md frontmatter (paths/disable-model-invocation/description) | `skill-system` |
| SH | A3 | Listing budget 관리 | `skill-listing-budget` |
| SH | A4 | Hook event 매핑 + script sketch | `hook-event-mapping-domain` |
| SH | A5 | Hook chain 패턴 (in-script vs file-touch) | `hooks-mapping` (다축) |
| SH | A6 | Custom slash command 디자인 | `slash-command-design` |
| SH | A7 | 4-Layer hybrid + DNA inheritance | `hybrid-layered-architecture` |
| VQ | A1 | 5계층 검증 분류 (V0-V5) | `verification-layer` |
| VQ | A2 | Blast-radius 분류 (BR-1 to BR-5) | `blast-radius-classification` |
| VQ | A3 | Strict 정책 구현 | `verification-layer` (다축) |
| VQ | A4 | Selective 정책 + sampling judge | `verification-layer` (다축) |
| VQ | A5 | HITL + circuit breaker + kill-switch | `safety-alignment-theory` (다축) |
| VQ | A6 | Judge bias 통제 + 로컬 Qwen3 대안 | `judge-bias-controls` |
| VQ | A7 | Workflow-level + regression | `system-regression-test` |
| VQ | A8 | 비용·FP/FN + Risk-proportional hybrid | `hybrid-layered-architecture` |
| SR | A1 | SOT 스키마 (state.yaml + outputs + checkpoints) | `state-file-schema` |
| SR | A2 | 3-매체 분리 (file/JSONL/Parquet/SQLite) | `data-persistence-sot` (다축) |
| SR | A3 | File-based state (5.1 접근) | `state-file-schema` (다축) |
| SR | A4 | Structured FSM (5.2 + transitions.yaml) | `fsm-transitions-declaration` |
| SR | A5 | Resume from disk + integrity check | `failure-recovery` (다축) |
| SR | A6 | Saga compensation + idempotency | `saga-compensation-trading` |
| SR | A7 | KIS SQLite dedup + circuit breakers | `client-side-idempotency-dedup` |
| SR | A8 | Hybrid control/data plane + AgenticWorkflow inheritance | `hybrid-layered-architecture` |

## C. Round-04 (외부 연동) 전달 사항

본 차수 5 teammate 가 round-04 (외부 연동) 에서 깊이 다뤄야 한다고 명시한 항목:

### C.1 브로커 API

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-1 | KIS OpenAPI 정확한 idempotency 한계 (5초 윈도우 외 패턴) | SR A7, R02-AR-A5 | High |
| 04-2 | Alpaca / IBKR / KIS / LS native brackets / OCO / stop-loss 지원 매트릭스 | OC A1.4, SR A6 | High |
| 04-3 | 키움 OpenAPI+ REST 성숙도 + 64bit Python | R01-X #8 미해결 | High |
| 04-4 | Lean CLI KRX 데이터셋 지원 | R01-X #9 미해결 | Med |
| 04-5 | IBKR Gateway 24/7 가동 부담 (전력·재부팅) | R01 파킹 E1 | Med |
| 04-6 | 옵션 체인 라이선스 (Polygon 유료, OPRA 비용) | R01 파킹 E2 | Low |
| 04-7 | 이베스트/키움 OpenAPI+ Win32 COM 의존 격리 | R01 파킹 E3 | Med |
| 04-8 | Polygon WebSocket $79/월 vs Finnhub free WS | R01 파킹 E4 | Med |
| 04-9 | vectorbt PRO 라이선스 (OSS 후 검증 도입) | R01 파킹 E5 | Low |
| 04-10 | 일부 브로커 고정 IP 등록 요구 (ISP·NAT) | R01 파킹 E6 | Med |

### C.2 데이터 소스

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-11 | DART (전자공시시스템) API rate limit + 로컬 캐싱 | SH §B.2 | High |
| 04-12 | SEC EDGAR XBRL feed 통합 코드 패턴 | SH §B.2 | Med |
| 04-13 | FMP / Polygon / Finnhub LOCAL 태그 + 비용 매트릭스 | R02 미커버 | High |
| 04-14 | yfinance 안정성 + 대체 (Stooq, Tiingo) | SH §G.4 | Med |
| 04-15 | KRX 직접 다운로드 (KOSPI/KOSDAQ EOD) 자동화 | SE A3 미해결 | Med |
| 04-16 | 환율·국제유가·금 데이터 일관 소스 | SH §B.4 | Low |

### C.3 LLM 연동 (사용자 합의 적용)

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-17 | **OpenAI 구독 계정의 Claude Code CLI 내부 호출 방식** (사용자 확정: API key 미사용) | 사용자 합의 | High |
| 04-18 | **Gemini 구독 계정의 Claude Code CLI 내부 호출 방식** | 사용자 합의 | High |
| 04-19 | Codex CLI / Gemini CLI / MCP 우회 방식 (현재 Claude Code 직접 통합 부재 시) | 사용자 합의 | High |
| 04-20 | 로컬 LLM (Ollama/vLLM) 의 MCP tool use 통합 (R02-LM 후보) | R02-02b-11 | Med |

### C.4 인증·보안

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-21 | KIS access_token 자동 갱신 (24h TTL) hook | OC §A1.4 | High |
| 04-22 | Alpaca API key OS keychain 통합 (R02-AR-A2 LaunchDaemon 한계) | OC §파킹 8 | Med |
| 04-23 | OAuth flow for OpenAI/Gemini CLI 구독 인증 (브라우저 쿠키 vs API token) | 사용자 합의 | High |
| 04-24 | 시크릿 백업 (sops + age YubiKey 2부) — broker key 포함 | SR A8 | High |

### C.5 통신 인프라

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-25 | Self-built KIS stdio MCP 우선순위 (broker 중 first) | OC §파킹 6 | High |
| 04-26 | Alpaca stdio MCP 구현 (Python SDK 기반) | OC §파킹 6 | High |
| 04-27 | IBKR TWS Gateway 로컬 deploy + python ib-async | OC | Med |
| 04-28 | stdio MCP auto-reconnect supervisor (R02-PI-A6 한계) | SH G16 | High |
| 04-29 | 분산 추적 (cross-broker order tracking) | R02-X new candidate | Med |

### C.6 알림·관측

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 04-30 | Telegram bot 본 채널 활성화 (현재 telegram MCP 끊김) | SH G19 | Low (선택) |
| 04-31 | Langfuse self-host docker-compose 정확한 deploy | VQ A6 | High |
| 04-32 | Prometheus + Grafana 로컬 dashboard 템플릿 | R02 미커버 | Med |

## D. Round-02b (Claude Code 미해소 사양) 추가 후보

본 차수에서 발견된 round-02b 후보 (round-02에서 식별된 18개에 추가):

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 02b-19 | `PostToolUseFailure` 이벤트 정확한 semantics (PostToolUse 와 구분) | SH §파킹 8 | **High** — 주문 응답 hook 등록에 직결 |
| 02b-20 | `FileChanged` 이벤트 Windows 안정성 | SH §파킹 13 | Med |
| 02b-21 | Skill `context: fork` 옵션 정확한 사양 | SH §파킹 9 | Med |
| 02b-22 | `disableSkillShellExecution` managed flag 영향 | SH §파킹 11 | Med |
| 02b-23 | Claude Code 동시 subagent 실행 cap | OC §파킹 2 | Med |
| 02b-24 | Configurable compaction threshold (GitHub #34202) | SH §파킹 14 | Low (외부 진행) |
| 02b-25 | Parallel tool use 실패율 5-15% 자체 측정 | OC §파킹 4 | High |

## E. Round-05 (이론·법규) 추가 후보

| ID | 항목 | 출처 |
|---|---|---|
| 05-1 | FSM mid-flight migration 절차 (transitions.yaml 변경) | SR §파킹 9 |
| 05-2 | Per-symbol FSM (idle→watching→entered→exit) 도입 ROI | SR §파킹 1 |
| 05-3 | Guard DSL 표준 (AST whitelist vs YAML 구조화) | SR §파킹 2 |
| 05-4 | HITL latency budget (BR-5 30분 / BR-4 1h / BR-3 4h) | VQ §파킹 3 |
| 05-5 | Sampling rate 자동 조정 (Thompson bandit) | VQ §파킹 2 |
| 05-6 | Surprise audit 빈도 (BR-2 task 무작위 강제 V4) | VQ §파킹 12 |
| 05-7 | Backtest-paper-live gap 임계 (R02-EM-A6) 운영 정착 | VQ §파킹 9 |
| 05-8 | Translation 검증 layer 통합 (T1-T9 + V0-V5) | VQ §파킹 13 |

## F. INDEX.md 매트릭스 갱신 후 round-04 발주 시 사용

본 문서의 C, D, E 항목을 round-04, round-02b, round-05 각각의
`source_question` 입력으로 그대로 사용 권장.
