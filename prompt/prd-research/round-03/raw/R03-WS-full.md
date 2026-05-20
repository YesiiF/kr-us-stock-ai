---
id: R03-WS-full
round: 3
teammate: WS
axis_id: X
axis_name: Workflow Script Architect 전체 raw (Branch 1.1 Declarative + Branch 1.2 Procedural)
canonical_axis: workflow-script-style  # 다축
kind: raw
raw_full: true
agent_id: aa7a7fd22ec58f673
agent_duration_ms: 439423
agent_output_tokens: 85141
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  workflow.md를 Declarative(intent + exit criteria) vs Procedural(step + agent + I/O + verification)
  으로 표현하는 두 접근 각각에 대해 의사 코드/구조 예시 + 전제 + 트레이드오프 + 한계 + 반증 사례 +
  로컬 실행 태그 까지 산출. Phase 1 의 Branch 1.1 + 1.2 + 비교 + 파킹 로트 + 조사 메모.
sources:
  - "R02-PI-A2-subagent-fork-worktree (subagent isolation, /fork-session, Teammate experimental)"
  - "R02-PI-A3-claudemd-hierarchy (concat load, 200-line adherence cliff)"
  - "R02-PI-A5-skill-system (budget, body cap, paths, disable-model-invocation, context: fork)"
  - "R02-PI-A7-context-compaction (~150K threshold, MicroCompact, session JSONL)"
  - "R02-AT-A2-planning-reflection (Plan-and-Execute, Reflexion, Voyager skill library)"
  - "R02-AT-A6-determinism (LLM non-determinism, Idempotency, Saga partial reversal)"
  - "R02-AT-A7-classical-principles (Unix, FSM, Bulkhead-CB, Event Sourcing, Hexagonal)"
  - "R01-WA-A1-pipeline-unit, R01-WA-A4-claudemd-hierarchy"
  - ".claude/skills/workflow-generator/SKILL.md + references/workflow-template.md (existing infrastructure)"
linked:
  - R02-PI-A2-subagent-fork-worktree
  - R02-PI-A3-claudemd-hierarchy
  - R02-PI-A5-skill-system
  - R02-PI-A7-context-compaction
  - R02-AT-A2-planning-reflection
  - R02-AT-A6-determinism
  - R02-AT-A7-classical-principles
  - R01-WA-A1-pipeline-unit
  - R01-WA-A4-claudemd-hierarchy
saas_flag: false
unresolved:
  - "WS-P1 Sub-workflow composition syntax (subflows/*.procedural.md)"
  - "WS-P2 Multi-session orchestration KST/EST timing"
  - "WS-P3 Capability registry schema (canonical file vs derived)"
  - "WS-P4 Lesson decay + regime tag implementation"
  - "WS-P5 Saga compensation library taxonomy"
  - "WS-P6 Determinism boundary within-step LLM call"
  - "WS-P7 /fork-session vs EnterWorktree choice"
  - "WS-P8 disable-model-invocation skill gating for risk-critical"
  - "WS-P9 MicroCompact unpredictability mid-step"
  - "WS-P10 Cross-style validator (hybrid)"
  - "WS-P11 Branch 1.1 capability matching algorithm"
  - "WS-P12 TaskStop/EnterWorktree/ExitWorktree deferred Claude Code tools"
notes: |
  Raw verbatim preservation. Agent의 메타 발언 ("I have sufficient context.", "Now I'll compose...")
  포함. 본문 편집 금지. WS는 5 teammate 중 첫 완료, output_tokens 85K (가장 큼).
---

I have sufficient context. Now I'll compose the comprehensive research report.

# Round-03 / WS — Workflow Script Architect

> **Scope**: How should `workflow.md` express agentic workflows for a local-only Claude Code system running Korean (KOSPI/KOSDAQ) + US stock AI investment? Two branches: **Declarative** (intent + exit criteria, orchestrator decides "how") vs **Procedural** (explicit sequence, agents, I/O schemas, fork/join). Concrete, on-disk examples — not abstractions.
>
> **Grounding**: All Claude Code features cited are from R02 PI digests (subagent A2, CLAUDE.md A3, skills A5, context A7) and existing `workflow-template.md`. Theoretical principles from R02 AT digests (planning-reflection A2, determinism A6, classical principles A7). No invented features.
>
> **Local-only filter applied**: Every concrete tool/feature carries `[LOCAL-OK] / [LOCAL-PARTIAL] / [LOCAL-BLOCKED]`. SaaS-blocked items excluded from recommendations.

---

## Branch 1.1 — Declarative Workflow

### 관점

**Core thesis**: `workflow.md` is a **specification of intent and exit criteria** — a contract. The orchestrator agent (a single long-context Claude session) reads the spec at run time and **synthesizes the execution plan**: which subagent, which sequence, whether to parallelize, when to retry, when to stop.

**Theoretical lineage**:
- **Plan-and-Execute** (Wang ACL 2023, 2305.04091) — planner re-plans on stale state (R02-AT-A2). The declarative workflow is *replan-friendly* by construction: nothing in `workflow.md` is sequence-locked.
- **Voyager skill library** (Wang TMLR 2024) — the orchestrator owns "how to compose skills"; `workflow.md` only declares "what skills are eligible and what counts as success."
- **Unix philosophy** (McIlroy 1978; R02-AT-A7) — small composable tools (subagents/skills) with text-stream contracts. `workflow.md` plays the role of a *Makefile target* — declares "build X from Y" without dictating the build steps.

**Mental model**: `workflow.md` ≈ a **goal manifest + acceptance criteria checklist**. Orchestrator ≈ a *planning agent* that consults `CLAUDE.md` for global policy, the manifest for the current goal, and decides scheduling.

---

### workflow.md 구조 설계 (의사 코드/구조 예시)

#### Task definition format

A task is a **leaf goal** with five mandatory fields and three optional fields:

```yaml
task:
  id: <stable-id>           # required — for SOT cross-reference
  intent: <one sentence>    # required — WHAT, not HOW
  inputs:                   # required — declared, not located
    - <semantic descriptor of needed data>
  outputs:                  # required — declared product + acceptance contract
    artifact: <semantic name>
    schema: <reference to JSON schema in .claude/schemas/>
    location_policy: <SOT-managed | agent-managed>
  exit_criteria:            # required — measurable, third-party verifiable
    - <predicate-1>
    - <predicate-2>
  capabilities:             # required — what *kinds* of agents/skills are eligible
    - <capability tag>
  forbidden:                # optional — hard constraints (e.g. "no live orders")
    - <forbidden action>
  budget:                   # optional — wall-clock / retries / cost cap
    max_retries: <int>
    max_wall_clock_sec: <int>
  preferred_agents:         # optional — hints, not commands
    - <subagent name>
```

**Key design choice**: `inputs` and `outputs` are **semantic descriptors**, not file paths. The orchestrator resolves "EOD KOSPI prices for the watchlist symbols" into "read `state.yaml.watchlist`, fetch via PyKRX adapter, cache to `.claude/cache/eod/{date}.parquet`" at run time. The path doesn't appear in `workflow.md`.

#### Dependency expression

In Branch 1.1, **dependencies are inferred from `inputs ⟷ outputs` semantic matching**, not declared explicitly. The orchestrator builds a dependency DAG by matching the semantic descriptor of a task's input to another task's output.

```yaml
# excerpt — declared at workflow level
dependency_policy:
  inference: capability-and-product-matching
  cycles: forbidden        # detected by orchestrator pre-flight
  parallel_default: allowed-when-no-shared-output
  fork_join:
    detect: automatic      # orchestrator decides fan-out based on capabilities
    join: SOT-write-barrier  # orchestrator waits at SOT commit point (절대 기준 2)
```

**Fork/join markers**: implicit. If two tasks share no `inputs ⟷ outputs` edge and both produce independent artifacts, the orchestrator MAY parallelize via subagent `context: fork` (R02-PI-A5) [LOCAL-OK]. Join is enforced at the next task whose input descriptor matches the union of their outputs.

#### Exit criteria expression

Exit criteria are **predicates over the produced artifact + SOT state**, not procedural checks. The orchestrator evaluates them via:
1. **Schema validation** (Structured Output layer, R02-AT-A6) — Pydantic / JSON Schema deterministic check.
2. **Predicate evaluation** — orchestrator either runs a `validate_*.py` script (P1 deterministic) or asks a verifier subagent (`@fact-checker`, `@reviewer`).
3. **L1.5 pACS self-rating** (existing infrastructure) — min(F, C, L) ≥ 70 gate.

