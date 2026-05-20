---
id: R03-WS-A2-task-definition
round: 3
teammate: WS
axis_id: A2
axis_name: Task 정의·의존성·fork/join 표현
canonical_axis: task-definition-format
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §Task definition format + Dependency expression"
  - "Branch 1.2 §Task definition format + Dependency expression"
  - "Difference 1-4 (Step ordering / Agent binding / Dependency declaration / Fork-join)"
tradeoffs:
  - "Semantic descriptor 표현력 vs phantom DAG edge 위험"
  - "Capability 추상화 vs exact agent 명시"
  - "Inferred parallelism vs declared parallel_group"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  workflow.md 의 task 정의 포맷·의존성 표현·fork/join 표현이 두 branch 에서
  어떻게 구체적으로 다른가.
sources: []
linked:
  - R03-WS-full
  - R03-WS-A1-workflow-style
  - R02-PI-A2-subagent-fork-worktree
saas_flag: false
notes: |
  본 axis는 두 branch의 코드 수준 가장 큰 차이가 발생하는 지점.
---

# WS A2 — Task Definition / Dependency / Fork-Join

## Task 정의 포맷 (양 branch)

### 1.1 Declarative (goal-manifest)

```yaml
task:
  id: <stable-id>
  intent: <one sentence>      # WHAT, not HOW
  inputs:                     # semantic descriptors (e.g., kr_eod_ohlcv)
    - <semantic descriptor>
  outputs:
    artifact: <semantic name>
    schema: <JSON schema ref>
    location_policy: <SOT-managed | agent-managed>
  exit_criteria:              # predicate list
    - <predicate>
  capabilities:               # capability tags (semantic)
    - <capability tag>
  forbidden: [...]            # hard constraints
  budget:
    max_retries: <int>
    max_wall_clock_sec: <int>
  preferred_agents: [...]     # hints only
```

- 필수 5 필드 (id, intent, inputs, outputs, exit_criteria, capabilities)
- inputs/outputs 는 **semantic descriptor**, 경로 아님 (orchestrator 가 runtime resolve)
- `preferred_agents` 는 hint, exact match 강제 X

### 1.2 Procedural (ordered-step)

```yaml
step:
  number: <int>               # total ordering
  phase: research|planning|implementation
  name: <human-readable>
  agent: @<subagent-name>     # exact, not capability tag
  model: opus|sonnet|haiku
  inputs:
    - path: <exact path or SOT key>
      schema: <schema id>
  preprocessing:
    script: <path>
    args: [...]
  task: <verbatim prompt>
  outputs:
    - path: <exact path>
      schema: <schema id>
  postprocessing:
    script: <path>
  verification:               # predicate list (existing pattern)
    - <predicate>
  review: @reviewer | both | none
  translation: @translator | none
  on_failure:                 # Saga (R02-AT-A6)
    retry: <int>
    compensate: <script>
    escalate: human|abort
  parallel_group: <id or null>
  depends_on: [<step numbers>]
  fsm:                        # Statecharts (R02-AT-A7)
    entry_state: <name>
    exit_state: <name>
```

- 모든 필드 explicit on disk
- inputs/outputs 는 **exact path**, semantic 추상화 없음
- `agent: @name` exact match, missing agent = pre-flight failure

## 의존성 표현

### 1.1 inferred
- `inputs ⟷ outputs` semantic match 로 DAG 자동 구성
- `dependency_policy: { inference: capability-and-product-matching, parallel_default: allowed-when-no-shared-output }`
- Fork/join markers **implicit**

### 1.2 declared
- `depends_on: [step N]` explicit
- `parallel_group: pg-name` explicit (병합점 = 다음 step join)
- Fork = `(team)` syntax (workflow-template.md 기존)

## Fork/join 비교

### 1.1
- Orchestrator 가 runtime 에 "두 task가 출력 안 공유" 보고 자동 병렬화
- 결과: source 에 fork marker 없음, runtime trace 에만 결정 기록
- 위험: orchestrator hallucinate DAG edge → silent fraud

### 1.2
```yaml
### 2. (team) EOD fetch — KR + US in parallel
- Team: eod-fetch
- Tasks:
  - @kr-eod-fetcher: ...
  - @us-eod-fetcher: ...
- Join: step 3
- Parallel_group: pg-eod-fetch
```
- Fork on disk, code reviewer 가 즉시 인지
- 위험: 작성자가 parallel_group 잊으면 슬리피지 — correctness OK, 기회 비용 ↑

## 코드 수준 차이 (grep-able)

| diff | 1.1 | 1.2 |
|---|---|---|
| Step ordering | `id: vcp-screen` (이름만) | `step: 3` (순서) |
| Agent binding | `preferred_agents: [@vcp-screener]` | `agent: @vcp-screener` |
| Dependency | (inferred) | `depends_on: [step 2]` |
| Fork | (implicit) | `parallel_group: pg-eod-fetch` |
| Missing agent | quietly substitute | pre-flight failure |
| Replay determinism | 그래프 다를 수 있음 | 그래프 고정 |

## 권장 (PRD §5)

- 본 PRD scope: **1.2 default**.
- 자본 경계 step: agent 명시 + parallel_group 명시 + depends_on 명시 의무.
- 탐색적 리서치 (declarative pocket): 1.1 intent + exit_criteria 만 명시.
- semantic descriptor 사용 시 **domain-prefixed** 강제 (`kr_eod_ohlcv`, `eod_ohlcv` 금지 — WS 반증 사례 #3).
