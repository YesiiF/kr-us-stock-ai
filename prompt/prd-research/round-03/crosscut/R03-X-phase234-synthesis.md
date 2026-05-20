---
id: R03-X-phase234-synthesis
round: 3
teammate: X
axis_id: X
axis_name: Round-03 Phase 2 (4관점 토론) + Phase 3 (3시나리오) + Phase 4 (통합) 압축 보관
canonical_axis: hybrid-layered-architecture
kind: crosscut
inventory_type: phase234-synthesis  # 신규 slug
covers_teammates: [WS, OC, SH, VQ, SR]
item_count: 4  # Phase 2 4관점 + Phase 3 3시나리오 + Phase 4 통합 + 권장 시나리오
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-03 5 teammate Phase 1 산출을 메인 스레드에서 종합한 Phase 2/3/4 결과
  보관. anchor ③ 정신 유지를 위해 "선택지·근거·트레이드오프" 형식으로 기록.
  PRD 본문 작성은 금지이며, 본 문서는 PRD 작성자가 진입 시 단일 입력으로 사용 가능.
sources: []
linked:
  - R03-WS-full
  - R03-OC-full
  - R03-SH-full
  - R03-VQ-full
  - R03-SR-full
  - R03-X-axes-introduced
  - R03-X-local-execution-matrix
saas_flag: false
notes: |
  본 문서는 Coding & Implementation Deep-Dive Framework 의 Phase 2-4 구조를
  따른다 (4관점 토론 + 3시나리오 + 통합). Phase 1 의 5 teammate × 2 branch
  병렬 탐색 결과는 각 raw + digest 에 보관.
---

# R03-X-phase234-synthesis: Phase 2 / 3 / 4 통합

## Phase 2 — 4개 관점별 토론 매트릭스

5개 영역(WS/OC/SH/VQ/SR) 결과를 4개 priority lens 로 cross-check.

### 2.A 표현력 우선 (Expression-first)

질문: "workflow.md 가 KR+US 일일 워크플로우를 충분히 정밀하게 표현하는가?"

| 영역 | 권장 |
|---|---|
| WS | **1.2 Procedural** — 각 단계 agent/input/output/verification/on_failure 명시 |
| OC | **Centralized + named subagents** — agent 이름이 workflow.md 에 명시 |
| SH | **specific skills + workflow commands** — 도메인 vocabulary 로 의도 명확 |
| VQ | **strict** — contract.yaml 에 schema·properties·rules·judge rubric 명시 |
| SR | **FSM (5.2)** — transitions.yaml + forbidden transitions 로 의도 명시 |

→ 표현력 우선 PRD: 모든 영역 strict / procedural / FSM 결집.

### 2.B 안정성 우선 (Stability-first)

질문: "자본·감사·재현성 절대 우선. 가장 적은 에러 surface 는?"

| 영역 | 권장 |
|---|---|
| WS | **1.2 Procedural + Saga compensation per step** — replanning 은 file edit |
| OC | **Centralized (Hierarchical, R02-AT-A3 5/5)** — parallel tool use 5-15% retry 흡수 |
| SH | **specific + `disable-model-invocation: true` (kr/us-order-router)** — 자동 호출 금지 |
| VQ | **strict (BR-5/4) + HITL 3대 절대 + circuit breaker + kill-switch** — R02-AT-A8 |
| SR | **FSM (5.2) with forbidden transitions + per-symbol FSM + KIS SQLite dedup** |

→ **본 PRD scope 의 default 노선**. 5/5 영역에서 strict/centralized/FSM 일치.

### 2.C 구현 속도 우선 (Speed-first)

질문: "1인 운영자가 가장 빨리 작동하는 MVP을 만들려면?"

| 영역 | 권장 |
|---|---|
| WS | **1.1 Declarative pocket 시작, 안정화 후 1.2 승격** |
| OC | **Centralized + 3-5 subagent 시작** — Teammate/Agent Teams 후순위 |
| SH | **General-purpose 일부 (sot-writer, journal-committer)만, domain-specific 점진** |
| VQ | **Selective (BR-5/4 strict, 나머지 V0/V1)** — 토큰·time 1/3 |
| SR | **5.1 File-based MVP, Saga/Order 단계만 점진 5.2 승격** |