Predicate vocabulary the orchestrator must understand:
- `produced(artifact: X)` — file exists, schema-valid, ≥ 100 bytes (L0 Anti-Skip).
- `covers(domain: Y)` — semantic coverage check (delegated to verifier subagent).
- `consistent_with(other_artifact: Z)` — cross-step traceability.
- `quantitatively(metric: M, op: ≥, value: V)` — Python-evaluable.
- `human_attested(via: /command-name)` — `(human)` gate.

#### Realistic `workflow.md` excerpt — 3 tasks (Declarative)

```markdown
# Daily KR+US EOD Investment Workflow (Declarative)

목적: 한국·미국 시장 EOD 데이터로 VCP·CANSLIM 후보를 발굴하고
포지션 사이저까지 통과한 트레이드 제안을 산출.

## Overview
- **Input**: Watchlist (state.yaml), session date (KST EOD + EST EOD)
- **Output**: trade-proposals.md (with sizing + invalidation)
- **Frequency**: daily 16:00 KST + 06:00 KST (US after-close)
- **Autopilot**: enabled
- **pACS**: enabled
- **Style**: declarative
- **Orchestrator**: @daily-orchestrator
- **SOT**: .claude/state.yaml (single writer = orchestrator)

## Inherited DNA (Parent Genome)
- Quality Gene → 신호 누락 < 추가 검증 비용
- SOT Gene → 모든 결정은 state.yaml에 기록 (event-sourced, R02-AT-A7)
- Strongly Expressed: P1 (시장 데이터 정제), 결정성 (Saga 보상 정의)

---

## Tasks (declared as goal manifests, not as ordered steps)

### task: kr-eod-fetch
- **id**: kr-eod-fetch
- **intent**: 워치리스트 한국 종목 EOD OHLCV·거래대금을 당일 종가 기준으로 확보
- **inputs**:
  - semantic: watchlist.kr (from SOT)
  - semantic: session_date.kst
- **outputs**:
  - artifact: kr_eod_ohlcv
  - schema: .claude/schemas/eod_ohlcv.schema.json
  - location_policy: SOT-managed
- **exit_criteria**:
  - produced(artifact: kr_eod_ohlcv)
  - quantitatively(metric: row_count, op: ==, value: len(watchlist.kr))
  - consistent_with(other_artifact: session_date.kst)
  - quantitatively(metric: nan_ratio, op: <=, value: 0.0)
- **capabilities**: [market-data-fetch, kr-market]
- **forbidden**: [live-order-submission, network-egress-to-non-pykrx]
- **budget**: { max_retries: 3, max_wall_clock_sec: 120 }
- **preferred_agents**: [@kr-eod-fetcher]

### task: vcp-screen
- **id**: vcp-screen
- **intent**: KOSPI+KOSDAQ + US 워치리스트에서 Minervini VCP 후보를 점수화
- **inputs**:
  - semantic: kr_eod_ohlcv
  - semantic: us_eod_ohlcv
- **outputs**:
  - artifact: vcp_candidates
  - schema: .claude/schemas/vcp_candidates.schema.json
  - location_policy: SOT-managed
- **exit_criteria**:
  - produced(artifact: vcp_candidates)
  - covers(domain: "both KR and US universes evaluated")
  - quantitatively(metric: scored_symbols, op: >=, value: 0.95 * len(union(watchlist)))
  - consistent_with(other_artifact: kr_eod_ohlcv)
  - human_attested(via: none)   # autonomy granted
- **capabilities**: [vcp-pattern-detection, deterministic-screening]
- **budget**: { max_retries: 2, max_wall_clock_sec: 300 }

### task: trade-proposal
- **id**: trade-proposal
- **intent**: 통과 후보에 대해 진입가·손절·포지션 크기 제안을 일관된 리스크 정책으로 산출
- **inputs**:
  - semantic: vcp_candidates
  - semantic: risk_policy (from CLAUDE.md import)
  - semantic: account_equity (from SOT)
- **outputs**:
  - artifact: trade_proposals
  - schema: .claude/schemas/trade_proposals.schema.json
  - location_policy: SOT-managed
- **exit_criteria**:
  - produced(artifact: trade_proposals)
  - quantitatively(metric: per_trade_risk_pct, op: <=, value: risk_policy.max_per_trade)
  - quantitatively(metric: portfolio_heat_pct, op: <=, value: risk_policy.max_heat)
  - consistent_with(other_artifact: vcp_candidates)
  - human_attested(via: /approve-trades)   # last gate before any execution
- **capabilities**: [position-sizing, risk-aware]
- **forbidden**: [order-submission]
- **budget**: { max_retries: 1 }   # low retry — humans review

---

## Orchestrator Contract
- **Scheduling**: orchestrator infers DAG from semantic descriptors.
- **Parallelism allowed**: tasks with no overlapping output may run in parallel via subagent fork.
- **Replanning**: if any `exit_criteria` fails after `max_retries`, orchestrator MUST consult `replanning_policy` (below).
- **SOT writes**: only orchestrator writes `state.yaml` (절대 기준 2).

## Replanning policy (Plan-and-Execute, Wang 2023)
- On exit_criteria failure → orchestrator may insert remediation tasks (e.g. degraded-quality fetch).
- On capability gap (no eligible subagent) → escalate (human).
- On regime mismatch (Reflexion lesson regime tag stale) → drop lesson, log to decay queue.

## Forbidden globally
- Order submission of any kind (this workflow is analysis-only by policy)
- Network egress outside whitelisted adapters
```

**What is *NOT* in this file** (deliberate):
- No explicit step numbers / sequence.
- No fork/join keywords.
- No "Step 1 then Step 2" chaining.
- No agent assignment beyond *preferred*.
- No translation field (delegated to orchestrator policy in CLAUDE.md).

---

### Orchestrator agent 역할

The orchestrator in Branch 1.1 carries **substantially more cognitive load** than in 1.2. Its responsibilities:

1. **Pre-flight**:
   - Parse `workflow.md` into an internal task graph.
   - Resolve `capabilities` → eligible subagents by reading `.claude/agents/*.md` frontmatter (description matching, R02-PI-A2 [LOCAL-OK]).
   - Build dependency DAG by `inputs ⟷ outputs` semantic match.
   - Detect cycles → fail fast.
   - Print plan to `autopilot-logs/plan-{run_id}.md` for transparency.

2. **Per-task dispatch**:
   - Choose subagent (preferred → eligible by capability → escalate).
   - Decide `context: fork` (R02-PI-A5 [LOCAL-OK]) vs in-line.
   - Pre-process inputs (P1 — read file, slice to relevant rows, hand the subagent the *cleaned* slice).
   - Spawn subagent via Task tool [LOCAL-OK].
   - Receive summary (subagent does not share parent history — R02-PI-A2).
   - Validate output: schema check + L0 Anti-Skip + L1 predicates + L1.5 pACS.
   - On failure: retry with feedback (R02-AT-A2 Reflexion-style verbal feedback), up to `budget.max_retries`.
   - On success: commit to SOT (`state.yaml.outputs.<artifact>`).

3. **Replanning**:
   - If exit criteria fail after retries, attempt **lateral replanning**: try alternate capability provider; or insert a remediation task; or escalate to human.
   - Replanning decisions logged to `autopilot-logs/replan-{step}-{ts}.md` (decision log, existing pattern).

4. **Termination**:
   - All declared tasks have `produced + exit_criteria_satisfied` → workflow `status: completed`.
   - Any task at hard budget exhaustion → workflow `status: failed`, Saga compensation (R02-AT-A6).

**Autonomy bounds**:

| Decision | Authority | Rationale |
|----------|-----------|-----------|
| Task ordering | Orchestrator | declarative spec leaves it free |
| Subagent choice | Orchestrator (within capabilities) | preferred list is hint |
| Parallel fork | Orchestrator | declared "allowed-when-no-shared-output" |
| Retry count | Orchestrator within `budget.max_retries` | budget is contract |
| Schema | **Workflow** (orchestrator MUST honor) | data quality non-negotiable |
| `forbidden` actions | **Workflow** (orchestrator MUST refuse) | safety contract |
| `human_attested` gate | **User** (orchestrator MUST block) | HITL law |
| Saga compensation | **Workflow** policy (when defined) | trading domain requires explicit reversal |

#### Split rule: what lives in CLAUDE.md vs workflow.md

The split is **policy vs goals**:

