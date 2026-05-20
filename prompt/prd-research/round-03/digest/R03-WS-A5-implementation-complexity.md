---
id: R03-WS-A5-implementation-complexity
round: 3
teammate: WS
axis_id: A5
axis_name: 구현 복잡도 비교 (Authoring / Orchestrator / Predictability / Debuggability)
canonical_axis: pipeline-unit  # 다축
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §구현 복잡도 분석"
  - "Branch 1.2 §구현 복잡도 분석"
  - "Difference 8 (File size and review surface)"
tradeoffs:
  - "Authoring 비용 (1.1 낮음) vs Orchestrator 비용 (1.2 낮음)"
  - "예측 가능성 (1.2 높음) vs Replanning 유연성 (1.1 높음)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  두 branch 의 구현 복잡도가 4개 차원 (작성 / 오케스트레이터 / 예측 / 디버깅)
  에서 어떻게 정량 비교되는가.
sources: []
linked:
  - R03-WS-full
  - R03-WS-A1-workflow-style
saas_flag: false
notes: |
  본 axis는 Phase 3 시나리오 (Full-Defensive / Balanced / Rapid-Prototype)
  비용 추정의 직접 입력.
---

# WS A5 — Implementation Complexity Comparison

## 4 차원 정량 비교표

| 차원 | Branch 1.1 Declarative | Branch 1.2 Procedural |
|---|---|---|
| **Authoring difficulty** | **Low** — 도메인 전문가가 goals + acceptance predicates 작성. 어떤 subagent 가 있는지·parallelism 어떻게 구현할지 몰라도 가능. workflow.md = 계약서. | **High** — 모든 subagent 이름, schema ID, script path, FSM state, Saga compensation 알아야 함. 도메인 전문가 + 엔지니어링 지원 필요. 3 task ≈ 150 lines. |
| **Orchestrator config complexity** | **High** — capability matching, DAG construction, cycle detection, subagent dispatch, fork decision, schema validation, retry-with-feedback, replanning, decision logging, SOT writes, PreCompact dump. **Planning agent**. | **Low** — parser + runner + validator. 로직 대부분 workflow file + cited scripts. 기존 `workflow-template.md` infrastructure 이미 지원. |
| **Probability of unexpected behavior** | **High** — LLM planning 비결정성 (R02-AT-A6: Claude API seed 미지원). 동일 workflow.md 가 매 실행마다 다른 DAG 산출. 자본 위험. | **Low** — 동일 script + 동일 input = 동일 execution graph. LLM 비결정성 within-step 만 (structured-output 으로 boundary). Idempotent re-run 쉬움. |
| **Debuggability when step fails** | **Medium** — plan-trace logs 필요. "intent → orchestrator interpretation → subagent dispatch → output" 사슬이 길어 root cause 가 어디서든 가능. pACS log + decision log 필수. | **High** — 정확한 agent, input path, verification predicate, retry count 모두 disk 에. step N 실패 = 단일 step 재실행으로 재현. GitHub Actions / Airflow 모델. |

## 파일 크기 정량 비교 (3 task 기준)

| Metric | 1.1 (3 tasks) | 1.2 (3 tasks) |
|---|---|---|
| Lines | ~60 | ~150 |
| Code reviewer time per step | low | medium |
| Authoring tools needed | template + capability registry doc | template + agent registry + schema registry + script registry |

**10-15 step daily workflow 추정:**
- 1.1: ~250 lines (workflow.md), orchestrator 가 80% runtime logic.
- 1.2: ~700 lines (workflow.md), runtime 은 기계적.

## Replay / reproducibility

```diff
# Branch 1.1 — replay attempt
- run again with same workflow.md + same SOT initial state
- orchestrator may produce a different DAG (LLM non-determinism)
- → results not bit-exact reproducible

# Branch 1.2 — replay
+ run again with same workflow.md + same SOT initial state
+ same step order, same agent dispatch, same inputs
+ within-step LLM still non-deterministic, but bounded by schema
+ → results idempotent at workflow-graph level (still LLM-noisy at outputs)
```

→ trade journal / postmortem 용도로 **1.2 가 실질적으로 유용**.

## Phase 3 시나리오 비용 추정 입력

본 axis 가 Phase 3 시나리오의 구현 시간 추정에 활용:
- **Full-Defensive** (1.2 + 모든 단계): 8-12주 — workflow.md 700 lines + Saga lib + FSM inspector
- **Balanced** (1.2 backbone + 1.1 pocket): 4-6주 — workflow.md 500 lines + 핵심 Saga
- **Rapid-Prototype** (1.1 우세 + 1.2 주문 단계만): 1-2주 — workflow.md 150 lines + 주문 단계 Saga

## 권장 (PRD §4 + §18 입력)

- 사용자 자본 ≥₩50M / 운영 안정성 절대 → 1.2 strict (Full-Defensive)
- 자본 ₩10-50M / 1인 운영자 → **1.2 backbone + 1.1 pocket** (Balanced default)
- 자본 < ₩10M / paper trading → 1.1 우세 (Rapid-Prototype, KIS dedup SQLite 필수)

상세 시나리오 정의는 [[R03-X-phase234-synthesis]] 참조.
