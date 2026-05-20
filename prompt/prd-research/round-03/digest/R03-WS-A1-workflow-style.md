---
id: R03-WS-A1-workflow-style
round: 3
teammate: WS
axis_id: A1
axis_name: Workflow.md 스타일 spectrum (Declarative vs Procedural)
canonical_axis: workflow-script-style
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §관점 + Theoretical lineage"
  - "Branch 1.2 §관점 + Theoretical lineage"
  - "Branch 1.1 vs 1.2 §Aggregate verdict"
tradeoffs:
  - "작성 비용 (낮음) vs orchestrator 복잡도 (높음)"
  - "재현성 (낮음) vs replanning 유연성 (높음)"
  - "verbosity (낮음) vs audit 친화 (낮음)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  workflow.md를 Declarative (intent + exit criteria) 로 표현할지 Procedural
  (step + agent + I/O + verification) 로 표현할지 — 본 PRD scope (KR+US EOD)
  에서 어느 쪽이 default여야 하는가.
sources: []
linked:
  - R03-WS-full
  - R02-AT-A2-planning-reflection
  - R02-AT-A6-determinism
  - R02-AT-A7-classical-principles
saas_flag: false
unresolved: []
notes: |
  본 axis는 5 영역 모두에서 "검증된 인프라(Procedural) 위에 modern agentic
  (Declarative pocket) 얹기" 패턴이 재발견되는 시작점.
---

# WS A1 — Workflow Script Style

## 두 접근의 본질

### Branch 1.1 Declarative
- **Thesis**: workflow.md = 목표 manifest + acceptance criteria checklist.
  Orchestrator = planning agent (실행 방법 자율 결정).
- **이론 계보**: Plan-and-Execute (Wang 2023), Voyager skill library (Wang 2024),
  Unix philosophy (McIlroy 1978), Makefile target 비유.
- **Mental model**: 의도만 선언, "어떻게"는 orchestrator 책임.

### Branch 1.2 Procedural
- **Thesis**: workflow.md = fully ordered script. step N, agent X, exact paths,
  verification, on_failure, FSM, Saga. Orchestrator = runner (계획자 아님).
- **이론 계보**: Statecharts (Harel 1987), Event Sourcing (Fowler 2005),
  Hexagonal (Cockburn 2005), Saga (Garcia-Molina 1987).
- **Mental model**: GitHub Actions YAML / Airflow DAG.

## 본 PRD scope 적용 판단

| 워크플로우 구성요소 | 우위 branch | 근거 |
|---|---|---|
| 데이터 수집 (EOD fetch) | **1.2** | R02-AT-A6 결정성·재현성 5/5 |
| 결정론적 스크리너 (VCP/CANSLIM) | **1.2** | 임계값 사전 정의, LLM 비결정성 회피 |
| 포지션 사이저 / 리스크 | **1.2** | 자본 보호 = audit 절대 |
| 탐색적 리서치 (시장 환경 / 테마) | **1.1** | Plan-and-Execute 강점 |
| 시나리오 분석 / brainstorm | **1.1** | 다양성 필요 |
| 포스트모텀 | **1.1** | 발견적 본질 |
| 백테스트 | **1.2** | 재현성 본질 |
| Saga 보상 | **1.2** | R02-AT-A6 보상 명시 의무 |

**Aggregate verdict**: 본 PRD scope (한국+미국 EOD AI 투자 시스템) 는 **구조적으로
1.2 Procedural 우위**. 자본·감사·재현성·결정성 1순위. 단 리서치 layer 만
1.1 Declarative pocket 적용 시 비용 효율적.

## 핵심 트레이드오프 매트릭스

| 차원 | 1.1 Declarative | 1.2 Procedural |
|---|---|---|
| 작성 난이도 | 낮음 (도메인 전문가) | 높음 (엔지니어링 동반) |
| Orchestrator 복잡도 | 높음 (planning agent) | 낮음 (runner) |
| 예측 가능성 | 낮음 (LLM 비결정성) | 높음 (script = plan) |
| 재현성 | 낮음 (DAG 매번 다름) | 높음 (동일 입력 → 동일 그래프) |
| 파일 크기 (10-15 step) | ~250 lines | ~500-700 lines |
| Debuggability | 중 | 높음 |
| 환경 변경 대응 | 강함 (replanning) | 약함 (file edit 필요) |

## LOCAL 태그 (양 branch 공통)

- workflow.md 자체: [LOCAL-OK]
- Orchestrator + Subagent 호출: [LOCAL-PARTIAL] (모델 호출 API)
- Schema validation / predicate evaluator: [LOCAL-OK]
- SOT YAML I/O / Idempotency log SQLite: [LOCAL-OK]
- Agent Teammate (24/7 backbone): [LOCAL-BLOCKED] (R02-PI-A2 EXPERIMENTAL)
- Long single session 24h+: [LOCAL-BLOCKED] (R02-PI-A7)

## 권장 (PRD §5 입력)

**Hybrid Pattern H-1**: Procedural backbone + Declarative pocket.
탐색적 리서치 단계만 `(declarative-pocket)` 마커로 1.1 적용, 자본 경계는 1.2 강제.
세부 hybrid 패턴은 [[R03-WS-A7-hybrid-pattern]] 참조.