| In `CLAUDE.md` (or `@import`-ed) | In `workflow.md` |
|----------------------------------|------------------|
| Risk policy (max per-trade %, max heat, max correlated positions) | Per-task `intent` + `exit_criteria` |
| Broker adapter inventory & permissions (KIS read-only, no Alpaca live, etc.) | Per-task `forbidden` (specializations of CLAUDE.md ban list) |
| Subagent registry pointers (paths) | Per-task `capabilities` (semantic tags) |
| Schema registry pointer | Per-task `outputs.schema` (specific schema id) |
| Global forbidden (e.g. "never submit live orders without /approve-trades") | Workflow-level `Forbidden globally` (echo for clarity, redundant by design) |
| SessionStart restore policy | Nothing (orchestrator handles) |
| Context compaction policy (R02-PI-A7) | Nothing (orchestrator handles PreCompact dump per Saga) |
| Lesson decay + regime tag policy (R02-AT-A2 Reflexion) | Nothing |

**Critical**: because `CLAUDE.md` is concat-loaded but `200+ lines degrades adherence` (R02-PI-A3), risk policy and adapter inventory live in `@docs/policies/risk.md` and `@docs/adapters/kis.md`, imported. Nested `CLAUDE.md` files **lost after compaction until next read** (R02-PI-A7) — so critical run-time rules MUST be in main `CLAUDE.md` body. [LOCAL-OK]

---

### 구현 복잡도 분석

| 차원 | 평가 | 근거 |
|-----|------|------|
| **Authoring difficulty (작성)** | **Low** | A domain expert writes goals + acceptance predicates. No need to know which subagent exists or how parallelization is implemented. The `workflow.md` reads like a contract. |
| **Orchestrator config complexity (오케스트레이터)** | **High** | Orchestrator must implement: capability matching, DAG construction, cycle detection, subagent dispatch, fork decision, schema validation, retry-with-feedback, replanning, decision logging, SOT writes, PreCompact dump. This is a **planning agent**, not a script runner. |
| **Probability of unexpected behavior** | **High** | LLM planning is non-deterministic (R02-AT-A6: Claude API has no seed support). Same `workflow.md` may produce different DAGs on different runs. For an investment workflow with capital at risk, this is a **structural risk**. |
| **Debuggability when a step fails** | **Medium** | Plan-and-execute logs help (orchestrator must emit plan-trace), but the chain "intent → orchestrator interpretation → subagent dispatch → output" has more links than 1.2. Failure root cause may be in any link. Mitigated by mandatory pACS log + per-task decision log. |

---

### 강점 / 한계 / 반증 사례

**Strengths**:
- **Replanning-friendly** — exactly the Plan-and-Execute strength (R02-AT-A2). Market regime shift, missing data, broker outage → orchestrator adapts without `workflow.md` edit.
- **Authoring speed** — domain expert writes goals only. New strategies can be added by anyone who understands the trading thesis, not the engineering.
- **Compositional** — workflows become composable: a "trade-proposal" task in workflow A can be referenced from workflow B. (Voyager skill library analog — R02-AT-A2.)
- **Goal-grounded review** — `@reviewer` evaluates against `exit_criteria` directly, not against "did Step 3 happen?". Higher signal-to-noise in QA.

**Limits**:
- **Orchestrator becomes a single point of cognitive failure**. If the orchestrator hallucinates a DAG edge (or misses one), entire workflow misbehaves.
- **Context budget** — orchestrator must hold the full task manifest + all subagent results in working memory. R02-PI-A7 confirms compaction at ~150K, so orchestrator runs in fresh sessions risk losing inter-task state. **Mitigation**: SOT plus SessionStart restore — but adds friction.
- **Determinism gap** — same `workflow.md` may yield different schedules. Audit / reproduction of "what we did on 2026-05-19" is harder than in 1.2 (R02-AT-A6 idempotency).
- **Implicit fork/join** — orchestrator may parallelize tasks that *seem* independent but share a hidden resource (e.g. both write to `state.yaml`). The single-writer SOT rule (절대 기준 2) catches this in principle, but a buggy orchestrator could violate it.

**Counter-examples — when this approach silently fails**:

1. **Quiet capability gap**: Workflow declares `capabilities: [options-greeks-modeling]`. No eligible subagent exists. Orchestrator picks the *closest* match (`vcp-screener`) and produces nonsense scoring options as VCP candidates. Exit criterion `produced(artifact)` is satisfied; `consistent_with` may pass if the schema is loose. → **Silent fraud**. Mitigation: capability registry must be strict, with exact-match required.

2. **Stale regime lesson**: Reflexion-style lessons (`.claude/lessons.md`) advised "in 2024 bull market, ignore RSI > 70 sells". Orchestrator pulls this lesson into 2026 bear regime. Trade proposals all longs at top of bounce. Exit criteria pass (everything schema-valid). → **Regime poison**. Mitigation: regime tag + decay (R02-AT-A2 PRD 함의), but Branch 1.1 puts this policy outside `workflow.md`, hiding it.

3. **Phantom DAG edge**: Two tasks declare `inputs: [eod_ohlcv]`. One was meant to use the KR slice, one the US slice. Both run on the merged artifact because the semantic descriptor was ambiguous. → **Cross-contamination**. Mitigation: stricter semantic descriptors (`kr_eod_ohlcv`, not `eod_ohlcv`). This is exactly the Unix philosophy lesson (R02-AT-A7): "skill 자연어 입출력이면 composition ambiguity → JSON 강제 권장".

4. **PreCompact erasure mid-run**: KR EOD ran at 16:00 KST; US EOD at 06:00 KST next day. Same orchestrator session crossing both = context > 150K mid-run, PreCompact strips early decisions. Orchestrator re-plans US side without remembering KR side's risk allocation already consumed. → **Risk policy violation**. Mitigation: per-market fresh sessions (R02-PI-A7 PRD 함의: "task당 fresh session 안전").

---

### Top 3 필수 구현 요소

1. **Strict capability registry + semantic descriptor vocabulary** — without these, declarative spec degenerates into "vibes." Each capability must map to an exact subagent (`market-data-fetch:kr` → `@kr-eod-fetcher`) with rejection on miss. Descriptors must be domain-prefixed (`kr_eod_ohlcv`, never `eod_ohlcv`). Enforced by a pre-flight validator script.

2. **Deterministic exit-criteria evaluator** — predicates must be evaluable by Python without re-asking an LLM. `quantitatively(metric, op, value)` runs as code. `consistent_with` evaluates by schema cross-reference. Only `covers(domain)` and `human_attested` route to LLM/human. This isolates LLM non-determinism (R02-AT-A6) from acceptance.

3. **Plan-trace logging with idempotency keys** — every orchestrator decision (DAG edge inferred, subagent chosen, retry triggered) emits an immutable log entry with a hash-derived idempotency key (R02-AT-A6). Replay of the same `workflow.md` against the same input set must produce the same key set, even if the LLM's wording differs. This is the audit floor for an investment workflow.

---

### LOCAL 태그 매핑

| 구성요소 | 태그 | 비고 |
|---------|------|------|
| `workflow.md` 자체 (디스크 파일) | [LOCAL-OK] | 일반 텍스트 |
| Orchestrator agent (Claude Code subagent) | [LOCAL-PARTIAL] | 프로세스 로컬, 모델 호출은 Anthropic API |
| Subagent `Task` tool dispatch | [LOCAL-PARTIAL] | 동일 |
| Subagent `context: fork` (R02-PI-A5) | [LOCAL-PARTIAL] | 동일 |
| Schema validation (Pydantic/JSON Schema) | [LOCAL-OK] | 완전 로컬 |
| Exit-criteria predicate evaluator (Python) | [LOCAL-OK] | 완전 로컬 |
| SOT `state.yaml` (PyYAML I/O) | [LOCAL-OK] | 디스크 파일 |
| Idempotency log SQLite (R02-AT-A6) | [LOCAL-OK] | 완전 로컬 |
| Capability registry (subagent frontmatter scan) | [LOCAL-OK] | 디스크 스캔 |
| PreCompact dump (R02-PI-A7) | [LOCAL-PARTIAL] | hook은 로컬, compaction 트리거는 API 측 |
| `@translator` 호출 | [LOCAL-PARTIAL] | 모델 호출 API |
| WebFetch / WebSearch | [LOCAL-BLOCKED] | 외부 네트워크. 시세 fetch는 로컬 라이브러리(PyKRX, yfinance)로 대체. |
| Anthropic SaaS-only features (Teammate experimental) | [LOCAL-BLOCKED] | 실험적 + lead 단일점 장애 (R02-PI-A2). 24/7 자동매매 backbone 금지. |