→ Rapid-Prototype Phase 1→2→3 점진 강화 로드맵.

### 2.D 유지보수·확장성 우선 (Maintainability-first)

질문: "6개월 후 옵션·선물·해외 ETF 워크플로우 추가 시 가장 쉬운 패턴은?"

| 영역 | 권장 |
|---|---|
| WS | **1.2 Procedural template + 1.1 Declarative pocket** — template 재사용 |
| OC | **Centralized infrastructure + new specialist subagents** |
| SH | **General-purpose L2 인프라 + L3 specific 추가** — DNA 유전 극대화 |
| VQ | **Risk-proportional + BR retrospective (분기)** — 새 도메인 동일 정책 |
| SR | **FSM control plane 재사용 + transitions.yaml 만 새 workflow_kind 추가** |

→ 5/5 영역에서 "L2 infra + L3 domain" 동일 결론.

### 4-Discussion Branch 매트릭스 (합의도)

| 패턴 | 2.A 표현 | 2.B 안정 | 2.C 속도 | 2.D 유지 | 합의 |
|---|---|---|---|---|---|
| Procedural backbone (WS 1.2) | ✓ | ✓ | △ (template으로 완화) | ✓ | **4/4** |
| Declarative pockets (WS 1.1) for research | ✓ | △ | ✓ | ✓ | **4/4** (보조) |
| Centralized orchestration (OC 2.1) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| Distributed daemons (OC 2.2) for 24/7 | ✓ | ✓ | △ | ✓ | **4/4** (보조) |
| L2 general infra (SH 3.1) | ✓ | ✓ | △ | ✓ | **4/4** |
| L3 domain-specific (SH 3.2) | ✓ | ✓ | △ | ✓ | **4/4** |
| Risk-proportional verify (VQ hybrid) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| FSM control plane (SR 5.2) | ✓ | ✓ | △ | ✓ | **4/4** |
| File-based data plane (SR 5.1) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| HITL 3대 절대 (R02-AT-A8) | — | ✓ | ✓ | ✓ | **4/4** (불변) |

## Phase 3 — 3개 구현 시나리오 정량 비교

### 3.A Full-Defensive (모든 엣지 케이스 처리)

**철학**: "모든 실패 가능성에 대비. 자본 보호 절대 우선."

| 구성 요소 | 선택 |
|---|---|
| workflow.md | 1.2 Procedural + Saga compensation per step + FSM entry/exit state 명시 |
| Orchestration | Centralized + L1 distributed daemons (NSSM/systemd 24/7) + L4 `/fork` 시나리오 |
| Skills/Hooks | L2 general (9) + L3 specific (24) + L1 mixed hooks (~18) + commands (14) |
| Verification | Strict (BR-5/4 strict + multi-judge + HITL 3대) + drift 모니터 + 회귀 4 시나리오 replay |
| State | FSM 5.2 control + File 5.1 data + per-symbol FSM + KIS dedup + circuit breakers + Saga lib |

**총 구현량**: 코드 ~6000-9000줄 / 의존성 풀세트
**안정성**: 매우 높음. Knight Capital 급 사고 구조적 회피
**구현 기간**: 8-12주 (1인 part-time)
**토큰 일일**: +150-250%
**디버깅**: 매우 높음 (transition_log + handoff_log + 5계층 검증 로그)
**선택 조건**: 자본 ≥ ₩50M, 24/7 운영, 엔지니어링 충분

### 3.B Balanced (핵심만 방어) — **본 PRD scope default 권장**

**철학**: "비가역 경계만 엄격, 가역 분석은 실용적."

| 구성 요소 | 선택 |
|---|---|
| workflow.md | 1.2 Procedural backbone + 1.1 Declarative pocket (Pattern H-1) |
| Orchestration | Centralized + EOD-only daemon (시장 모니터 + idempotent 주문) — Agent Teams 미사용 |
| Skills/Hooks | L2 general (9) + L3 specific 핵심 ~12개 + 핵심 hook 12개 |
| Verification | Risk-proportional (BR-5/4 strict + HITL, BR-3 V0-V3 strict + V4 sample-0.20, BR-2/1 V0/V1) + 분기 retrospective |
| State | FSM 5.2 (ORDERED/COMPENSATING/HALTED만) + File 5.1 (나머지) + KIS dedup + circuit breaker (broker/data API) |

