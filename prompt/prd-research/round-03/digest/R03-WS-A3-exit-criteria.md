---
id: R03-WS-A3-exit-criteria
round: 3
teammate: WS
axis_id: A3
axis_name: Exit criteria + verification predicate
canonical_axis: exit-criteria-evaluation
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §Exit criteria expression"
  - "Branch 1.2 §Exit criteria expression"
  - "Top 3 필수 구현 요소"
tradeoffs:
  - "Predicate vocabulary 일반성 vs evaluator 복잡도"
  - "LLM 평가 (covers/) vs 코드 평가 (quantitatively/produced/consistent_with)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Exit criteria 가 어떤 predicate vocabulary 로 표현되고 누가 어떻게 평가하나.
sources: []
linked:
  - R03-WS-full
  - R03-VQ-A1-verification-layers
  - R02-AT-A6-determinism
saas_flag: false
notes: |
  본 axis는 VQ A1 5계층 검증과 직접 연결. predicate vocabulary 는 양 branch
  동일, 평가 방법만 다름.
---

# WS A3 — Exit Criteria + Verification Predicates

## Predicate Vocabulary (양 branch 공통)

| Predicate | 의미 | 평가자 |
|---|---|---|
| `produced(artifact: X)` | 파일 존재 + schema-valid + ≥100 bytes (L0 Anti-Skip) | Python script |
| `quantitatively(metric: M, op: ≥/=, value: V)` | 정량 임계 비교 | Python eval (AST whitelist) |
| `consistent_with(other_artifact: Z)` | 상류 산출물과 cross-step trace | schema cross-ref + Python |
| `covers(domain: Y)` | semantic 도메인 coverage | LLM verifier subagent (@fact-checker) |
| `human_attested(via: /command-name)` | `(human)` 게이트 | 사용자 명시 응답 |

## 1.1 vs 1.2 평가 방법

| 차원 | 1.1 | 1.2 |
|---|---|---|
| Predicate 위치 | task `exit_criteria` 절 | step `verification` 체크리스트 (기존 패턴) |
| Evaluator | orchestrator가 predicate vocabulary 파싱 후 dispatch | 기존 `validate_*.py` 스크립트 가 evaluation |
| LLM 호출 여부 | covers/human_attested 만 LLM/human | 동일 |
| 실패 시 | orchestrator 재시도/replanning | `on_failure.retry` + Saga compensate |
| 기존 인프라 호환 | 신규 evaluator 필요 | `validate_workflow.py` W1-W8 1:1 |

## 결정성 분리 layer (R02-AT-A6 합치)

LLM 비결정성 vs 평가 결정성:
- **결정성 layer**: `produced`, `quantitatively`, `consistent_with` 는 Python 코드만.
- **비결정성 layer**: `covers` 는 verifier subagent 호출 + multi-judge κ 권장 (R02-EM-A3).
- **사람 layer**: `human_attested` 는 Claude Code permission prompt 1차 채널 (R02-AT-A8).

즉 **exit criteria evaluator 자체는 결정적**이어야 함 — LLM 비결정성이 acceptance gate 에
침투하면 idempotency 실패.

## Top 3 필수 구현 요소 (Branch 1.1 — Branch 1.2 동일 적용 가능)

1. **Strict capability registry + semantic descriptor vocabulary** —
   `capability → exact agent` 매핑 강제. semantic descriptor domain-prefixed 강제.
   pre-flight validator script.
2. **Deterministic exit-criteria evaluator** — `quantitatively`/`produced`/`consistent_with`
   Python AST eval (whitelist). `covers`/`human_attested` 만 LLM/human route.
   LLM 비결정성 (R02-AT-A6) 을 acceptance 에서 격리.
3. **Plan-trace logging with idempotency keys** — 모든 orchestrator 결정
   (DAG edge inferred, subagent chosen, retry triggered) immutable log + hash key.
   replay 가능성 = audit 바닥.

## VQ A1 5계층 매핑

| WS predicate | VQ layer |
|---|---|
| `produced` | V0 Existence + V1 Schema |
| `quantitatively`, `consistent_with` | V2 Property + V3 Semantic Rule |
| `covers` | V4 Judge (G-Eval / pACS) |
| `human_attested` | HITL gate |

## 권장 (PRD §8 입력)

- predicate vocabulary 5종 표준화.
- evaluator 는 Python AST whitelist (`ast.parse` + 화이트리스트 node 검사) — `eval()` 보안 사고 방지 ([[R03-SR-A4-fsm-transitions]] guard DSL 동일 패턴).
- LLM 비결정성 격리: covers/human_attested 외 모든 predicate 는 코드 평가.
- existing `validate_workflow.py` W1-W8 확장 — predicate 표준화 W9 추가.