> **결론 (1.1)**: 핵심 디스크/Python 계층은 모두 [LOCAL-OK]. LLM 호출은 [LOCAL-PARTIAL]이지만 의사결정 격리 layer(structured output + 코드 검증)가 작동하면 로컬 환경에서 실용성 확보.

---

## Branch 1.2 — Procedural Workflow

### 관점

**Core thesis**: `workflow.md` is a **fully ordered script**. It states the goal *and* the procedure: step N, agent X, inputs at exact path P, outputs at exact path Q, dependencies on step M, validation by predicate V, on-failure action A. The orchestrator's job is execution monitoring, not planning.

**Theoretical lineage**:
- **FSM / Statecharts** (Harel 1987; R02-AT-A7) — workflow as a finite state machine where each state = one step, transitions are explicit, idle → fetching → screening → proposing → awaiting-human → done.
- **Event Sourcing** (Fowler 2005) — every state transition is an immutable event in `state.yaml`. Workflow execution = reduce(events).
- **Hexagonal architecture** (Cockburn 2005) — ports (broker, LLM, data) are explicit at each step. `workflow.md` names the adapter.
- **Saga** (Garcia-Molina 1987; R02-AT-A6) — every step declares its compensating action. Failure at step N triggers reversal of N-1, N-2, … defined in the script.

**Mental model**: `workflow.md` ≈ a **CI/CD pipeline definition** (GitHub Actions YAML, Airflow DAG file). The orchestrator is a *runner*, not a planner. The script is the plan.

This aligns with the existing `workflow-template.md` in `.claude/skills/workflow-generator/references/` — that template **is procedural**, with numbered steps and explicit `Agent: @name` and `Output: file.md` fields. Branch 1.2 is a refinement of the current direction.

---

### workflow.md 구조 설계 (의사 코드/구조 예시)

#### Task definition format

```yaml
step:
  number: <int>             # required — total ordering
  phase: research|planning|implementation  # required
  name: <human-readable>    # required
  agent: @<subagent-name>   # required — exact, not capability tag
  model: opus|sonnet|haiku  # required — choice rationale in comment
  inputs:                   # required — explicit paths/SOT keys
    - path: <exact relative path or SOT key>
      schema: <schema id>
  preprocessing:            # required if input size > threshold (P1)
    script: <path to python script>
    args: [...]
  task: <explicit prompt to agent>   # required — verbatim instruction
  outputs:                  # required — exact path
    - path: <exact relative path>
      schema: <schema id>
  postprocessing:           # optional — cleanup before next step
    script: <path>
  verification:             # required — predicate list (existing pattern)
    - <predicate-1>
    - <predicate-2>
  review: @reviewer | @fact-checker | both | none  # required
  translation: @translator | none  # required (text artifacts only)
  on_failure:               # required — Saga (R02-AT-A6)
    retry: <int>
    compensate: <step or script>   # what to roll back
    escalate: human|abort
  parallel_group: <id or null>  # explicit — null = sequential
  depends_on: [<step numbers>]  # explicit — required even if implicit
  fsm:                      # required — Statecharts (R02-AT-A7)
    entry_state: <name>
    exit_state: <name>
```

Every field is **explicit and on disk**. No inference. The orchestrator does no DAG construction — it reads `depends_on` directly.

#### Dependency expression

```yaml
# at workflow level
execution_model:
  scheduler: total-order-with-explicit-parallel-groups
  parallel:
    declared_via: parallel_group key
    join: explicit `join: step-N` marker
  sequence: depends_on chain (must be acyclic, validated pre-flight)
  fork_points:
    - step: 2
      method: agent-team    # explicit — uses (team) syntax
      teammates: [@kr-fetcher, @us-fetcher]
      join_at: step 3
```

Fork is **declared with the existing `(team)` syntax** (workflow-template.md line 160-172). Join is at the explicitly named next step. No inference allowed.

#### Exit criteria expression

Identical predicate vocabulary to 1.1, but evaluated at a **specific step number**, not against a free-floating goal. Failure routes through the explicit `on_failure` block.

#### Realistic `workflow.md` excerpt — 3 tasks (Procedural)

```markdown
# Daily KR+US EOD Investment Workflow (Procedural)

목적: 한국·미국 시장 EOD 데이터로 VCP 후보를 발굴하고
포지션 사이저까지 통과한 트레이드 제안을 산출.

## Overview
- **Input**: state.yaml.watchlist (KR + US), session date
- **Output**: outputs/trade-proposals.md (with sizing + invalidation)
- **Frequency**: daily 16:30 KST + 06:30 KST
- **Autopilot**: enabled
- **pACS**: enabled
- **Style**: procedural
- **SOT**: .claude/state.yaml (single writer = orchestrator/team-lead)

## Inherited DNA (Parent Genome)
- Quality Gene → 단계 누락보다 단계 추가
- SOT Gene → 모든 전이는 state.yaml에 event로 append (Event Sourcing R02-AT-A7)
- Strongly Expressed: FSM (Harel) / Saga (Garcia-Molina) / P1 (데이터 정제)

---

## Research

### 2. (team) EOD data fetch — KR + US in parallel
- **Phase**: research
- **Team**: `eod-fetch`
- **Checkpoint Pattern**: standard
- **FSM**: idle → fetching → fetched (or failed)
- **Tasks**:
  - `@kr-eod-fetcher` (sonnet): Fetch KOSPI+KOSDAQ EOD OHLCV for symbols in state.yaml.watchlist.kr
    - **Pre-processing**:
      - script: scripts/preflight_kr.py
      - args: ["--validate-watchlist", "--check-market-calendar"]
    - **Inputs**:
      - SOT-key: workflow.watchlist.kr
      - constant: session_date.kst
    - **Output**:
      - path: cache/eod/kr_{session_date}.parquet
      - schema: schemas/eod_ohlcv.schema.json
    - **Verification**:
      - [ ] row_count == len(workflow.watchlist.kr) (structural completeness)
      - [ ] nan_ratio <= 0.0 in close/volume (data integrity)
      - [ ] all_dates == session_date.kst (pipeline continuity, source: SOT)
      - [ ] no symbol missing from output (functional goal)
    - **Review**: none
    - **Translation**: none
    - **On_failure**:
      - retry: 3
      - compensate: rm cache/eod/kr_{session_date}.parquet (idempotent re-run safe)
      - escalate: human
  - `@us-eod-fetcher` (sonnet): Fetch US EOD OHLCV for symbols in state.yaml.watchlist.us
    - **Pre-processing**:
      - script: scripts/preflight_us.py
      - args: ["--check-market-calendar"]
    - **Inputs**:
      - SOT-key: workflow.watchlist.us
      - constant: session_date.est
    - **Output**:
      - path: cache/eod/us_{session_date}.parquet
      - schema: schemas/eod_ohlcv.schema.json
    - **Verification**:
      - [ ] row_count == len(workflow.watchlist.us)
      - [ ] nan_ratio <= 0.0
      - [ ] all_dates == session_date.est
    - **Review**: none
    - **Translation**: none
    - **On_failure**:
      - retry: 3
      - compensate: rm cache/eod/us_{session_date}.parquet
      - escalate: human
- **Join**: step 3 — team-lead consolidates both parquet paths to SOT outputs.step-2.
- **Depends_on**: [step 1]
- **SOT writes**: team-lead only — writes outputs.step-2 = { kr_path, us_path }.
- **Parallel_group**: pg-eod-fetch

### 3. VCP screening (sequential after step 2)
- **Phase**: research
- **Step**: 3
- **Agent**: @vcp-screener
- **Model**: sonnet
- **Inputs**:
  - path: cache/eod/kr_{session_date}.parquet
  - path: cache/eod/us_{session_date}.parquet
  - SOT-key: workflow.params.vcp_thresholds
- **Pre-processing**:
  - script: scripts/build_vcp_features.py
  - args: ["--lookback-weeks", "26", "--liquidity-floor-krw", "1000000000"]
- **Task**:
  Apply Minervini VCP detection to both universes. For each symbol compute:
  - depth contraction sequence (DCS) score
  - volume dry-up ratio (VDU)
  - distance from 50-day MA, 200-day MA
  - pivot proximity
  Rank symbols by composite score. Output the top 50 per market.
- **Output**:
  - path: outputs/step-3-vcp-candidates.md
  - schema: schemas/vcp_candidates.schema.json
- **Post-processing**:
  - script: scripts/cross_check_vcp.py   # deterministic re-check, P1
- **Verification**:
  - [ ] >= 0.95 * len(union(watchlist)) symbols scored (functional goal)
  - [ ] all entries have DCS score in [0,1] (data integrity)
  - [ ] top 50 per market reported separately (structural completeness)
  - [ ] each entry includes [trace:step-2] marker (cross-step traceability)
- **Review**: @reviewer
- **Translation**: @translator → outputs/step-3-vcp-candidates.ko.md
- **On_failure**:
  - retry: 2
  - compensate: none (read-only step)
  - escalate: human
- **Depends_on**: [step 2]
- **FSM**: ready → screening → screened (or failed)

### 7. Trade proposal generation
- **Phase**: implementation
- **Step**: 7
- **Agent**: @trade-proposer
- **Model**: opus
- **Inputs**:
  - path: outputs/step-6-approved-candidates.md  (from human approval in step 6)
  - SOT-key: workflow.risk_policy
  - SOT-key: workflow.account_equity
- **Pre-processing**:
  - script: scripts/compute_invalidation_levels.py   # ATR-based stop, deterministic
- **Task**:
  For each approved candidate, propose:
  - entry trigger (level + condition)
  - hard stop (invalidation level from pre-processing)
  - position size (using risk_policy.max_per_trade, account_equity)
  - portfolio heat check (sum of risk across open + proposed positions <= max_heat)
  Reject any proposal that violates risk policy and log the rejection.
- **Output**:
  - path: outputs/step-7-trade-proposals.md
  - schema: schemas/trade_proposals.schema.json
- **Post-processing**:
  - script: scripts/validate_risk_envelope.py   # CRITICAL — deterministic risk gate
- **Verification**:
  - [ ] per_trade_risk_pct <= risk_policy.max_per_trade for every proposal (data integrity)
  - [ ] portfolio_heat_pct <= risk_policy.max_heat (functional goal)
  - [ ] every proposal has invalidation level (structural completeness)
  - [ ] every approved candidate from step 6 either has proposal or has rejection reason (pipeline continuity, source: Step 6)
  - [ ] all numeric fields match schema (P1)
- **Review**: @reviewer + @fact-checker (high-risk step)
- **Translation**: @translator → outputs/step-7-trade-proposals.ko.md
- **On_failure**:
  - retry: 1
  - compensate: |
      # Saga (R02-AT-A6) — if proposal generation fails after retry,
      # mark approved candidates as 'pending' so next run reconsiders.
      script: scripts/saga_rollback_step7.py
  - escalate: human
- **Depends_on**: [step 6]
- **FSM**: approved → proposing → proposed (or failed → rolled-back)
```