**총 구현량**: 코드 ~3000-5000줄 / 의존성 80%
**안정성**: 높음 (BR-5/4 strict와 동등)
**구현 기간**: 4-6주 (1인 part-time)
**토큰 일일**: +30-50%
**디버깅**: 중-상
**선택 조건**: 자본 ₩10-50M, 1인 운영자, EOD + 시장 알람 위주

### 3.C Rapid-Prototype (최소 구현, 빠른 검증)

**철학**: "먼저 돌아가는 것 확인, 점진적으로 견고하게."

| 구성 요소 | 선택 |
|---|---|
| workflow.md | 1.1 Declarative pocket 우세 + 1.2 Procedural은 주문 단계만 |
| Orchestration | Centralized only, 1-3 subagent, Teammate/distributed 미사용 |
| Skills/Hooks | L2 일부만 (sot-writer, journal-committer, secret-scanner, position-sizer) + L3 1-2개 + 핵심 hook 5-6개 |
| Verification | Selective 강도 (BR-4만 strict + HITL, BR-3 V0/V1, BR-2/1 V0) + 회귀 weekly |
| State | File-based 5.1 only, FSM 없음, Saga 인간 검토 대체, **KIS dedup SQLite 는 반드시 도입** |

**총 구현량**: 코드 ~1000-1800줄
**안정성**: 낮음 (수동 보완 필수)
**구현 기간**: 1-2주
**토큰 일일**: +0-15%
**디버깅**: 보통 (silent bug 위험)
**선택 조건**: 자본 < ₩10M, paper trading 중심, 향후 Balanced 승격 전제

### 시나리오 비교표

| 기준 | Full-Defensive | **Balanced** (권장) | Rapid-Prototype |
|---|---|---|---|
| 총 구현량 | ~7,500줄 | ~4,000줄 | ~1,400줄 |
| 안정성 | 매우 높음 | 높음 (BR-5/4 동등) | 낮음 (수동 보완) |
| 구현 기간 | 8-12주 | 4-6주 | 1-2주 |
| 토큰 일일 | +150-250% | +30-50% | +0-15% |
| 디버깅 | 매우 높음 | 중-상 | 보통 |
| 6개월 확장 비용 | 낮음 | 중간 | 높음 |
| LLM 의존도 | 낮음 | 낮음 (BR-5/4 judge만) | 중간 |
| HITL 3대 절대 | ✓ | ✓ | ✓ |
| Saga compensation | 자동 + 명시 | 주문 단계만 명시 | 인간 검토 대체 |
| 점진적 강화 | 이미 최대 | → Full-Defensive 6개월 후 가능 | → Balanced 2-3개월 후 가능 |

### 선택 로직

1. 자본 ≥ ₩50M / 사고 회복 어려움 / 운영 안정성 최우선 → **Full-Defensive**
2. **한국+미국 EOD AI 투자, 1인 운영자, 자본 ₩10-50M, 4-6주 가용 → Balanced** (본 PRD scope default)
3. 검증 단계 / paper trading / 빠른 피드백 → **Rapid-Prototype** (Balanced 승격 전제)

## Phase 4 — 통합 + 팀 서명

### 5개 영역별 권장 (Balanced 기준)

| 영역 | 권장 접근 | 핵심 근거 |
|---|---|---|
| Workflow Script | **Procedural backbone + Declarative pocket** | R02-AT-A6 결정성 5/5, R02-AT-A7 §5 |
| Agent Orchestration | **Centralized default + EOD daemon + `/fork` 시나리오** | R02-AT-A3 Swarm 거부, R02-AR-A2 24/7 |
| Skills & Hooks | **L2 general (9) + L3 specific (~12 우선)** | R02-PI-A5, R02-LM-A7, DNA 유전 |
| Verification | **Risk-proportional (BR-5/4 strict, BR-3 sampling, BR-2/1 light)** | R02-AT-A8 HITL 3대, R02-EM-A7 |
| State & Recovery | **FSM control + File data + KIS SQLite dedup** | R02-AR-A4/5/8, R02-AT-A7 5패턴 |

