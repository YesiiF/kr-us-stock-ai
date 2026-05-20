---
id: R03-WS-A6-counter-examples
round: 3
teammate: WS
axis_id: A6
axis_name: 한계·반증 사례 (silent failure modes)
canonical_axis: safety-gates  # 다축
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §강점/한계/반증 사례"
  - "Branch 1.2 §강점/한계/반증 사례"
tradeoffs:
  - "Replanning 강점 vs phantom DAG edge 위험"
  - "Determinism 강점 vs verbosity 부담"
choices_count: 0  # 반증 사례 목록만
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  두 branch 가 silent 하게 실패하는 시나리오 — 즉 schema/exit_criteria 는 통과하지만
  실질적으로 잘못된 결과 산출. 자본·감사 위험으로 가장 중요한 발견.
sources: []
linked:
  - R03-WS-full
  - R02-AT-A2-planning-reflection
  - R02-AT-A6-determinism
  - R02-AT-A7-classical-principles
saas_flag: false
notes: |
  본 axis는 PRD §11 안전 게이트 / §17 회귀 게이트 작성 시 반드시 참조.
  4 + 4 = 8 개 반증 사례 모두 자본 위험 직결.
---

# WS A6 — Counter-Examples (Silent Failure Modes)

## Branch 1.1 Declarative 반증 사례 (4건)

### 1. Quiet capability gap
- 시나리오: workflow declares `capabilities: [options-greeks-modeling]`. 적격 subagent 없음.
- Failure: orchestrator picks closest match (`vcp-screener`) → nonsense scoring options.
- Exit criterion `produced(artifact)` 통과, `consistent_with` 도 schema 느슨하면 통과.
- 결과: **Silent fraud**.
- Mitigation: capability registry strict + exact-match required.

### 2. Stale regime lesson
- 시나리오: Reflexion lessons (`.claude/lessons.md`) "2024 bull, RSI>70 sells 무시".
  Orchestrator 가 2026 bear regime 에 그대로 적용.
- Failure: trade proposals all longs at top of bounce.
- Exit criteria 통과 (all schema-valid).
- 결과: **Regime poison**.
- Mitigation: regime tag + decay (R02-AT-A2 PRD 함의). Branch 1.1 이 lesson policy 를
  workflow.md 외부에 두어 hidden — 이게 위험.

### 3. Phantom DAG edge
- 시나리오: 두 task 가 `inputs: [eod_ohlcv]`. 하나는 KR slice, 하나는 US slice 의도.
  Semantic descriptor 모호 → 둘 다 merged artifact 에 실행.
- 결과: **Cross-contamination**.
- Mitigation: 더 엄격한 semantic descriptor (`kr_eod_ohlcv`, never `eod_ohlcv`).
  R02-AT-A7 Unix 함의: "natural language 입출력 시 composition ambiguity → JSON 강제".

### 4. PreCompact mid-run erasure
- 시나리오: KR EOD 16:00 KST, US EOD 06:00 KST 다음날. 같은 orchestrator session
  context > 150K mid-run, PreCompact strips 초기 결정.
- Failure: US 측 replan 시 KR 측 risk allocation 이미 소비됨 잊음.
- 결과: **Risk policy 위반**.
- Mitigation: per-market fresh session (R02-PI-A7 "task당 fresh session 안전").

## Branch 1.2 Procedural 반증 사례 (4건)

### 1. Schema-output drift
- 시나리오: step 3 `schema: vcp_candidates.schema.json`. Subagent 가 약간 다른 shape
  (extra field) 반환. Schema validation PASS (loose); downstream step 이 old shape
  기대 → garbage.
- Mitigation: schema 만으로는 부족, **field-level invariant 테스트** 필요
  (`validate_traceability.py` 패턴). R02-AT-A6: "schema 맞지만 값 거짓" 별도 검증.

### 2. Saga compensation non-commutative
- 시나리오: step 7 wrote position-marker; compensate = "revert position-marker".
  Step 8 이미 partial order broker 에 submit. Step 7 compensate 가 unsubmit 못함.
- 결과: **Trading Saga limit** (R02-AT-A6: 슬리피지로 완전 복구 불가).
- Procedural 의 honest 처리 — `compensate:` 라인이 author 에게 한계 노출.
  Declarative 는 이 위험을 숨김.

### 3. Forgotten parallel_group
- 시나리오: step 2 KR fetch, step 3 US fetch sequentially. 작성자가 parallel_group
  마킹 잊음.
- 결과: 정확성 OK, **opportunity-cost 손실** (KR/US session timing 이 proposal window
  벗어남).
- Mitigation: lint rule "두 consecutive steps 가 input/output 공유 안하면 parallel_group 제안".

### 4. CLAUDE.md compaction loses subagent registry pointer
- 시나리오: orchestrator session > 150K, PreCompact strips nested `.claude/agents/CLAUDE.md`.
  Workflow file 은 `@vcp-screener` 여전히 호출 가능 (on-demand read).
- Failure: cross-validation "is `@vcp-screener` 이 US small-cap 에 맞는 tool?"
  손실.
- 결과: **R02-PI-A7 warning 실현**.
- Mitigation: critical agent contracts main CLAUDE.md inline, not nested.

## 공통 패턴 — Silent fraud 의 특성

8건 모두에서 발견되는 패턴:
1. **schema/exit_criteria 는 통과** (L0 / V0 통과).
2. **의미적으로는 잘못됨** (V2 property / V3 semantic 미점검).
3. **인간 review 우회** (HITL 게이트 없음).
4. **자본 위험 또는 audit 위반** 결과.

→ **VQ A1 5계층 검증의 V2/V3/V4 가 본 위험의 직접 대책**. (cross-ref [[R03-VQ-A1-verification-layers]])

## 권장 (PRD §11/§17 입력)

- 모든 trading-critical step 에 V0~V3 + V4 sampling (또는 strict) 강제.
- regime tag + lesson decay 90일 의무 (Reflexion 적용 시).
- Semantic descriptor domain-prefixed 강제 (`kr_eod_ohlcv`).
- Saga compensation 의 "부분 복구" 한계 PRD §11 명시 (R02-AT-A6).
- Multi-market timing (KST + EST) 처리 = per-market fresh session.
- Forgotten parallel_group 자동 검출 lint = `validate_workflow.py` 확장.
- Critical CLAUDE.md 정책 inline 의무, nested 는 보조 매핑만.