**What IS in this file (deliberate)**:
- Step numbers, total ordering.
- Exact agent names, models, tool budgets (in subagent frontmatter, referenced).
- Exact file paths.
- Pre-/post-processing scripts named.
- Explicit `depends_on` even when obvious.
- Saga `compensate` for every step that mutates state.
- FSM `entry_state` / `exit_state` for every step.
- Explicit parallel_group for fan-out.

---

### Orchestrator agent 역할

The orchestrator in Branch 1.2 is **a runner**, not a planner. Its responsibilities collapse dramatically:

1. **Pre-flight**:
   - Parse `workflow.md` → ordered step list.
   - Validate DAG (acyclic, `depends_on` references exist).
   - Validate agent existence (every `@name` resolves to `.claude/agents/name.md`).
   - Validate schema existence (every `schema:` resolves).
   - Validate script existence (every `script:` resolves).
   - Fail fast on any miss.

2. **Per-step execution**:
   - Read `inputs` (paths or SOT keys) literally.
   - Run `pre-processing.script` via Bash tool [LOCAL-OK].
   - Dispatch `agent` with `task` prompt verbatim (Task tool [LOCAL-PARTIAL]).
   - Validate output (schema + L0 + L1 verification predicates).
   - Run `post-processing.script`.
   - Run review subagent if declared.
   - Run translator if declared.
   - On failure: invoke `on_failure.compensate` then either retry or escalate per declared count.
   - Commit FSM state transition to `state.yaml` (Event Sourcing append).

3. **Parallel execution**:
   - For each `parallel_group`, spawn subagents concurrently (Task tool fan-out [LOCAL-PARTIAL]; or `(team)` with Agent Teammate noting **[LOCAL-BLOCKED for backbone]** because Teammate is experimental — R02-PI-A2).
   - Wait at the explicit `Join` point.

4. **Termination**:
   - All steps in `completed` FSM state → workflow complete.
   - Any step `escalate: human` and unanswered → workflow paused.

**Autonomy bounds — significantly narrower than 1.1**:

| Decision | Authority | Rationale |
|----------|-----------|-----------|
| Step ordering | **Workflow** (orchestrator MUST follow) | total order declared |
| Subagent choice | **Workflow** (orchestrator MUST follow) | exact `@name` |
| Parallel fork | **Workflow** (orchestrator MUST follow) | explicit `parallel_group` |
| Retry count | **Workflow** (`on_failure.retry`) | explicit |
| Saga compensation | **Workflow** (`on_failure.compensate`) | explicit script |
| Replanning | **Forbidden** without human escalation | replanning = workflow.md edit |
| `(human)` gate | **User** | HITL law |

#### Split rule: what lives in CLAUDE.md vs workflow.md

| In `CLAUDE.md` (or `@import`-ed) | In `workflow.md` |
|----------------------------------|------------------|
| Global policies (risk caps, forbidden actions) | Per-step inputs, agent, task, output, verification |
| Subagent prompt body (the system prompt) | Reference to `@subagent-name` only |
| Skill registry pointer | Skills auto-load by `paths:` frontmatter (R02-PI-A5) [LOCAL-OK] |
| Schema registry directory | Per-step `schema:` field referencing a registry entry |
| Project-wide hooks (PreCompact dump, secret filter) | Nothing |
| Per-domain CLAUDE.md (e.g. `.claude/agents/CLAUDE.md`) | Nothing |
| MCP server registry | Per-step adapter usage if needed |

**Comparison**: CLAUDE.md in 1.2 is **smaller** because the workflow file carries the execution logic. In 1.1 the orchestrator must hold global policy in context throughout, so CLAUDE.md is the policy SOT; in 1.2 most decisions are pre-bound in the script.

---

### 구현 복잡도 분석

| 차원 | 평가 | 근거 |
|-----|------|------|
| **Authoring difficulty (작성)** | **High** | Authoring requires understanding all subagent names, schema IDs, script paths, FSM states, Saga compensations. A domain expert cannot write this without engineering support. Templates and code-gen help, but the file is verbose (the excerpt above is ~150 lines for 3 steps). |
| **Orchestrator config complexity** | **Low** | Orchestrator = parser + runner + validator. Most logic is in the workflow file or in cited scripts. Existing `workflow-template.md` infrastructure already supports this (Verification field exists, `(team)` syntax exists, `state.yaml` SOT exists). |
| **Probability of unexpected behavior** | **Low** | Same `workflow.md` produces same execution graph every time (LLM non-determinism is confined to within-step decisions — and even there, structured-output layer narrows it, R02-AT-A6). Idempotent re-runs are easy. |
| **Debuggability when a step fails** | **High** | Step N failed → exact agent, exact input path, exact verification predicate, exact retry count are all on disk. Reproducing the failure = run step N alone with the recorded input. This is the GitHub Actions / Airflow debugging model. |

---

### 강점 / 한계 / 반증 사례

**Strengths**:
- **Determinism** — same script + same input = same execution graph. R02-AT-A6's "idempotency 적용도 5/5" is fully realized.
- **Audit trail** — every decision traceable to a script line. Critical for an investment workflow (regulatory hygiene).
- **Saga support** — explicit `compensate` per step. Failed broker order can roll back position-marker updates, etc.
- **FSM clarity** — per-symbol state (idle → watching → entered → exit, R02-AT-A7) is naturally expressed.
- **Reuse of existing infrastructure** — `validate_workflow.py`, `validate_pacs.py`, `validate_review.py`, `state.yaml` SOT already match this style.

**Limits**:
- **Verbosity** — 3 tasks ≈ 150 lines. A real daily workflow (10-15 steps) is 500-700 lines. Risk of CLAUDE.md adherence-style degradation (R02-PI-A3 200-line warning is for CLAUDE.md, but cognitive load on a human author is real).
- **Brittle to environment change** — adapter rename, schema rename, script rename → every workflow file referencing them must change. Mitigated by registry indirection.
- **Replanning requires file edit** — market regime shift demands a new workflow version, not orchestrator-side adaptation. Operational overhead.
- **Parallelism is opt-in** — author must explicitly mark `parallel_group`. Forgotten parallelism = slower run, but **never wrong**, which is the intended tradeoff.