### 발견 사항

**예상보다 쉬운**:
- AgenticWorkflow 기존 인프라(`_context_lib.py`, `validate_*.py`, hook 13개) 90%+ 재사용 가능.
- `query_workflow.py` 가 워크플로우 관측 단일 진입점으로 충분.
- 부모의 `reviewer.md`/`fact-checker.md`/`translator.md` 패턴 자식에 그대로 통한다.

**예상보다 어려운**:
- KIS API idempotency 미지원 → 클라이언트 측 SQLite 5초 dedup 윈도우 + NULL response edge case.
- LLM 비결정성 → "결과 idempotency" 포기, "효과 idempotency" 만 보장.
- Skill listing budget 1% — 20+ 스킬은 `paths:` 스코핑 없으면 누락.
- PreCompact mid-run 에서 nested CLAUDE.md + skill body 손실. 다세션 (KST EOD + EST EOD) 영향 큼.

**현재 Claude Code 로 불가능 (LOCAL-BLOCKED)**:
- Subagent 간 direct messaging (R02-PI-A2 격리)
- Single session 24h+ (R02-PI-A7 + R02-AR-A2)
- LLM seed 결정성 (R02-AT-A6)
- Agent Teammate 24/7 backbone (R02-PI-A2 EXPERIMENTAL + lead SPOF)
- `mcp__claude_ai_*` connectors 결정 경로
- Cloud sync 폴더 내 SOT (R02-AR-A2/A4)
- Anthropic parallel tool use 신뢰 (5-15% 실패율, R02-LM-A4) → retry 필수
- LATS/GoT (R02-AT-A1 사례 부재)

**예상치 못한 가능성**:
- vLLM + XGrammar + Qwen3-32B 로컬이 V4 judge 충분 ([LOCAL-OK])
- `/fork-session` 시나리오 분기 + 결과 파일 회수 모더레이터 패턴
- BAML/Instructor wrapper 로 structured output 안정성 ↑
- AgenticWorkflow PreCompact hook + Knowledge Archive 트레이딩 critical state 영속에 그대로 적용
- Claude Code permission prompt 자체가 1차 HITL 채널

### 팀 서명

| Teammate | 충실도 | 근거 |
|---|---|---|
| WS Workflow Script Architect | 충실 | Procedural backbone이 기존 workflow-generator skill 인프라와 1:1, Declarative pocket으로 탐색 layer 보완 |
| OC Agent Orchestration Coder | 충실 | Centralized = Claude Code 격리 제약(R02-AT-A3)에 정합. 부모 DNA 유전 가능 |
| SH Skills & Hooks Developer | 충실 | L2 general이 DNA, L3 specific이 trigger 95%+. `paths:` + cache TTL 운영 가능 |
| VQ Verification & Quality Coder | 충실 | Risk-proportional이 HITL 3대 절대를 양보하지 않음. drift escalation 으로 selective 안전성 회복 |
| SR State & Recovery Coder | 충실 | FSM control + File data 직교 조합이 AgenticWorkflow 기존 인프라 90% 재사용 |

## PRD §골격 권장 (코딩·구현 축 반영)