**Counter-examples — when this approach silently fails**:

1. **Drift between declared schema and actual subagent output**: Step 3 says `schema: vcp_candidates.schema.json`. Subagent silently returns a slightly different shape (extra field). Schema validation may PASS if loose; downstream step expects the old shape and produces garbage. → **Schema is not enough; field-level invariant tests required** (the existing `validate_traceability.py` pattern). R02-AT-A6: "schema는 맞지만 값이 거짓" 별도 검증.

2. **Saga compensation is non-commutative**: Step 7 wrote position-marker; compensate is "revert position-marker". But step 8 already submitted a partial order at the broker. Compensating step 7 doesn't unsubmit the order. → **Trading Saga limit confirmed in R02-AT-A6**: "주문 체결 후 보상 = 반대 주문 → 슬리피지·시장 영향으로 완전 복구 불가." Procedural workflow exposes this risk *honestly* (the `compensate` line forces the author to think about it); declarative workflow hides it.

3. **Forgotten parallel_group**: Author writes step 2 KR fetch and step 3 US fetch sequentially because the workflow template defaults to sequential. Runs work correctly but take twice as long. By KR/US session timing this can shift the proposal beyond a usable window. → **Not a correctness failure but an opportunity-cost failure**. Mitigation: lint rule "if two consecutive steps share no inputs/outputs, suggest parallel_group."

4. **CLAUDE.md compaction loses subagent registry pointer mid-run**: Orchestrator session crosses 150K, PreCompact strips the nested `.claude/agents/CLAUDE.md` that explained which agent does what. Workflow file still names `@vcp-screener`; orchestrator can still dispatch because the agent definition is read on demand. But cross-validation of agent capability vs declared step (e.g. "is `@vcp-screener` actually the right tool for the US small-cap universe?") is lost. → **R02-PI-A7 warning realized**: detailed instructions from early conversation may be lost. Mitigation: declare critical agent contracts in main `CLAUDE.md`, not nested.

---

### Top 3 필수 구현 요소

1. **Pre-flight schema/agent/script registry validator** — refuses to start a workflow that references a missing `@agent`, missing `schema`, or missing `script`. Catches authoring errors before any side effect. This is the GitHub Actions `yamllint` equivalent. Existing `validate_workflow.py` (W1-W8) can be extended.

2. **Saga compensation library** — a curated set of compensate scripts (`saga_rollback_step_*.py`) keyed by the kind of state mutation (SOT field write, cache write, order submission). Each step's `compensate:` line references one. **Without this, every workflow author re-invents rollback, badly.** Aligns with R02-AT-A6 PRD 함의: "모든 워크플로우 step에 compensating action 정의 의무화".

3. **FSM state inspector + replay** — given a workflow run ID, reconstruct per-step FSM state from the event-sourced `state.yaml` history; allow re-running a single step against frozen inputs. Critical for postmortem on failed trades. R02-AT-A7 Event Sourcing: "상태 = event stream의 reduce."

---

### LOCAL 태그 매핑

| 구성요소 | 태그 | 비고 |
|---------|------|------|
| `workflow.md` (procedural) | [LOCAL-OK] | 일반 텍스트 |
| Orchestrator runner | [LOCAL-PARTIAL] | 프로세스 로컬, LLM 호출은 API |
| Subagent dispatch via Task | [LOCAL-PARTIAL] | API 의존 |
| Pre-/post-processing scripts (Python) | [LOCAL-OK] | 완전 로컬 |
| Schema validation | [LOCAL-OK] | 완전 로컬 |
| FSM state in `state.yaml` (PyYAML) | [LOCAL-OK] | 디스크 파일 |
| Saga compensate scripts | [LOCAL-OK] | 완전 로컬 |
| Idempotency log (SQLite) | [LOCAL-OK] | 완전 로컬 |
| `(team)` Agent Teammate (R02-PI-A2) | [LOCAL-BLOCKED for backbone] | experimental, lead 죽으면 붕괴. EOD 분석은 가능 [LOCAL-PARTIAL] |
| Subagent `context: fork` (R02-PI-A5) | [LOCAL-PARTIAL] | 권장 |
| `validate_workflow.py` W1-W8 (existing) | [LOCAL-OK] | 완전 로컬 |
| `@translator` | [LOCAL-PARTIAL] | API 의존 |
| KRX/PyKRX library | [LOCAL-OK] | 로컬 패키지 |
| yfinance (US EOD) | [LOCAL-OK] | 로컬 패키지, 네트워크는 Yahoo 공개 endpoint |
| KIS API live order | [LOCAL-BLOCKED for this workflow] | 본 워크플로우는 analysis-only |
| Alpaca live order | [LOCAL-BLOCKED for this workflow] | 동일 |

> **결론 (1.2)**: 기존 `workflow-generator` 스킬·검증 스크립트·SOT 스키마와 거의 1:1 정합. 추가 구현 비용은 Saga compensation 라이브러리와 FSM inspector 정도.

---

## Branch 1.1 vs 1.2 비교

### 구성 요소별 적합한 접근

| 워크플로우 구성요소 | 더 적합한 분기 | 근거 |
|------|-----------|------|
| **데이터 수집 (EOD fetch, 시세 캐싱)** | **1.2 Procedural** | 데이터 정합성 + 재현성 절대 우선 (R02-AT-A6 결정성·재현성 적용도 5/5). 시장 캘린더·시점 검증이 정해진 절차. 어제와 오늘이 같은 코드 경로로 동작해야 한다. |
| **결정론적 스크리너 (VCP, CANSLIM, breadth indicators)** | **1.2 Procedural** | 입력·출력·임계값이 사전 정의 가능. 동일 데이터 → 동일 결과(코드 layer). LLM 비결정성이 끼어들 여지 없음 — 끼어들면 안 됨. |
| **포지션 사이저 / 리스크 계산** | **1.2 Procedural** | 자본 보호 = audit·재현성 절대 요구. R02-AT-A6: "모든 주문/상태 변경은 idempotency key". 표현 자유도가 위험. |
| **탐색적 리서치 (시장 환경 분석, 테마 탐지, 뉴스 인상 분석)** | **1.1 Declarative** | 무엇을 해야 하는지보다 무엇을 알아내야 하는지가 중요. 사용 가능한 데이터·도구 조합이 자주 바뀜. Plan-and-Execute의 강점. |
| **시나리오 분석 / brainstorm** | **1.1 Declarative** | 목표는 "다양한 시나리오 생성"; 절차를 묶으면 다양성 손실. |
| **포스트모텀 (signal-postmortem, trade journal)** | **1.1 Declarative** | 발견적 — 어디서 무엇이 잘못됐는지 미리 안다면 회고가 아님. |
| **휴먼-인-더-루프 게이트** | 둘 다 동일 | `(human)` syntax는 양쪽 모두 동일. 변화 없음. |
| **번역 (@translator)** | **1.2 Procedural** | 결과물 단위 1:1. 절차적 트리거가 안전. |
| **리뷰 (@reviewer / @fact-checker)** | **1.2 Procedural** | 검토 기준이 명시적일수록 검토 품질 ↑. 1.1에선 "exit_criteria를 만족했나"만 검토하지만, 1.2는 단계별 도메인 기준을 검토 가능. |
| **백테스트 / 시뮬레이션** | **1.2 Procedural** | 재현성이 본질. 동일 시드 + 동일 데이터 + 동일 절차 → 동일 결과. |
| **실시간 의사결정 (시장 중 적응)** | **1.1 Declarative** (단, 본 PRD scope 밖) | 시장 변화 대응 = replanning. 그러나 본 시스템은 EOD 분석만이므로 N/A. |
| **에러 복구 / Saga 보상** | **1.2 Procedural** | R02-AT-A6: 보상 액션 명시적 정의 의무. 1.1은 보상을 orchestrator가 결정 → 비결정성. |

**Aggregate verdict**:
- **본 PRD (한국+미국 EOD AI 투자 시스템)는 구조적으로 1.2 procedural 우위**. 자본·감사·재현성·결정성이 1순위. R02-AT-A7 PRD 함의: "트레이딩 시스템의 데이터·주문·상태 layer는 [고전 5 패턴]이 절대 우선".
- 단, **리서치 layer는 1.1 declarative**가 자연스럽고 1.2로 강제하면 작성 비용만 폭증함.