| PRD 섹션 | 본 차수 결과 반영 |
|---|---|
| §1 시스템 개요 | round-01 시나리오 (SE) + round-03 4-Layer 아키텍처 (OC) |
| §3 절대 기준·DNA 유전 | CLAUDE.md 절대 기준 1/2/3 + soul.md §0 + R02-AT-A7 §5 |
| §4 시나리오 선택 | Balanced default + Rapid-Prototype Phase 1 → Balanced Phase 2 → Full-Defensive Phase 3 로드맵 |
| §5 Workflow Script | WS Pattern H-1 (Procedural backbone + Declarative pocket) |
| §6 에이전트 오케스트레이션 | OC 4-Layer (daemon + Centralized orchestrator + specialist subagents + `/fork`) |
| §7 Skills & Hooks 카탈로그 | SH 4-Layer (L2 9개 + L3 ~12개 + L1 hooks ~18 + L4 commands ~14) |
| §8 검증 (Verification) | VQ Risk-proportional + `contract.yaml` per task + V0-V5 5계층 + drift 자동 escalation |
| §9 상태·복구 | SR 하이브리드 (FSM control + File data) + AgenticWorkflow `_context_lib.py` 90% 재사용 |
| §11 안전 게이트·HITL | R02-AT-A8 3대 절대 + kill-switch + circuit breaker |
| §12 자율성 ramp | L0-L3 + 자동 강등 트리거 (R02-EM-A8) |
| §15 디렉토리 구조 | `state.yaml` + `outputs/` + `checkpoints/` + `transitions.yaml` + `journal/` + `tick-cache/` + `dlq/` + `dedup.sqlite` |
| §16 LOCAL 정책 | R03-X-local-execution-matrix + R03-X-saas-flag-inventory 통합 |
| §17 회귀·승급 게이트 | 4 시나리오 replay (2008-09/2020-02/2022-01/2024-08), schema rate ≥99%, paper-backtest gap ≤0.5, live-paper ≤25% |
| §18 점진적 강화 로드맵 | Phase 1 (1-2주 Rapid) → Phase 2 (4-6주 Balanced) → Phase 3 (8-12주 Full-Defensive) |

## PRD 가 반드시 명시해야 할 정량 임계

- L0~L3 ramp + 강등 트리거 (schema rate, ECE, live-paper divergence, 사용자 거부 횟수). R02-EM-A8.
- 재시도 예산: 글로벌 50회/run, task 당 max 3 (BR-5/4 max 2). R02-AR-A5 + ULW I-3.
- HITL 3대 절대: 신규 주문, 손절 변경, 사이즈 증액 — L3 양보 불가. R02-AT-A8.
- 회귀: schema rate ≥99%, paper-backtest gap ≤0.5, live-paper divergence ≤25%. R02-EM-A6/A7.
- 재해 복구: RPO 5분, RTO 30분, 분기 1회 mock drill. R02-AR-A8.
- 컨텍스트: task 당 fresh session, 24h+ 금지, PreCompact dump. R02-PI-A7.
- Kill-switch: 일일 PnL ≤ -2%, ECE > 0.15 (4주), κ < 0.4 (multi-judge), 사용자 3회 연속 거부.
- KIS dedup: SQLite WAL 5초 윈도우, deterministic key = sha256(workflow_id|task_id|attempt). R02-AR-A5.
- Skill body cap: 5K tokens/skill, 25K total, `paths:` 스코핑 강제. R02-PI-A5.
- CLAUDE.md: 메인 200 lines 미만, 정책 `@import`. R02-PI-A3.

## PRD 가 피해야 할 함정 (반증 사례 기반)

1. Verification 자체를 KPI화 금지 — Goodhart 함정. outcome(PnL, Brier) 과 cross-validate.
2. Self-Refine 매매 판단 적용 금지 — Huang 2024 (ICLR) oracle 없으면 정확도 하락.
3. Single session 24h+ 금지 — R02-AR-A2 환각 + R02-PI-A7 compaction.
4. Cloud sync 폴더 SOT 금지 — OneDrive/iCloud lock 무시 + -wal 미동기화.
5. Agent Teams 24/7 backbone 금지 — R02-PI-A2 EXPERIMENTAL + lead SPOF.
6. LLM seed 기반 결정성 가정 금지 — R02-AT-A6.
7. Worker-to-worker direct messaging 금지 — R02-PI-A2.
8. `/fork-session` 3개 동시 호출 신뢰 금지 — R02-LM-A4 5-15% 실패율.
9. Reflexion lesson 무비판 누적 금지 — regime tag + 90일 decay + outcome-based weighting.
10. Saga compensation 완전 복구 가정 금지 — R02-AT-A6/R02-AR-A5 슬리피지 한계.

## Round-04 (외부 연동) 전달 사항 → 별도 문서

`R03-X-axes-introduced.md` §C "Round-04 전달 사항" 절 참조 (32개 후보 항목).