---

### 혼합 가능 여부 및 패턴

**Hybrid is not just possible — it is the actually-correct answer.** The R02-AT-A7 closing sentence is exactly the rule: *"검증된 인프라(5.2) 위에 modern agentic(5.1) 얹는다."*

#### Pattern H-1: Procedural backbone + declarative research pockets

```markdown
# Daily Workflow (Hybrid)

## Research
### 1. (declarative-pocket) Market environment analysis
- **Style**: declarative
- **Pocket spec**: pockets/market-env.declarative.md
- **Pocket exit**: state.yaml.outputs.market_env produced + schema-valid + pACS >= 70
- **Pocket budget**: max_wall_clock_sec: 600, max_retries: 2
- **Orchestrator authority**: full within pocket
- **On pocket failure**: escalate human (don't proceed without environment understanding)

## Planning  (procedural)
### 2. (team) EOD fetch ... [procedural as before]
### 3. VCP screening ... [procedural as before]
...

## Implementation (procedural)
### 7. Trade proposal ... [procedural as before]
```

The `(declarative-pocket)` marker tells the orchestrator: "for this single step, treat the referenced `pockets/*.declarative.md` as a 1.1-style spec; the *outputs* of the pocket plug back into the procedural backbone." The pocket has full orchestrator autonomy *within its boundary*; the backbone enforces step ordering and Saga.

**Why this works**:
- Procedural backbone preserves audit + Saga + determinism where it matters (capital-touching steps).
- Declarative pockets give Plan-and-Execute its strength (replanning) where it adds value (exploration).
- Boundary is the SOT write of the pocket's output — single writer rule preserved.

#### Pattern H-2: Procedural skeleton with declarative remediation

When a procedural step fails after `retry`, instead of escalating to human immediately, escalate to a declarative **remediation pocket** that tries lateral approaches:

```yaml
on_failure:
  retry: 3
  remediation_pocket: pockets/eod-fetch-remediation.declarative.md
  remediation_budget: { max_wall_clock_sec: 300 }
  escalate: human   # if pocket also fails
```

The pocket spec might say "if pykrx fails, try cached previous-day data + a 'degraded mode' flag in SOT". Adds resilience without losing determinism in the happy path.

#### Pattern H-3: Inverse — declarative outer, procedural cores

Less common but valid: a top-level declarative workflow that *references* sealed procedural sub-workflows for each capital-touching segment.

```yaml
declarative_workflow:
  goals:
    - intent: produce trade proposals for KR+US
      capabilities_needed: [eod-pipeline-kr, eod-pipeline-us, risk-checker]
      procedural_subworkflows:
        eod-pipeline-kr: subflows/kr-eod.procedural.md
        eod-pipeline-us: subflows/us-eod.procedural.md
        risk-checker: subflows/risk-check.procedural.md
```

The outer orchestrator decides *whether* to run KR, US, both, or neither (e.g. market closure detection); each sub-flow is sealed procedural. Useful if the outer scheduling is complex (multi-market timezone, holiday handling).

---

### 코드 수준 구체적 차이

These are not abstract "better/worse" — they are differences you can grep for on disk.

#### Difference 1: Step ordering

```diff
# Branch 1.1 (declarative)
- task:
-   id: vcp-screen
-   intent: "..."

# Branch 1.2 (procedural)
+ ### 3. VCP screening
+   step: 3
+   depends_on: [step 2]
```

In 1.1, `id: vcp-screen` is a stable name; the **runtime order is decided by the orchestrator at runtime**. In 1.2, `step: 3` *is* the order; the workflow file is the schedule.

#### Difference 2: Agent binding

```diff
# Branch 1.1
- capabilities: [vcp-pattern-detection]
- preferred_agents: [@vcp-screener]

# Branch 1.2
+ agent: @vcp-screener
+ model: sonnet
```

1.1 expresses *preference*. If `@vcp-screener` is missing, orchestrator picks any agent with `vcp-pattern-detection` capability — or escalates. In 1.2, missing agent = pre-flight failure, workflow refuses to start. **Runtime behavior: 1.1 may quietly substitute; 1.2 explicitly fails.**

#### Difference 3: Dependency declaration

```diff
# Branch 1.1
- (none — inferred from inputs/outputs semantic match)

# Branch 1.2
+ depends_on: [step 2]
+ parallel_group: pg-eod-fetch
```

Runtime: same `state.yaml` content but different sequences are possible in 1.1. In 1.2, sequence is fully determined.

#### Difference 4: Fork/join

```diff
# Branch 1.1 (excerpt)
- # tasks kr-eod-fetch and us-eod-fetch share no outputs
- # orchestrator MAY parallelize
- parallel_default: allowed-when-no-shared-output

# Branch 1.2 (excerpt)
+ ### 2. (team) EOD fetch — KR + US in parallel
+   Team: eod-fetch
+   Tasks:
+     - @kr-eod-fetcher: ...
+     - @us-eod-fetcher: ...
+   Join: step 3
+   Parallel_group: pg-eod-fetch
```

In 1.1 the orchestrator decides at runtime to fork; the runtime trace contains the decision but the source has no fork marker. In 1.2 the fork is visible on disk; a code reviewer can see "we parallelize KR/US here."

#### Difference 5: Exit criteria

```diff
# Branch 1.1
- exit_criteria:
-   - produced(artifact: kr_eod_ohlcv)
-   - quantitatively(metric: row_count, op: ==, value: len(watchlist.kr))

# Branch 1.2
+ Verification:
+   - [ ] row_count == len(workflow.watchlist.kr) (structural completeness)
+   - [ ] nan_ratio <= 0.0 in close/volume (data integrity)
+   - [ ] all_dates == session_date.kst (pipeline continuity, source: SOT)
```

Almost the same content; **the difference is who evaluates them**:
- 1.1: orchestrator must understand the predicate vocabulary (`produced(...)`, `quantitatively(...)`) and dispatch evaluator.
- 1.2: existing `validate_*.py` scripts evaluate against the Verification checklist (existing infrastructure, R01/R02 confirmed).

#### Difference 6: Failure handling

```diff
# Branch 1.1
- budget: { max_retries: 3, max_wall_clock_sec: 120 }
- # compensation is orchestrator's call (Saga policy in CLAUDE.md global)

# Branch 1.2
+ On_failure:
+   retry: 3
+   compensate: rm cache/eod/kr_{session_date}.parquet
+   escalate: human
```

1.1 makes compensation a global policy; 1.2 makes it a per-step contract. **For trading, R02-AT-A6's PRD 함의 mandates per-step compensation.** This is a substantive correctness difference, not stylistic.

#### Difference 7: SOT writes

Both branches honor 절대 기준 2 (single-writer SOT). The difference is **timing visibility**:

- 1.1: orchestrator commits SOT at points it decides. Author cannot easily reason about "between which two side-effects does the SOT update happen?"
- 1.2: each step's outputs commit at step exit. Side-effect ordering is explicit.

For an investment system, **deterministic side-effect ordering matters** (e.g. cache parquet must exist before the SOT entry pointing at it). 1.2's explicitness is a feature.

#### Difference 8: File size and review surface

| Metric | 1.1 (3 tasks) | 1.2 (3 tasks) |
|--------|---------------|----------------|
| Lines | ~60 | ~150 |
| Code reviewer time per step | low | medium |
| Authoring tools needed | template + capability registry doc | template + agent registry + schema registry + script registry |

For a daily workflow with 10-15 steps:
- 1.1: ~250 lines on disk; orchestrator carries 80% of the runtime logic.
- 1.2: ~700 lines on disk; runtime is mechanical.

#### Difference 9: Replay / reproducibility

```diff
# Branch 1.1 — replay attempt
- run again with same workflow.md + same SOT initial state
- orchestrator may produce a different DAG (LLM non-determinism, R02-AT-A6)
- → results not bit-exact reproducible

# Branch 1.2 — replay
+ run again with same workflow.md + same SOT initial state
+ same step order, same agent dispatch, same inputs
+ within-step LLM still non-deterministic, but bounded by schema
+ → results idempotent at workflow-graph level (still LLM-noisy at outputs)
```

For trade journal / postmortem use cases, **1.2 is materially more useful**.

---

## 파킹 로트

The following items surfaced during research but exceed Branch 1.1/1.2 scope, or need further verification before commitment.

1. **Sub-workflow composition syntax** — Pattern H-3 (declarative outer + procedural inner) implies a referencing mechanism (`subflows/*.procedural.md`). The current `workflow-template.md` has no sub-workflow concept. Designing the sub-workflow import grammar (parameter passing, schema interfaces, SOT namespace isolation) is a separate research thread.

2. **Multi-session orchestration across KST/EST timing** — R02-PI-A7 confirms ~150K compaction threshold; a single session cannot span 16:30 KST (KR close) + 06:30 KST (US close) without compaction risk. The cross-session handoff mechanism (which subset of SOT to reload via SessionStart hook, how to avoid stale state) is unsolved for either branch.

3. **Capability registry schema** — Branch 1.1 needs a `capability → agent` registry. Branch 1.2 implicitly does too (via agent frontmatter `description`). Should this be a single canonical file (`.claude/capability-registry.yaml`) or derived from subagent frontmatter? R02-PI-A2 confirms subagent description triggers auto-delegation but doesn't formalize capability taxonomy.

4. **LLM lesson decay + regime tag implementation** — R02-AT-A2 mandates "Reflexion lesson timestamp + regime tag." Neither branch's workflow.md design addresses where these lessons live (`.claude/lessons.md`?) or how the orchestrator filters by regime. This is an orthogonal axis (memory architecture) but interacts with workflow design.

5. **Saga compensation library taxonomy** — Procedural workflow's strength depends on a shared library of compensate scripts. What set of standard compensations is required? (SOT field revert, cache file delete, broker reversal — explicitly **partial** per R02-AT-A6 PRD 함의). Need a separate axis investigation: "What rollback primitives does an EOD investment workflow need?"

6. **Determinism boundary — within-step LLM call** — Both branches confine LLM non-determinism to *within-step* operation (subagent's analysis), bracketed by structured-output schema validation. Whether this is sufficient for "audit-grade" reproducibility (a regulatory question if real capital is at risk) is undetermined. R02-AT-A6 explicitly says "동일 prompt → 동일 답 보장 불가" — so even structured-output may produce different numerical values run-to-run.

7. **`/fork-session` vs `EnterWorktree` choice for parallel research** — R02-PI-A2 distinguishes `/fork-session` (transcript clone, memory isolated) and `EnterWorktree` (FS isolation, session-cwd swap). For Branch 1.1 pocket parallelism or Branch 1.2 `(team)` execution, which mechanism gives better safety with KR/US workflow concurrency? Unresolved.

8. **`disable-model-invocation` skill gating for risk-critical steps** — R02-PI-A5 PRD 함의: order submission skills should be `disable-model-invocation: true`. The workflow.md doesn't currently express "this step uses a user-gated skill" — both branches need a way to surface this, possibly through subagent's `skills:` frontmatter, but interaction with workflow author intent needs design.

9. **MicroCompact unpredictability mid-step** — R02-PI-A7 notes MicroCompact runs every turn at warning threshold, removes redundant tool output. For procedural workflow with multi-tool steps, this could remove an intermediate computation result. Mitigation strategy (force-persist-to-disk before next tool call?) is undefined.

10. **Cross-style validator** — If hybrid workflows mix 1.1 pockets in 1.2 backbones, the existing `validate_workflow.py` (W1-W8) likely expects pure procedural. Hybrid validation rules need design.

11. **Branch 1.1 capability matching algorithm** — Vague semantic descriptor matching could exact-match, prefix-match, embedding-match. Each has failure modes. Need a specific spec before 1.1 is implementable.

12. **TaskStop / EnterWorktree / ExitWorktree** deferred Claude Code tools — not loaded into context here; their schemas may add capability beyond what R02-PI-A2 cataloged. Worth fetching when implementing.

---

## 조사 메모

### Round-02 digests consulted

- `R02-PI-A2-subagent-fork-worktree` — subagent isolation, Teammate experimental + lead SPOF, `/fork-session` semantics, EnterWorktree FS isolation. [Branch 1.2 parallel pattern, 1.1 fork decision]
- `R02-PI-A3-claudemd-hierarchy` — CLAUDE.md concat-loading, 200-line adherence cliff, nested CLAUDE.md compaction loss, claudeMdExcludes. [Both branches — split rule between CLAUDE.md and workflow.md]
- `R02-PI-A5-skill-system` — Skill listing budget 1% / description 1536 chars cap / 5K-25K body cap / `disable-model-invocation` / `paths:` frontmatter / `context: fork`. [Both branches' subagent/skill dispatch]
- `R02-PI-A7-context-compaction` — ~150K hardcoded threshold (Issue #34202), MicroCompact, /compact, /clear, session JSONL persistence. [Multi-market timing, parking lot #2]
- `R02-AT-A2-planning-reflection` — Plan-and-Execute / Reflexion / Voyager skill library / AutoGPT 반면교사. Lesson decay + regime tag mandate. [Branch 1.1 theoretical lineage]
- `R02-AT-A6-determinism` — LLM non-determinism sources, Idempotency, Structured layer, Saga + trading Saga partial reversibility limit. [Both branches — Branch 1.2's strength claim]
- `R02-AT-A7-classical-principles` — Unix / FSM / Bulkhead-CB / Event Sourcing / Hexagonal. "검증된 인프라 위에 modern agentic 얹는다." [Branch 1.2 theoretical backbone, hybrid pattern justification]
- `R01-WA-A1-pipeline-unit` — task / session / prompt chain trade-off matrix. Recommendation: outer = task unit (procedural), inner research = prompt chain (declarative-like). [Hybrid pattern H-1 precedent]
- `R01-WA-A4-claudemd-hierarchy` — CLAUDE.md hierarchy, token budget cap proposal, import depth. [Split rule reinforcement]

### Reference workflow infrastructure consulted

- `.claude/skills/workflow-generator/SKILL.md` — existing skill is **procedural-leaning** (numbered steps, Verification field, Translation field, Inherited DNA). Branch 1.2 = continuation; Branch 1.1 = significant departure.
- `.claude/skills/workflow-generator/references/workflow-template.md` — `(team)`, `(human)`, `(hook)` syntax already exists. Used in Branch 1.2 excerpt.
- `.claude/skills/workflow-generator/references/state.yaml.example` — SOT schema has `outputs`, `active_team`, `autopilot`, `pacs`, `verification.retries`, `domain_knowledge`. Branch 1.2 maps 1:1; Branch 1.1 needs `outputs` keyed by artifact name (semantic descriptor) rather than `step-N`.
- `CLAUDE.md` (project) — 절대 기준 1 (품질) / 2 (SOT) / 3 (CCP) are constants across both branches. Hook infrastructure (block_destructive_commands, output_secret_filter, predictive_debug_guard, validate_workflow) is style-agnostic — works for both.

### BLOCKED options (explicitly excluded)

- **Anthropic Agent Teammate as 24/7 trading backbone** — [LOCAL-BLOCKED]. R02-PI-A2: experimental, lead death = total collapse, `/resume` doesn't restore in-process teammates. May be used for EOD batch analysis only ([LOCAL-PARTIAL]).
- **Submission of live orders to KIS/Alpaca** — [LOCAL-BLOCKED for this PRD scope]. Per `Forbidden globally` policy in both workflow examples. Future axis if/when broker integration is approved.
- **WebFetch / WebSearch for market data fetch** — [LOCAL-BLOCKED]. Replace with local libraries: PyKRX (KR EOD), yfinance (US EOD), local financial-modeling-prep cache if needed.
- **Long single session 24h+** — [LOCAL-BLOCKED architecturally]. R02-PI-A7: 150K threshold + 15% utilization at 1M context = compaction unavoidable. Forces per-market fresh sessions in both branches.
- **Workflow-internal LLM seed-based determinism** — [LOCAL-BLOCKED]. R02-AT-A6: Claude API has no seed. Structured-output layer is the only available determinism boundary; isolates non-determinism within steps.

### Net recommendation (research output, not a binding decision)

For the **stated PRD scope (local-only KR + US EOD AI investment workflow)**:
- **Default style = Branch 1.2 Procedural**. Justification: capital protection + audit reproducibility + Saga compensation + tight alignment with existing `workflow-generator` skill and validation infrastructure.
- **Allow Branch 1.1 declarative pockets** for exploratory research, scenario analysis, market environment assessment.
- **Forbid pure Branch 1.1** for the daily backbone — its replanning flexibility is a structural risk against R02-AT-A6's idempotency requirement for capital-touching paths.
- **Hybrid Pattern H-1 (procedural backbone + declarative pockets)** is the recommended target architecture.

The split is not "Branch X wins"; it is "different layers of the system need different contracts, and the workflow script syntax must support both with a clean boundary at the SOT write point."
