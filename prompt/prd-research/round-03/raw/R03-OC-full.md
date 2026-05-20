---
id: R03-OC-full
round: 3
teammate: OC
axis_id: X
axis_name: Agent Orchestration Coder 전체 raw (Branch 2.1 Centralized + Branch 2.2 Distributed Swarm)
canonical_axis: orchestration-pattern  # 다축
kind: raw
raw_full: true
agent_id: a2e0450fa8f1aba64
agent_duration_ms: 525224
agent_output_tokens: 68332
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  orchestrator-subagent 패턴 + Task Management + /fork + Agent Teams 활용을
  Centralized vs Distributed(Swarm) 으로 표현하는 두 접근 각각에 대해
  의사 코드/구조 예시 + LOCAL 태그 + 반증 사례까지 산출. Phase 1.
sources:
  - "R02-PI-A2-subagent-fork-worktree (Subagent 단방향 회신 / Agent Teams EXPERIMENTAL)"
  - "R02-PI-A1-hooks (Hook event catalog)"
  - "R02-PI-A3-claudemd-hierarchy"
  - "R02-PI-A7-context-compaction"
  - "R02-AT-A3-multi-agent-patterns (CAMEL/Debate/AutoGen/MetaGPT/Swarm 거부)"
  - "R02-AT-A1-agent-paradigms (ReAct/CoT/ToT/LATS)"
  - "R02-AT-A4-memory-architecture"
  - "R02-AR-A2-process-persistence (24/7 backbone)"
  - "R02-AR-A4-file-locking (SOT single-writer SQLite WAL)"
  - "R02-LM-A4-tool-calling-paradigms (parallel tool use 5-15% 실패율)"
  - "R01-WA-A6-multi-teammate"
linked:
  - R02-PI-A2-subagent-fork-worktree
  - R02-PI-A1-hooks
  - R02-AT-A3-multi-agent-patterns
  - R02-AR-A2-process-persistence
  - R02-AR-A4-file-locking
  - R02-LM-A4-tool-calling-paradigms
  - R01-WA-A6-multi-teammate
saas_flag: false
unresolved:
  - "OC-P1 /fork-session vs EnterWorktree 정확한 사양 차이"
  - "OC-P2 Claude Code 동시 subagent 실행 cap 미문서화"
  - "OC-P3 Agent Teams CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1 production-readiness 시점"
  - "OC-P4 Parallel tool use 실패율 5-15% 정량 측정"
  - "OC-P5 query_workflow.py distributed 모드 확장 가능 여부"
  - "OC-P6 KR 브로커 (KIS, LS) 자체 MCP 우선순위"
  - "OC-P7 output_secret_filter.py distributed mailbox 적용"
  - "OC-P8 macOS LaunchDaemon user keychain 접근 한계"
  - "OC-P9 24h+ 환각 회귀 완화 메커니즘"
  - "OC-P10 Distributed L0-L2 게이트 latency 폭증"
  - "OC-P11 Self-Verification + backtest 결합 구체 패턴"
  - "OC-P12 Centralized orchestrator 사망 시 in-process subagent 복구"
  - "OC-P13 Agent Teams mailbox vs 본 시스템 state/mailbox 구조 충돌"
  - "OC-P14 bull/bear/quant Debate echo chamber 회피"
  - "OC-P15 Distributed PreCompact 각 worker 독립 가능성"
notes: |
  Raw verbatim preservation. Agent의 메타 발언 ("Now I have enough grounding.") 포함.
  OC는 5 teammate 중 두번째 완료, output_tokens 68K, 가장 긴 duration (525s).
  핵심 발견: R02-AT-A3 "Swarm 거부 — sub-agent 격리 제약" 으로 Centralized 5/5,
  Distributed 는 file-mediated 변종으로만 가능.
---

Now I have enough grounding. Let me draft the comprehensive report.

# Round-03 / OC — Agent Orchestration Coder

> **Scope**: Local-only KOSPI/KOSDAQ + US stock AI agentic workflow on personal PC, orchestrated by Claude Code. Two branches: 2.1 Centralized vs 2.2 Distributed (Swarm). Every concrete pattern tagged `[LOCAL-OK|PARTIAL|BLOCKED]`. All claims grounded in round-02 PI/AT/AR/LM digests.
>
> **Key constraint from R02-AT-A3**: "Swarm 거부: sub-agent 격리 제약. Hierarchical only (main 경유)." This finding does NOT exclude Branch 2.2 from analysis — it constrains HOW distributed orchestration must be implemented inside Claude Code (file-based handoff, not direct agent-to-agent messaging).

---

## Branch 2.1 — Centralized Orchestration

### 관점

**정의**: 단일 Orchestrator 에이전트가 `workflow.md`를 파싱·분해하고, 모든 Subagent (또는 Agent Team teammate)에 작업을 디스패치하며, 결과를 수집·품질 검증·SOT에 commit한다. **모든 제어 흐름이 Orchestrator 컨텍스트에 집중**된다.

**근거**:
- R02-PI-A2 (subagent-fork-worktree.md): "**Subagent**: 동일 세션 내 별도 context window spawn. 부모 history 미공유. **summary만 회신**. nested subagent 불가(Plan agent로만 우회)" → Subagent는 부모(Orchestrator)에게 단방향으로만 보고하므로 **자연스러운 hierarchical 패턴**.
- R02-AT-A3 (multi-agent-patterns.md): "Hierarchical (BDI, Rao 1991): **5/5 적용도** — Claude Code 기본 구조"
- R02-AT-A3: "**Swarm 거부**: sub-agent 격리 제약. Hierarchical only (main 경유)" → Claude Code의 격리 제약은 Centralized를 default position으로 만든다.
- R02-AT-A3: MetaGPT SOP-driven (PM → Architect → Engineer → QA) **5/5 적용도** — "본 PRD 워크플로우의 직접 영감"

**철학적 위치**: AgenticWorkflow 부모 시스템의 `.claude/agents/reviewer.md` / `fact-checker.md` / `translator.md` 패턴이 이미 Centralized이다 — Orchestrator(main thread)가 Read/Write를 담당하고, Reviewer는 read-only로 검토 후 보고서만 반환한다 (`reviewer.md` line 17: "You have NO write, edit, or bash tools... Your output is your review report, which the Orchestrator will write to `review-logs/`").

이 패턴을 자식 시스템(KR+US 주식 워크플로우)에 **DNA 유전**으로 그대로 옮긴다.

---

### Orchestrator–Subagent 패턴 설계 (의사 코드/구조 예시)

#### 책임 매트릭스

| 영역 | Orchestrator | Subagent |
|---|---|---|
| `workflow.md` 파싱 | Yes | No (메타 모름) |
| Task 분해 | Yes (TaskCreate) | No |
| Subagent 호출 | Yes (`Agent` tool) | No (nested 불가) |
| SOT 쓰기 | **Yes (단독)** | No (read-only 권장) |
| 도메인 분석 | No | Yes (단일 책임) |
| 품질 게이트 (L0~L2) | Yes (검증·재시도 결정) | No |
| 결과 회신 | — | Yes (구조화된 summary) |

**핵심 원칙 (절대 기준 2)**: SOT 쓰기는 Orchestrator만. Subagent는 자기 컨텍스트에서 분석 후 텍스트 결과만 반환. Orchestrator가 받아서 `state/sot.sqlite` 또는 `state/workflow.jsonl`에 commit한다. R02-AR-A4: "SOT를 SQLite로 두면 file lock 문제 자동 해결 (ACID 보장)" → Orchestrator-only writer + SQLite WAL = 동시성 안전.

#### Subagent 분류 (KR+US 주식 도메인)

```
.claude/agents/
├── kr-screener.md         (KOSPI/KOSDAQ 1차 스크리닝)
├── us-screener.md         (US 1차 스크리닝, FinViz/FMP)
├── fundamental-analyst.md (재무제표 정량 분석)
├── technical-analyst.md   (차트·패턴, R02-AT-A4: 표는 코드 추출, LLM은 해석)
├── risk-officer.md        (포지션 사이징·VaR)
├── portfolio-synthesizer.md (KR×US 통합 결정)
├── reviewer.md            (부모에서 유전 — Enhanced L2)
├── fact-checker.md        (부모에서 유전 — claim-by-claim 검증)
└── translator.md          (부모에서 유전 — EN→KO)
```

도메인 Subagent는 **단일 책임**을 갖고, 반환 포맷은 strict JSON으로 강제 (R01-WA-A6: "구조화 결과 받으려면 sub-agent에게 'JSON으로만 출력' 강제 명령 필요. LLM 비결정성 → 100% 신뢰 어려움").

#### Delegation Rule (decision tree)

```python
def should_delegate(task) -> Literal["main", "subagent", "fork", "team"]:
    # R02-PI-A7: "task당 fresh session 안전" — 컨텍스트 보존 우선
    if task.estimated_tool_calls >= 10 or task.estimated_output_tokens >= 5000:
        # 큰 작업은 Orchestrator 컨텍스트 오염 방지를 위해 격리
        return "subagent"
    if task.requires_deep_domain_expertise:
        # 전문성 위임 (P2)
        return "subagent"
    if task.type == "scenario_branch" and len(task.scenarios) >= 2:
        # 예: "FOMC 25bp 인하 vs 동결" 분기 시나리오
        return "fork"  # /fork-session 으로 transcript 복제
    if task.type == "concurrent_specialist_debate":
        # 예: bull/bear/quant 동시 분석
        return "team"  # Agent Teams (EXPERIMENTAL, 주의)
    return "main"  # 가볍고 SOT 직접 갱신
```

#### Concrete 의사 코드 — KR 스크리닝 → US 교차 검증 → 통합 포트폴리오 결정

```python
# orchestrator.py (개념적 의사 코드 — 실제로는 Claude Code main agent의
# tool call 시퀀스로 구현됨. 도구: Task / Read / Write / Edit / Agent tool)

def run_daily_workflow():
    # === 0. Setup ===
    sot = SOT("state/workflow.sqlite")  # SQLite WAL (R02-AR-A4)
    workflow = parse_workflow_md("workflow.md")
    run_id = generate_run_id()  # ULID
    sot.write_run_started(run_id)

    # === 1. Task graph 생성 ===
    # TaskCreate 도구로 의존성 그래프 구성
    t_kr = TaskCreate(
        title="KR screening (KOSPI/KOSDAQ)",
        agent="kr-screener",
        depends_on=[],
    )
    t_us = TaskCreate(
        title="US screening",
        agent="us-screener",
        depends_on=[],
    )
    t_cross = TaskCreate(
        title="Cross-market correlation",
        agent="fundamental-analyst",
        depends_on=[t_kr.id, t_us.id],
    )
    t_risk = TaskCreate(
        title="Risk + position sizing",
        agent="risk-officer",
        depends_on=[t_cross.id],
    )
    t_decision = TaskCreate(
        title="Unified portfolio decision",
        agent="portfolio-synthesizer",
        depends_on=[t_risk.id],
    )

    # === 2. 병렬 실행: KR + US 스크리너 (독립) ===
    # Claude Code: 단일 어시스턴트 turn에 여러 Agent tool call을 묶어 parallel emit
    # (R02-LM-A4: parallel tool use 5-15% 실패율 — retry 필요)
    results_parallel = parallel_dispatch([
        AgentCall(
            subagent_type="kr-screener",
            isolation="worktree",  # R02-PI-A2: cwd 격리
            prompt=render_prompt(t_kr, sot.snapshot_for(t_kr)),
            output_schema=KrScreenerOutput,  # Pydantic
        ),
        AgentCall(
            subagent_type="us-screener",
            isolation="worktree",
            prompt=render_prompt(t_us, sot.snapshot_for(t_us)),
            output_schema=UsScreenerOutput,
        ),
    ])

    # === 3. 결과 검증 + SOT commit (Orchestrator 단독) ===
    for task_id, raw in results_parallel.items():
        parsed = validate_or_retry(
            raw=raw,
            schema=task_schema(task_id),
            max_retries=3,  # parallel 실패 5~15% 대비
        )
        # L0: Anti-Skip Guard — output 존재 + 비어있지 않음
        assert parsed.candidates, f"task {task_id} returned empty"
        # L1: Verification Gate — 도메인 규칙
        verify_market_data_freshness(parsed)
        # SOT atomic commit
        sot.write_task_result(run_id, task_id, parsed)
        TaskUpdate(task_id, status="completed")

    # === 4. 의존 작업: 교차 검증 ===
    # depends_on이 완료될 때까지 blocked
    kr_result = sot.read_task_result(t_kr.id)
    us_result = sot.read_task_result(t_us.id)

    cross_raw = AgentCall(
        subagent_type="fundamental-analyst",
        isolation="worktree",
        prompt=render_cross_prompt(kr_result, us_result),
        output_schema=CrossMarketOutput,
    ).run()

    cross = validate_or_retry(cross_raw, CrossMarketOutput)
    sot.write_task_result(run_id, t_cross.id, cross)

    # === 4.5. L1.5 pACS Self-Rating + L2 Adversarial Review ===
    pacs_self = cross.pacs  # subagent 자체 평가
    review = AgentCall(
        subagent_type="reviewer",  # 부모 DNA 유전
        isolation="worktree",
        prompt=f"Review {t_cross.title} output. Generator pACS = {pacs_self}. "
               f"Artifact: {sot.artifact_path(t_cross.id)}",
    ).run()

    if review.verdict == "FAIL":
        # Bounded retry — ULW I-3, R02-PI-A7
        if cross.attempt < 3:
            return retry_task(t_cross, hints=review.critical_issues)
        else:
            sot.escalate(t_cross.id, "human_review_required")
            return  # autopilot이 사람을 부르거나 보수적 폴백

    # === 5. 리스크 + 통합 결정 ===
    risk = AgentCall(subagent_type="risk-officer", ...).run()
    sot.write_task_result(run_id, t_risk.id, risk)

    decision = AgentCall(subagent_type="portfolio-synthesizer", ...).run()
    sot.write_task_result(run_id, t_decision.id, decision)

    # === 6. 최종 fact-check + translation (옵션) ===
    fact_check = AgentCall(
        subagent_type="fact-checker",
        prompt=f"Fact-check {sot.artifact_path(t_decision.id)}",
    ).run()
    sot.write_review(run_id, "fact_check", fact_check)

    # Translation은 텍스트 산출물에 한해
    if workflow.translate:
        translate_call = AgentCall(
            subagent_type="translator",
            prompt=f"Translate {sot.artifact_path(t_decision.id)} to Korean",
        ).run()

    sot.write_run_completed(run_id)
```

#### 반환 포맷 강제 — Subagent 출력 스키마 예시

```yaml
# .claude/agents/kr-screener.md frontmatter 또는 system prompt 마지막에 강제
---
name: kr-screener
description: KOSPI/KOSDAQ daily screener — single-task, JSON-only output
model: opus
tools: Read, Bash, WebFetch
maxTurns: 30
---
...
## Output Contract (MANDATORY)
You MUST return ONLY a JSON code block at the end:
```json
{
  "run_id": "01HXYZ...",
  "market": "KR",
  "as_of": "2026-05-19T15:30:00+09:00",
  "candidates": [
    {"ticker": "005930", "name": "Samsung Electronics",
     "score": 0.87, "reasons": ["..."], "raw_metrics_path": "..."}
  ],
  "pacs": {"F": 88, "C": 92, "L": 85, "min": 85},
  "warnings": [],
  "data_sources": ["KIS REST /v1/quotations/...", "..."]
}
```
- Schema violation → Orchestrator가 max 3회 retry (R02-LM-A4 parallel 실패 대비).
- 정량 데이터(가격·재무)는 Bash 도구로 코드가 추출 후 LLM은 해석만 (R02-AT-A4 T8: "표 데이터 LLM 직접 해석 금지").
```

---

### Task Management System 활용

Claude Code의 deferred tool 카탈로그에 `TaskStop`이 존재하며, 본 환경의 `TaskCreate`/`TaskUpdate`는 표준 도구다 (round-02 PI 디지스트 + 본 시스템의 `query_workflow.py` 가 SOT task graph 관측을 가정).

#### 라이프사이클

```
pending → in_progress → completed
                     ↘ blocked (dependency unmet)
                     ↘ failed (max retries exceeded)
                     ↘ escalated (L2 FAIL 후 사람 호출)
```

#### Orchestrator의 Task graph 운영 패턴

```python
# 1. Task 생성 — workflow.md 기반
for step in workflow.steps:
    TaskCreate(
        id=step.id,
        title=step.name,
        agent=step.agent,
        depends_on=step.depends_on,    # blocked-by
        timeout_sec=step.timeout or 1800,
        retry_budget=3,                # ULW I-3
    )

# 2. Ready queue 선택 — dependency 만족 + status=pending
ready = sot.query("""
  SELECT id FROM tasks
   WHERE status='pending'
     AND NOT EXISTS (
       SELECT 1 FROM task_deps d
        WHERE d.task_id=tasks.id
          AND d.depends_on_id NOT IN
              (SELECT id FROM tasks WHERE status='completed')
     )
""")

# 3. 병렬 limit — Claude Code 동시 실행 cap 미문서화 (R02-PI-A2 한계)
# → 보수적으로 동시 3 worker로 제한
for batch in chunked(ready, n=3):
    parallel_dispatch([
        AgentCall(subagent_type=t.agent, prompt=...)
        for t in batch
    ])

# 4. PostToolUse hook으로 자동 update
#   → update_work_log.py (이미 존재) 가 9개 도구 추적
#   → 추가로 task 완료 마커를 SOT에 atomic write
```

#### Dependency 검증 — "predecessor completion" 의 의미

R02-PI-A2 공식 limitation: "Task status can lag — teammates sometimes fail to mark tasks as completed, which blocks dependent tasks." → **status=completed 만으로 신뢰하면 안 된다.** 추가 검증:

```python
def is_actually_completed(task_id) -> bool:
    # Three-source verification
    s1 = sot.task_status(task_id) == "completed"
    s2 = sot.artifact_exists(task_id)      # 실제 결과 파일 존재
    s3 = sot.artifact_size(task_id) > MIN_SIZE  # 비어있지 않음
    return s1 and s2 and s3
```

이는 본 시스템의 L0 Anti-Skip Guard와 정확히 일치한다 — task 단위까지 끌어내린 동일 패턴.

#### Blocked-by chain 사후 점검

```bash
# .claude/hooks/scripts/query_workflow.py (이미 존재) 활용
python query_workflow.py blocked   # blocking chain 출력
python query_workflow.py weakest   # 가장 낮은 pACS step
python query_workflow.py retry     # retry budget 소진 step
```

이 도구는 Orchestrator가 자기 진행 상태를 self-introspect할 수 있게 한다 (메타 인지).

---

### `/fork` / Agent teams 활용

#### `/fork-session` — 시나리오 분기

**언제 사용**:
- "FOMC 25bp 인하 시 vs 동결 시" 같은 대조 가설 병렬 탐색 (R01-WA-A6 시나리오 예시)
- 동일 데이터에 두 가지 전략(Momentum vs Mean Reversion) 시뮬레이션 후 회수
- Orchestrator 본세션은 불변, fork된 세션은 독립 진행

**메커니즘**:
- R02-PI-A2: "transcript 복제 + 새 session ID. 부모 세션 불변, 메모리 공유 없음."
- Fork된 세션은 별도 conversation.jsonl (R02-PI-A7) 에 영속됨.
- **결과 회수**: fork 세션의 결과는 SOT 파일 commit 또는 별도 artifact 디렉토리에 출력 → Orchestrator가 `Read` tool로 회수.

**의사 코드**:

```python
def explore_branching_scenarios(question, scenarios):
    """3개 시나리오 분기 → 결과 회수 → Orchestrator가 통합"""
    fork_handles = []
    for sc in scenarios:
        handle = fork_session(
            initial_prompt=f"Analyze under scenario: {sc.label}\n{question}",
            output_artifact_path=f"state/forks/{run_id}/{sc.label}.json",
        )
        fork_handles.append((sc, handle))

    # Orchestrator는 fork 세션을 직접 모니터 못함 — file polling이 현실적
    for sc, handle in fork_handles:
        wait_for_artifact(handle.output_artifact_path, timeout=1800)

    # 모더레이터 패턴 (R02-AT-A3 Debate)
    branches = [
        sot.read_artifact(f"state/forks/{run_id}/{sc.label}.json")
        for sc, _ in fork_handles
    ]
    moderator_result = AgentCall(
        subagent_type="portfolio-synthesizer",
        prompt=render_moderator_prompt(branches),
    ).run()
    return moderator_result
```

**한계 (R02-PI-A2 + R02-PI-A7)**:
- Fork 세션은 부모 history 미공유 → 컨텍스트 다시 빌드 비용.
- 본 환경의 deferred tool `EnterWorktree`/`ExitWorktree` 와 `/fork` 의 관계 정확한 사양 unverified (R01-WA-A6 #4).
- 가설: fork = transcript clone (메모리 분리), worktree = cwd/FS 분리, 둘은 직교. 시나리오 분기엔 fork, 동일 코드베이스 격리 실행엔 worktree.

#### Agent Teams (Teammates)

**언제 사용**:
- bull-analyst × bear-analyst × quant-analyst 가 **동시·동등** 의견 — single shared task pool에서 협업
- Lead = portfolio-synthesizer, workers = 분석가들

**전제 조건 (R02-PI-A2)**:
- `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`
- Claude Code v2.1.32+
- `~/.claude/teams/{team}/config.json`

**의사 코드**:

```yaml
# ~/.claude/teams/bull-bear-quant/config.json
{
  "lead": "portfolio-synthesizer",
  "members": [
    {"name": "bull-analyst",  "agent_file": ".claude/agents/bull-analyst.md"},
    {"name": "bear-analyst",  "agent_file": ".claude/agents/bear-analyst.md"},
    {"name": "quant-analyst", "agent_file": ".claude/agents/quant-analyst.md"}
  ],
  "shared_task_list": "state/team-bbq-tasks.sqlite",
  "mailbox_dir": "state/team-bbq-mailbox/"
}
```

```python
# Orchestrator perspective
team_result = SpawnTeam(
    team_name="bull-bear-quant",
    task=f"Analyze ticker {ticker} for entry decision.",
    timeout=3600,
)
# Lead가 최종 합의문을 회신
```

**치명적 한계 (R02-PI-A2)**:
1. **Experimental** — 안정성 보증 없음
2. **Lead 죽으면 전체 붕괴** — single point of failure 인 Lead Claude Code 인스턴스
3. **`/resume`·`/rewind` 시 in-process teammate 미복원**
4. **Nested team 불가**
5. **Per-teammate permission mode 불가**

**판단**: 본 PRD에서는 **EOD 분석·리서치 한정** 으로만 사용. 24/7 자동매매 backbone 금지 (R02-PI-A2 PRD 함의).

#### 결과 병합 전략

| 패턴 | 적용 시나리오 | 구현 |
|---|---|---|
| **Orchestrator-as-moderator** | bull/bear/quant 의견 충돌, Orchestrator가 종합 판단 | Orchestrator가 3개 결과를 받아 자기 판단으로 final decision 작성 |
| **Synthesizer subagent** | 분기 시나리오 결과 통합 (FOMC up/down/hold) | `portfolio-synthesizer` 가 별도 subagent로 통합 |
| **Voting / Debate** | n=3 round=2 Debate (R02-AT-A3) | Round 1 독립 답변 → Round 2 서로의 답 보고 수정 → Orchestrator가 합의 추출 |
| **Reviewer veto** | 모든 분기 결과를 reviewer가 검토 후 FAIL 시 재실행 | Orchestrator가 reviewer 호출, FAIL이면 fork 다시 |

---

### 구현 복잡도 분석

#### Orchestrator 구성 복잡도

- **메인 system prompt**: workflow.md 파서, task graph 관리, 디스패치 정책, 품질 게이트 4계층, 재시도 정책, SOT 쓰기 규약을 모두 알아야 함 → 200 lines 초과 시 adherence 저하 (R02-PI-A3) → `@import`로 분할 필수.
- `CLAUDE.md` (lean TOC) → `docs/protocols/orchestrator.md`, `docs/protocols/quality-gates.md` 등 import.
- subagent 카탈로그가 늘면 분기 분기로직이 비대해짐 → **`workflow.md`를 declarative 하게 유지**하고, Orchestrator는 dispatcher loop 하나로 해결.

#### Subagent 수 증가 시 관리 부담

| Subagent 수 | 주요 부담 |
|---|---|
| 3-5 (현재) | 낮음. `.claude/agents/` 직접 관리. |
| 6-15 | 명명 규칙 + 카테고리 디렉토리 (`.claude/agents/screeners/`, `analysts/`, `reviewers/`). 통합 테스트. |
| 16+ | Subagent 카탈로그 자동 생성, capability registry, contract test 자동화. R02-PI-A2 동시 실행 cap (미문서화) 가 병목. |

#### Single Point of Failure — Orchestrator 죽으면?

- **Claude Code 세션 종료** (R02-AR-A2): 셸 child process가 죽으면 진행 중 in-process subagent도 죽음. 진행 중 SOT 쓰기는 atomic write로 보존.
- **복구 전략 (R02-AR-A2)**:
  1. SOT (SQLite WAL) 에서 `tasks.status='in_progress'` 가 마지막 진행점.
  2. SessionStart hook이 `restore_context.py` 호출 → 작업 컨텍스트 재로드 (이미 존재).
  3. Orchestrator는 `is_actually_completed()` 검증으로 in_progress task부터 idempotent 재실행.
  4. R02-PI-A7 PreCompact / SessionEnd hook 으로 critical state 디스크 dump.
- **24/7 자동매매**: 분석 layer만 Claude Code 세션, 실제 주문 layer는 별도 daemon/service (R02-AR-A2 4.B) 로 분리.

#### Debuggability

- 모든 task 호출이 Orchestrator를 지나가므로 단일 진입점에서 trace 가능.
- `query_workflow.py dashboard` 로 전체 흐름 가시화.
- 실패 task → SOT artifact + review-logs/ + pacs-logs/ 3중 기록 → 사후 분석 용이.
- Subagent 컨텍스트는 격리되어 있지만 결과 artifact는 SOT에 통합 → 재현 가능성 보장.

---

### 강점 / 한계 / 반증 사례

#### 강점

1. **단방향 회신 패턴이 Claude Code의 격리 제약과 정합** (R02-PI-A2: "summary만 회신") — 구조가 도구와 충돌하지 않음.
2. **SOT 단일 writer = 동시성 문제 자동 회피** (R02-AR-A4 + 절대 기준 2).
3. **품질 게이트 (L0~L2) 적용이 자연스러움** — Orchestrator가 게이트 노드를 점유.
4. **MetaGPT SOP 패턴 5/5 적용도** (R02-AT-A3).
5. **DNA 유전 강점** — 부모 시스템의 reviewer/fact-checker/translator 패턴을 그대로 자식 시스템에 옮길 수 있음.
6. **재현성** — 동일 workflow.md + SOT seed → 동일 task graph 재실행.
7. **PreCompact 복구** (R02-PI-A7) — Orchestrator의 critical state 만 보존하면 됨.

#### 한계

1. **Orchestrator 컨텍스트 폭발** — subagent 결과를 모두 거치므로 turn-by-turn 누적. 완화: subagent isolation=worktree, SOT를 통한 회수 (text body 가 아니라 file path 만 받기).
2. **Orchestrator 모델 의사결정 품질이 ceiling** — 모든 분기 결정을 Orchestrator가 하므로, Orchestrator의 reasoning이 약하면 전체 약함. R02-AT-A1: Self-Refine은 oracle feedback 없으면 정확도 하락 (Huang 2024) → Orchestrator self-refine 금지.
3. **Latency** — 모든 호출이 직렬 (또는 batch 병렬), Orchestrator turn 횟수에 비례.
4. **Parallel tool use 실패율 5-15%** (R02-LM-A4) — 같은 turn에 여러 subagent 호출 시 일부 누락 가능 → retry 필수.
5. **Subagent의 nested 호출 불가** (R02-PI-A2) — reviewer가 또 다른 sub-reviewer 부르려면 Orchestrator 경유.
6. **Auto-compaction 시 task graph 손실 위험** (R02-PI-A7 ~150K threshold) — PreCompact hook으로 SOT dump 필수.
7. **Orchestrator 실패가 곧 워크플로우 실패** — SPOF.

#### 반증 사례

- **Centralized가 실패한 사례**: AutoGen group chat이 "다음 발언자 결정 못해 무한 회의" (R02-AT-A3) — 이는 group-chat 변종에서 발생. 본 패턴(strict hierarchical)은 회피.
- **Parallel tool use 실패**: GitHub Issue #29181 (R02-LM-A4) "3 parallel Task call 의도, 실제 1개만 emit, 나머지 2개 hallucinate" → **3개 subagent 동시 호출은 retry 로직 필수**.
- **R02-PI-A2 공식 인정**: "Task status can lag — teammates sometimes fail to mark tasks as completed" → completion 검증 3-source 패턴 필수.
- **장시간 세션 환각** (R02-AR-A2): "이미 처리했다" 환각 회귀 보고 — Orchestrator 세션 24h+ 운영 금지, task당 fresh session (R02-PI-A7).

---

### LOCAL 태그 매핑 (Branch 2.1)

| 구성 요소 | 도구·메커니즘 | 태그 | 근거 |
|---|---|---|---|
| Orchestrator main session | Claude Code 셸 child process | [LOCAL-OK] | R02-AR-A2 |
| Subagent spawn | `.claude/agents/*.md` + Agent tool | [LOCAL-OK] (모델 호출은 API) | R02-PI-A2 |
| Subagent isolation | `isolation: worktree` | [LOCAL-OK] | R02-PI-A2 |
| Task graph | SQLite WAL `state/workflow.sqlite` | [LOCAL-OK] | R02-AR-A4 |
| SOT atomic write | `os.replace` + fsync | [LOCAL-OK] | R02-AR-A4 |
| File locking | filelock / portalocker | [LOCAL-OK] | R02-AR-A4 |
| Hook (PostToolUse, Stop, PreCompact) | `.claude/hooks/scripts/*.py` | [LOCAL-OK] | R02-PI-A1 |
| /fork-session | Claude Code 내장 | [LOCAL-OK] (모델 호출은 API) | R02-PI-A2 |
| Agent Teams | EXPERIMENTAL env flag | [LOCAL-OK, EXPERIMENTAL] | R02-PI-A2 |
| Persistent process | NSSM (Win) / launchd / systemd | [LOCAL-OK] | R02-AR-A2 |
| Anthropic API tool_use | Claude API | [SaaS-FLAG] (모델 추론) | R02-LM-A4 |
| Local strict tool calling | vLLM + XGrammar + Qwen3 | [LOCAL-OK] (대안) | R02-LM-A4 |
| MCP `mcp__claude_ai_*` | Notion/Gmail/Calendar | [SaaS-FLAG, 트레이딩 핵심 경로 금지] | R01-WA-A6 |
| Self-built MCP (KIS/Alpaca) | Python `mcp` SDK stdio | [LOCAL-OK] | R01-WA-A6 |

**BLOCKED tools (트레이딩 핵심 경로에서 제외)**:
- `mcp__claude_ai_Figma__*` (디자인 도구, 무관)
- `mcp__claude_ai_Gmail__*`, `mcp__claude_ai_Google_Calendar__*`, `mcp__claude_ai_Notion__*` (SaaS, 트레이딩 결정 경로에서 제외; 저널 사본 동기화만 허용)
- LATS (R02-AT-A1 [LOCAL-BLOCKED] 실용성)

---

## Branch 2.2 — Distributed Orchestration (Swarm)

### 관점

**정의**: 전용 에이전트들이 각자 자기 역할을 알고 자율적으로 협업한다. 조율은 (a) 공유 SOT 파일, (b) 메시지 전달, (c) 공유 컨텍스트 중 하나를 통해 이루어지며, **단일 제어점 없음**. 합의 또는 핸드오프 규칙이 흐름을 결정.

**Claude Code 환경의 제약 (필수 인식)**:
- R02-AT-A3: "**Swarm 거부**: sub-agent 격리 제약. **Hierarchical only (main 경유)**" — 즉 OpenAI Swarm 스타일의 "agent-to-agent direct handoff" 는 Claude Code에서 **원형 그대로 구현 불가**.
- R02-PI-A2: "Subagent 컨텍스트 단방향, parent와 message 교환 불가" → A 서브에이전트가 B 서브에이전트에게 직접 말할 수 없음.

**그렇다면 분산 패턴은 어떻게 구현하나?** → **File-mediated swarm** (또는 MCP-mediated swarm):
1. 각 specialist 에이전트는 별도 Claude Code 세션 (또는 Agent Team teammate, 또는 daemon process).
2. 공유 SOT (SQLite + mailbox files) 가 통신 매개.
3. 각 에이전트는 자기 큐를 polling, 자기 책임 task를 발견하면 처리, 결과를 다음 에이전트 큐에 enqueue.
4. **"orchestrator-less"** 가 아니라 **"orchestrator = SOT 스키마 + handoff 규칙"**. 제어 권한이 분산된 게 아니라 **선언적**으로 SOT에 내장됨.

**근거**:
- R02-AT-A3: AutoGen group chat은 Claude Code 단일 main 제약으로 직접 옮기기 어렵지만, **MetaGPT SOP는 적용도 5/5** — SOP가 declarative 흐름 정의의 좋은 비유.
- R01-WA-A6: "모든 sub-agent가 '주문 상태'를 알고 싶을 때 → MCP 도구 `get_orders()` 호출 → SQLite 단일 소스 조회. 격리되어 있어도 일관된 결과." → MCP가 분산 통신 백본.
- R02-AR-A2: Agent Teams는 별도 Claude Code 인스턴스 + 공유 task list + mailbox → 진정한 분산.
- R02-AR-A4: SQLite WAL는 reader 다수 + writer 1 → 분산 reader 자연스러움.

---

### Orchestrator–Subagent 패턴 설계 (의사 코드/구조 예시)

#### "Orchestrator 없음" 의 진짜 의미

본 환경에서 Branch 2.2는 **declarative state machine**이다:
- SOT에 task 의 상태 + 다음 핸드오프 규칙이 명시됨.
- 각 specialist 에이전트는 자기 input queue (SOT view) 를 polling.
- 합의·핸드오프는 SOT 트랜잭션으로 표현.

```
┌─────────────────────────────────────────────────────────────┐
│            SOT (SQLite WAL) — 공유 통신 백본                │
│  ┌────────┐  ┌─────────────┐  ┌──────────┐  ┌────────────┐ │
│  │ tasks  │  │ handoff_log │  │ mailbox  │  │ artifacts/ │ │
│  └────────┘  └─────────────┘  └──────────┘  └────────────┘ │
└─────────────────────────────────────────────────────────────┘
       ▲             ▲             ▲             ▲
       │             │             │             │
  ┌────┴────┐  ┌─────┴────┐  ┌─────┴─────┐  ┌────┴────┐
  │ KR Scr. │  │ US Scr.  │  │ Cross-Mkt │  │  Risk   │
  │ Session │  │ Session  │  │ Session   │  │ Session │
  └─────────┘  └──────────┘  └───────────┘  └─────────┘
   (poll q_kr)  (poll q_us)   (poll q_cross)  (poll q_risk)

  각 세션은 독립 Claude Code 인스턴스 + 자체 Agent Team teammate
  또는 별도 daemon이 Claude Code session을 cron으로 깨움
```

#### 에이전트 역할 정의 (각자 자기 책임 인지)

```yaml
# .claude/agents/kr-screener.md (Distributed 변종)
---
name: kr-screener
description: |
  KR market screener. Polls q_kr_input. Writes to q_cross_input
  for any candidate passing the threshold. Self-contained.
mode: distributed_worker
input_queue: state/queues/q_kr_input
output_handoff:
  - condition: "candidate.score >= 0.7"
    target_queue: state/queues/q_cross_input
    payload: candidate_payload_v1
  - condition: "candidate.score < 0.7"
    target_queue: state/queues/q_archive
    payload: archived_payload_v1
sla:
  poll_interval_sec: 60
  task_timeout_sec: 1800
---
You are an autonomous KR screening worker. Your responsibilities:
1. Poll your input queue every 60 seconds.
2. For each task, execute the screening protocol (see below).
3. Write results to output queues based on handoff rules.
4. NEVER call other agents directly — only write to queues.
5. NEVER modify SOT outside your own queue's write-permission scope.

## Handoff Protocol
After producing candidates, atomically write the handoff:
  BEGIN TRANSACTION;
    INSERT INTO q_cross_input (...) VALUES (...);
    UPDATE tasks SET status='handed_off' WHERE id=?;
    INSERT INTO handoff_log (...) VALUES (...);
  COMMIT;
```

#### 핸드오프 규칙 (declarative SOP)

```yaml
# state/handoff-rules.yaml — 모든 에이전트가 같은 규칙 SOT 참조
version: 1
rules:
  - source: kr-screener
    when: "len(candidates) > 0"
    handoff_to: cross-market-analyzer
    delivery: queue
    queue: q_cross_input

  - source: us-screener
    when: "len(candidates) > 0"
    handoff_to: cross-market-analyzer
    delivery: queue
    queue: q_cross_input

  - source: cross-market-analyzer
    when: "ready (kr_input AND us_input received within 6h)"
    handoff_to: risk-officer
    delivery: queue
    queue: q_risk_input

  - source: risk-officer
    when: "always"
    handoff_to: portfolio-synthesizer
    delivery: queue

  - source: portfolio-synthesizer
    when: "decision.confidence >= 0.6"
    handoff_to: human-or-broker  # 사람 또는 별도 trader daemon
    delivery: notification + queue
```

이 SOP는 MetaGPT 영감 (R02-AT-A3 적용도 5/5). 차이점: 중앙 PM 없이 SOP **자체**가 흐름을 정의.

#### Concrete 의사 코드 — KR 스크리닝 → US 교차 검증 → 통합 포트폴리오 결정 (분산)

```python
# 각 specialist 에이전트는 독립 daemon으로 동작
# (Claude Code 세션 또는 Agent Team teammate)

# === Worker: kr-screener ===
# 별도 NSSM service (R02-AR-A2 4.B) 가 cron으로 깨움
# 또는 Agent Team teammate 로 lead가 분배

def kr_screener_worker():
    while True:
        task = atomic_dequeue("state/queues/q_kr_input")
        if not task:
            sleep(60); continue

        # 자기 책임: KR 시장 스크리닝
        candidates = run_kr_screening(task)  # KIS API + 정량 추출

        # Handoff 규칙 참조 (SOT 읽기)
        rules = sot.load_handoff_rules()
        my_rules = [r for r in rules if r.source == "kr-screener"]

        for rule in my_rules:
            if eval_condition(rule.when, candidates):
                # Atomic transaction
                sot.transact(lambda tx: (
                    tx.enqueue(rule.queue, {
                        "from": "kr-screener",
                        "task_id": task.id,
                        "candidates": candidates,
                        "produced_at": now(),
                    }),
                    tx.update_task(task.id, status="handed_off"),
                    tx.log_handoff(rule, task.id),
                ))

# === Worker: cross-market-analyzer ===
# 두 입력(KR, US) 매칭 후 처리
def cross_market_worker():
    while True:
        # Barrier-style: KR + US 둘 다 도착해야 시작
        kr_msg = peek("state/queues/q_cross_input", filter={"from": "kr-screener"})
        us_msg = peek("state/queues/q_cross_input", filter={"from": "us-screener"})

        if kr_msg and us_msg and within_window(kr_msg, us_msg, hours=6):
            # 둘 다 consume (atomic)
            kr = atomic_dequeue("...", id=kr_msg.id)
            us = atomic_dequeue("...", id=us_msg.id)

            result = run_cross_analysis(kr, us)
            # 다음 핸드오프
            sot.transact(lambda tx: (
                tx.enqueue("state/queues/q_risk_input", {
                    "from": "cross-market-analyzer",
                    "kr_task_id": kr.task_id,
                    "us_task_id": us.task_id,
                    "result": result,
                }),
                tx.log_handoff(...),
            ))
        else:
            sleep(60)

# === Worker: risk-officer + portfolio-synthesizer ===
# 동일 패턴, polling + handoff

# === "Orchestrator" 가 있다면? ===
# Optional: light supervisor가 SLA 위반 감시
def supervisor_loop():
    while True:
        stuck = sot.query("""
          SELECT id, status, age_seconds(updated_at) AS age
            FROM tasks
           WHERE status IN ('pending','in_progress')
             AND age_seconds(updated_at) > sla_timeout
        """)
        for t in stuck:
            notify(f"Task {t.id} stuck for {t.age}s")
            # 재할당 or 에스컬레이션
            sot.update_task(t.id, status="failed_sla")
        sleep(120)
```

#### 의견 다양성 (Debate 패턴) 의 분산 구현

```python
# bull/bear/quant 세 에이전트가 같은 ticker queue를 polling
# 각자 독립 의견 작성 → opinions/ 디렉토리에 적재
# barrier worker 가 3개 의견 모이면 합의 시도

def opinion_worker(persona):
    """bull-analyst, bear-analyst, quant-analyst 가 동일 코드, persona 다름"""
    while True:
        task = atomic_dequeue("state/queues/q_opinions_input")
        opinion = run_analysis(task, persona=persona)
        sot.transact(lambda tx: (
            tx.write_artifact(f"artifacts/{task.id}/{persona}.json", opinion),
            tx.update_opinion_count(task.id),
        ))

def consensus_worker():
    while True:
        ready = sot.query("""
          SELECT task_id FROM opinion_progress
           WHERE opinions_received >= 3
        """)
        for tid in ready:
            opinions = [
                sot.read_artifact(f"artifacts/{tid}/{p}.json")
                for p in ["bull-analyst", "bear-analyst", "quant-analyst"]
            ]
            # Debate Round 2: 각 에이전트에게 다른 의견 보여주고 수정 요청
            # (옵션 — R02-AT-A3 Debate)
            consensus = simple_synthesize(opinions)
            sot.enqueue("state/queues/q_risk_input", consensus)
```

---

### Task Management System 활용

분산 환경에서는 Task Management 가 **공유 SOT 스키마** 로 표현된다 — 단일 Orchestrator 가 TaskCreate/TaskUpdate를 호출하는 게 아니라, **모든 worker가 자기 책임 범위에서 TaskUpdate**를 호출하고 새 다운스트림 task를 TaskCreate 한다.

#### 분산 환경의 Task 큐 디자인

```sql
-- SQLite (WAL mode)
CREATE TABLE tasks (
  id            TEXT PRIMARY KEY,    -- ULID
  type          TEXT NOT NULL,       -- 'screen_kr', 'cross_analyze', ...
  status        TEXT NOT NULL,       -- pending, claimed, in_progress, completed, handed_off, failed
  owner         TEXT,                -- 어느 에이전트가 claim 했나
  payload       JSON,
  result_path   TEXT,
  created_at    INTEGER NOT NULL,
  claimed_at    INTEGER,
  updated_at    INTEGER NOT NULL,
  attempts      INTEGER DEFAULT 0,
  sla_deadline  INTEGER,
  parent_task   TEXT,                -- 이 task를 만든 상위 task
  FOREIGN KEY (parent_task) REFERENCES tasks(id)
);

CREATE TABLE task_deps (
  task_id        TEXT NOT NULL,
  depends_on_id  TEXT NOT NULL,
  PRIMARY KEY (task_id, depends_on_id)
);

CREATE TABLE handoff_log (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  from_agent  TEXT NOT NULL,
  to_agent    TEXT NOT NULL,
  task_id     TEXT NOT NULL,
  rule_id     TEXT,
  at          INTEGER NOT NULL
);

CREATE INDEX idx_pending_by_type ON tasks(type, status)
  WHERE status IN ('pending','claimed');
```

#### Claim-based pull (분산의 핵심)

```python
def atomic_claim(agent_id, task_type):
    """경쟁 없이 한 worker만 task를 가져가게 보장"""
    with sot.transaction() as tx:  # SQLite BEGIN IMMEDIATE
        row = tx.execute("""
          SELECT id FROM tasks
           WHERE type=? AND status='pending'
             AND NOT EXISTS (
               SELECT 1 FROM task_deps d
                WHERE d.task_id=tasks.id
                  AND d.depends_on_id NOT IN (
                    SELECT id FROM tasks WHERE status='completed'
                  )
             )
           ORDER BY created_at
           LIMIT 1
        """, [task_type]).fetchone()
        if not row:
            return None
        tx.execute("""
          UPDATE tasks SET status='claimed', owner=?, claimed_at=?
           WHERE id=? AND status='pending'
        """, [agent_id, now(), row.id])
        return row.id
```

SQLite의 BEGIN IMMEDIATE 가 race condition 자동 회피 (R02-AR-A4: "ACID 보장").

#### Dependency resolution — 분산 환경의 합의

- 의존 task 완료 확인은 동일 SOT 스키마 (`task_deps`).
- 그러나 **state 갱신을 누가 하나** 가 다름:
  - Centralized: Orchestrator가 `UPDATE tasks SET status='completed'`.
  - Distributed: **각 worker 자신**이 자기 task 완료 시 update. R02-PI-A2 한계 "Task status can lag" 의 영향이 더 큼.
- 완화: **'completed' 표시는 결과 artifact 작성 후의 트랜잭션 마지막 단계에서만** (R02-AR-A4 atomic write):

```python
def worker_complete(task_id, result):
    artifact_path = f"artifacts/{task_id}.json"
    atomic_write(artifact_path, result)  # tmp + fsync + os.replace
    # 그 다음에야 status update
    sot.execute("""
      UPDATE tasks
         SET status='completed', result_path=?, updated_at=?
       WHERE id=? AND owner=?
    """, [artifact_path, now(), task_id, my_agent_id])
```

#### Mailbox / event bus

`update_work_log.py` (PostToolUse hook, 이미 존재) 를 확장하여 **에이전트 간 이벤트 발행** 으로 사용:

```python
# 각 에이전트 세션이 PostToolUse 때 mailbox 디렉토리에 message 작성
def emit_event(event_type, payload):
    msg_id = ulid()
    path = f"state/mailbox/{event_type}/{msg_id}.json"
    atomic_write(path, {
        "id": msg_id,
        "from": my_agent_id,
        "type": event_type,
        "ts": now(),
        "payload": payload,
    })
```

다른 에이전트는 mailbox 디렉토리를 polling 또는 FileChanged hook (R02-PI-A1) 으로 watch.

---

### `/fork` / Agent teams 활용

분산 환경에서 `/fork`와 Agent Teams는 **자연스럽게 fit** — 사실 Agent Teams 자체가 이미 distributed orchestration의 한 형태다.

#### Agent Teams = 자연스러운 분산 백본

- R02-PI-A2: "**Teammate**: 별도 Claude Code 인스턴스. 독립 context + mailbox + 공유 task list."
- 즉 Agent Teams 의 데이터 모델 (mailbox + shared task list) 가 **이미 distributed swarm** 이다.
- 본 Branch 2.2 구현은 사실상 "Agent Teams 의 패턴을 Agent Teams 없이 직접 구현" 한 것 — Agent Teams 가 stable해지면 그것으로 직접 대체.

```yaml
# ~/.claude/teams/distributed-investment/config.json
{
  "lead": "supervisor",  # SLA 감시만 하는 light role
  "members": [
    {"name": "kr-screener",            "agent_file": "..."},
    {"name": "us-screener",            "agent_file": "..."},
    {"name": "cross-market-analyzer",  "agent_file": "..."},
    {"name": "risk-officer",           "agent_file": "..."},
    {"name": "portfolio-synthesizer",  "agent_file": "..."}
  ],
  "shared_task_list": "state/tasks.sqlite",
  "mailbox_dir": "state/mailbox/"
}
```

**그러나 R02-PI-A2 한계**:
1. **Experimental**
2. **Lead 죽으면 전체 붕괴** — supervisor 가 lead가 되면 supervisor SPOF
3. `/resume`·`/rewind` 시 in-process teammate 미복원

→ Agent Teams 백본은 **개발·EOD 한정**, production 24/7 에서는 NSSM/systemd daemon + Claude Code 세션 + SOT 만 사용.

#### `/fork-session` — 분산 환경에서의 의미

- **Centralized 에서의 fork**: Orchestrator가 시나리오 분기를 위해 자기 transcript 복제.
- **Distributed 에서의 fork**: 한 worker가 분기점에서 자기 분석을 두 시나리오로 갈라 두 다운스트림 task 발행. fork-session 자체는 사용하지 않을 수 있음 — task graph 자체가 분기.

```python
# cross-market-analyzer 의 동작
def cross_market_worker():
    task = atomic_claim(...)
    base = run_base_analysis(task)

    # 시나리오 분기
    if base.scenarios:
        for sc in base.scenarios:  # ['hawkish_fed', 'dovish_fed', 'hold']
            sub_id = sot.task_create(
                type="risk_under_scenario",
                payload={"base": base, "scenario": sc},
                parent=task.id,
            )
            # 각 시나리오는 독립 task로 분기 → risk-officer 가 병렬 처리
```

이는 fork-session보다 더 강력 — fork-session은 transcript clone (메모리), task fork는 SOT level (영속).

#### 결과 병합 — 분산 환경의 합의

| 패턴 | 구현 |
|---|---|
| **Quorum-based** | n개 의견 중 m개 합의 (e.g., 3 중 2) — consensus_worker가 가중 투표 |
| **First-to-complete** | 가장 먼저 끝난 worker 결과 채택 (low-confidence task) |
| **All-must-complete** | 모든 worker 완료 후 모더레이터 worker가 통합 (high-stake decision) |
| **Hierarchical consensus** | 1차 합의 못하면 senior 에이전트로 escalation |

각 패턴은 SOT 스키마에 명시적으로 표현됨 (declarative).

---

### 구현 복잡도 분석

#### Orchestrator 구성 복잡도

- **No central orchestrator file** — 대신 **declarative SOP** (`state/handoff-rules.yaml`) + **per-agent contracts** (`.claude/agents/*.md` frontmatter).
- 초기 설계 부담은 더 큼 (스키마, 큐, 핸드오프 룰을 사전에 모두 정의).
- 그러나 새 에이전트 추가 시 부담은 더 작음 — 기존 코드 변경 없이 SOP에 룰 추가만.

#### Subagent 수 증가 시 관리 부담

- **N 에이전트 추가 비용 ~O(1)** — 자기 큐와 핸드오프 룰만 정의.
- 통신은 SOT 트랜잭션으로 일관 — 새 에이전트가 들어와도 기존 에이전트 코드 무변경.
- 그러나 **디버깅 복잡도 O(N log N)** — 한 곳에서 trace 어렵고 handoff_log 를 follow해야 함.

#### Single Point of Failure 처리

- **No central orchestrator → no SPOF from orchestrator** — 진정한 분산 강점.
- 그러나 **SOT 자체가 SPOF** — SQLite 파일 손상 시 전체 마비. 완화: WAL + 주기적 backup + atomic write (R02-AR-A4).
- 개별 worker 죽으면 다른 worker 가 같은 큐 polling 가능 → **자연스러운 복원성**.
- Worker 가 task claim 후 죽으면? → SLA timeout (claimed_at + N분) 후 reclaim 가능하게 supervisor가 'claimed→pending' 되돌림.

```python
def reclaim_stale_tasks():
    sot.execute("""
      UPDATE tasks
         SET status='pending', owner=NULL, claimed_at=NULL
       WHERE status='claimed'
         AND claimed_at < ? - sla_timeout
    """, [now()])
```

#### Debuggability

- **Trace가 분산** — 한 task의 전체 흐름을 보려면 `handoff_log` JOIN.
- 좋은 점: 각 worker 가 자기 책임 범위만 알면 됨, local reasoning.
- 나쁜 점: **emergent behavior 디버깅 어려움** — 두 worker 가 동시에 같은 데이터를 읽고 다르게 판단하는 경우 추적 복잡.

```sql
-- 한 task의 전체 흐름 trace
WITH RECURSIVE trace AS (
  SELECT * FROM tasks WHERE id = ?
  UNION ALL
  SELECT t.* FROM tasks t
    JOIN trace ON t.parent_task = trace.id
)
SELECT trace.id, trace.type, trace.status, h.from_agent, h.to_agent, h.at
  FROM trace
  LEFT JOIN handoff_log h ON h.task_id = trace.id
 ORDER BY trace.created_at;
```

---

### 강점 / 한계 / 반증 사례

#### 강점

1. **No single point of failure (orchestrator)** — 개별 worker 죽음이 전체 워크플로우를 중단시키지 않음. R02-AR-A2 의 "24/7 backbone" 요구사항과 정합.
2. **수평 확장** — 같은 specialist 의 여러 instance 가 같은 큐 polling, 자동 부하 분산.
3. **Loose coupling** — 새 에이전트 추가/제거가 다른 에이전트에 영향 적음.
4. **자연스러운 비동기** — KR 시장 (KST 09:00-15:30) 과 US 시장 (KST 22:30-05:00) 의 시간대 불일치를 자연스럽게 처리 — 각자 자기 시간에 동작.
5. **장애 격리** — KR screener 가 KIS API 에러로 죽어도 US screener는 정상 진행.
6. **Agent Teams stabilize 시 즉시 마이그레이션 경로** — 같은 mailbox+shared-task-list 모델.

#### 한계

1. **Claude Code 의 격리 제약과 정면 충돌** — R02-AT-A3 "Swarm 거부: sub-agent 격리 제약" → 직접 메시지 교환 불가, **반드시 SOT 매개**. 즉 "진짜 swarm"이 아닌 "file-mediated swarm".
2. **컨센서스 비용** — 합의가 필요한 task (의견 다양성, 시나리오 통합) 에서 모더레이터 worker 가 결국 centralized 역할 — 부분적으로 centralized 회귀.
3. **Eventual consistency 문제** — task status가 lag 하면 (R02-PI-A2 공식 인정) 다운스트림이 잘못 트리거되거나 누락.
4. **디버깅 어려움** — 단일 trace 부재.
5. **품질 게이트 (L0-L2) 적용 복잡** — 어느 worker 가 게이트 노드를 점유하나? → 별도 reviewer worker 가 큐 polling, 그러나 review FAIL 시 재실행 흐름이 복잡.
6. **R02-AT-A3: AutoGen group chat 무한 회의 문제** — "agents가 다음 발언자 결정 못함" — 분산 환경에서 같은 함정 가능. 회피: strict handoff rules (declarative), no free-form chat.
7. **MetaGPT 비판 (R02-AT-A3)**: "LLM이 SOP를 '이해'하는 게 아니라 '표면 prompt 따른다'" → handoff 규칙 위반을 LLM에 맡기지 말고 코드로 강제 (Pydantic + Hook + exit 2).
8. **Auto-compaction 영향이 분산됨** — 각 worker 세션이 독립적으로 compact 됨, critical state PreCompact dump 가 worker 마다 필요 (R02-PI-A7).
9. **Agent Teams experimental** (R02-PI-A2) — 24/7 production backbone 부적합.
10. **MCP self-host 의 의존성** — R01-WA-A6: KIS·LS 공식 MCP 없음 → 자체 구현 부담, 브로커 API 변경 시 즉시 수정.

#### 반증 사례

- **R02-AT-A3 명시적 거부**: "Swarm은 Claude Code의 sub-agent 격리 제약(직접 통신 불가, main 경유)으로 도입 불가." → **본 Branch 2.2 는 원형 Swarm 이 아닌 file-mediated 변종** 임을 명확히 해야 함.
- **AutoGen 무한 회의** (R02-AT-A3): "발언자 결정 못해 무한 회의" → strict handoff rules 로 우회.
- **MetaGPT 한계** (R02-AT-A3): "LLM이 SOP를 '이해' 안 하고 '표면 prompt 따른다'" → hook 으로 룰 위반을 exit 2 차단.
- **R02-AT-A1 self-refine 반증**: Huang 2024 (ICLR 2024) "oracle feedback 없으면 정확도 하락" → 분산 worker 가 자기 결과를 self-critique 하면 안 됨. 별도 reviewer worker 가 외부 게이트 역할.
- **Generative Agents memory stream 문제** (R02-AT-A4): "memory stream 빠르게 커져 검색 품질 저하" → 분산 환경의 mailbox/handoff_log 가 같은 함정. **주기적 archival + indexed query** 필요.

---

### LOCAL 태그 매핑 (Branch 2.2)

| 구성 요소 | 도구·메커니즘 | 태그 | 근거 |
|---|---|---|---|
| 분산 worker 세션 | Claude Code 다중 셸 process | [LOCAL-OK] | R02-AR-A2 |
| 공유 SOT | SQLite WAL + atomic write | [LOCAL-OK] | R02-AR-A4 |
| Mailbox 디렉토리 | 로컬 FS + atomic rename | [LOCAL-OK] | R02-AR-A4 |
| Worker daemon | NSSM (Win) / launchd / systemd | [LOCAL-OK] | R02-AR-A2 |
| Agent Teams | EXPERIMENTAL env flag | [LOCAL-OK, EXPERIMENTAL, 24/7 부적합] | R02-PI-A2 |
| `/fork-session` | Claude Code 내장 | [LOCAL-OK] (모델 호출 API) | R02-PI-A2 |
| MCP 공유 백본 | Python `mcp` SDK stdio | [LOCAL-OK] | R01-WA-A6 |
| Self-built KIS MCP | Python SDK | [LOCAL-OK] | R01-WA-A6 |
| Self-built Alpaca MCP | Python SDK | [LOCAL-OK] | R01-WA-A6 |
| FileChanged hook (event bus) | `.claude/hooks/` | [LOCAL-OK] | R02-PI-A1 |
| Worker 간 직접 메시지 | (불가능) | [BLOCKED] | R02-PI-A2 격리 |
| Anthropic API tool_use | Claude API | [SaaS-FLAG] | R02-LM-A4 |
| `mcp__claude_ai_Notion__*` | Notion sync | [SaaS-FLAG, 저널 사본만] | R01-WA-A6 |
| Cloud-hosted vector store | Pinecone 등 | [BLOCKED] | local-only 원칙 |
| Local vector store (RAG) | Chroma/LanceDB/FAISS | [LOCAL-OK] | R02-AT-A4 |

**BLOCKED for Branch 2.2 specifically**:
- Worker-to-worker direct messaging (R02-PI-A2 격리)
- OpenAI Swarm 라이브러리 그대로 도입 (R02-AT-A3 명시적 거부, "production 아님")
- LATS rollout 분산 (R02-AT-A1 [LOCAL-BLOCKED])
- AutoGen group chat 그대로 (R02-AT-A3: Claude Code 단일 main 제약)

---

## Branch 2.1 vs 2.2 비교

### 구성 요소별 적합한 패턴

| 워크플로우 구성 요소 | Centralized (2.1) 적합도 | Distributed (2.2) 적합도 | 권장 |
|---|---|---|---|
| `workflow.md` 파싱·해석 | **5** | 2 | 2.1 — 단일 해석자 필요 |
| Daily KR screening (KST 09-15) | 4 | **5** | 2.2 — 시간대 자율 |
| Daily US screening (KST 22-05) | 4 | **5** | 2.2 — 시간대 자율 |
| KR×US cross-market 통합 | **5** | 3 | 2.1 — barrier synchronization 필요 |
| Bull/Bear/Quant Debate | 4 | **5** | 2.2 — 자연스러운 병렬 의견 |
| Risk + position sizing | **5** | 3 | 2.1 — 일관성·검증 우선 |
| Final portfolio decision | **5** | 2 | 2.1 — 단일 판단 책임 |
| Adversarial review (L2) | **5** | 4 | 2.1 — DNA 유전 (부모 reviewer 패턴) |
| Fact-checking | **4** | 4 | 동등 — 둘 다 가능 |
| Translation (EN→KO) | **5** | 3 | 2.1 — 글로사리 일관성 |
| 24/7 자동 주문 실행 | 2 | **5** | 2.2 — daemon backbone, 단 R02-PI-A2 Agent Teams 미사용 |
| Critical state 영속 | 4 | **5** | 2.2 — SOT 자연스럽게 공유 |
| 시나리오 분기 (FOMC up/down) | **5** (`/fork`) | 4 (task fork) | 2.1 — fork-session 사용 |
| Post-mortem 분석 | **5** | 3 | 2.1 — 단일 viewer |
| 24h+ 운영 모니터링 | 2 | **5** | 2.2 — daemon |
| EOD 보고서 작성 | **5** | 3 | 2.1 — 단일 작성자 |

#### 패턴 매핑 요약

- **Analytical / decision workflows** (오늘 무엇을 살까) → **Centralized**
- **Continuous / temporal workflows** (24/7 모니터링, 시장별 비동기) → **Distributed**
- **High-stake single-decision** → **Centralized** (책임 명확)
- **Many concurrent specialists** → **Distributed** (Agent Teams 또는 worker pool)

---

### 혼합 가능 여부 및 패턴

**결론**: **하이브리드가 본 PRD 의 최적해**. 본 시스템의 부모 `CLAUDE.md` 자체가 이미 하이브리드 (Hooks = 분산 enforcement, Orchestrator main thread = centralized decision).

#### 권장 하이브리드 아키텍처

```
┌──────────────────────────────────────────────────────────────┐
│  Layer 1: Distributed daemons (NSSM/systemd, 24/7)           │
│  ─ KR market watcher                                          │
│  ─ US market watcher                                          │
│  ─ Order execution daemon (idempotent)                        │
│  ─ Heartbeat / kill-switch                                    │
│  → SQLite WAL SOT 에 이벤트 enqueue                          │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 2: Centralized Claude Code orchestrator (사용자 깨움) │
│  ─ workflow.md 파싱                                           │
│  ─ Task graph 생성·디스패치                                  │
│  ─ Subagent 호출 (Agent tool, isolation=worktree)            │
│  ─ 품질 게이트 L0-L2                                          │
│  ─ Final decision + SOT commit                                │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 3: Specialist subagents (isolated, single-task)       │
│  ─ kr-screener / us-screener (병렬)                          │
│  ─ fundamental / technical analysts                          │
│  ─ risk-officer                                              │
│  ─ portfolio-synthesizer                                     │
│  ─ reviewer / fact-checker / translator (부모 DNA)           │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 4: Exploratory /fork branches (시나리오 분기)         │
│  ─ FOMC up / down / hold                                     │
│  ─ Momentum vs Mean reversion                                │
└──────────────────────────────────────────────────────────────┘
```

#### 하이브리드 의사 코드

```python
# Daemon (분산 layer)
# orchestrator-watcher.py (NSSM service)
def market_watcher_kr():
    while True:
        if is_kr_market_event():  # 시초가, 종가, 변동성 이벤트
            sot.enqueue("q_orchestrator_wake", {
                "trigger": "kr_market_event",
                "ts": now(),
                "details": collect_event(),
            })
        sleep(60)

# Claude Code 세션 (centralized layer)
def orchestrator_main():
    # SessionStart hook이 restore_context.py 호출 (이미 존재)
    wake_event = sot.dequeue("q_orchestrator_wake")
    if not wake_event:
        return "no work"

    # workflow.md 의 해당 trigger 에 매핑된 step graph 실행
    workflow = parse_workflow_md("workflow.md")
    steps = workflow.steps_for_trigger(wake_event.trigger)

    # 표준 centralized 디스패치
    run_step_graph(steps, sot, wake_event)

    # Daemon 에게 결과 알림
    sot.enqueue("q_post_decision", {"decision_id": ...})
```

#### 의사결정 매트릭스 (어느 layer에 둘까)

| 질문 | Yes → Layer | No → Layer |
|---|---|---|
| 24/7 으로 동작해야 하나? | 1 (daemon) | 2-3 |
| 사용자 깨어있을 때만? | 2 (orchestrator) | 1 |
| 단일 책임·격리 가능? | 3 (subagent) | 2 |
| 시나리오 분기·대조 가설? | 4 (fork) | 2-3 |
| 정량 데이터 처리·표 추출? | 1 또는 3 (코드 우선) | LLM 직접 처리 금지 (R02-AT-A4) |
| 사람 판단·승인 필요? | 2 + 사용자 prompt | 자동 |

---

### 코드 수준 구체적 차이

#### 디렉토리 구조 차이

```
# Centralized (2.1)
.claude/
  agents/
    kr-screener.md
    us-screener.md
    ...
  CLAUDE.md           # Orchestrator 지시서
  commands/
    run-daily.md      # Orchestrator entry point
state/
  workflow.sqlite     # 단일 SOT, Orchestrator 단독 writer
  artifacts/<run>/

# Distributed (2.2)
.claude/
  agents/
    kr-screener.md    # frontmatter에 input_queue, output_handoff 명시
    us-screener.md
    ...
  CLAUDE.md           # 각 worker가 자기 책임 인지하는 공통 지시서
  hooks/scripts/
    queue_dispatcher.py  # cron으로 worker 깨움
state/
  tasks.sqlite        # 모든 worker가 read/write (claim-based)
  queues/             # mailbox 디렉토리
    q_kr_input/
    q_cross_input/
    ...
  handoff-rules.yaml  # declarative SOP
  artifacts/
~/.claude/teams/distributed-investment/config.json  # (옵션) Agent Teams
```

#### Orchestrator entry point 차이

```python
# === Centralized: 단일 entry point ===
# .claude/commands/run-daily.md
"""
Run daily KR+US investment workflow.

1. Parse workflow.md
2. Build task graph
3. Dispatch sub-agents in dependency order
4. Apply L0-L2 quality gates
5. Final decision + SOT commit
"""
# Orchestrator main thread가 처음부터 끝까지 진행

# === Distributed: entry point 없음 (또는 다수) ===
# 각 worker가 자기 daemon
# NSSM service 1: kr-screener-worker
# NSSM service 2: us-screener-worker
# NSSM service 3: cross-market-worker
# ...
# 사용자 trigger 는 SOT 큐에 enqueue 만
```

#### 통신 프로토콜 차이

```python
# === Centralized ===
# Orchestrator가 직접 호출
result = AgentCall(
    subagent_type="kr-screener",
    isolation="worktree",
    prompt=render_prompt(task),
).run()
# result는 즉시 회신, Orchestrator가 SOT commit

# === Distributed ===
# Orchestrator (만약 있다면 supervisor) 가 큐에 enqueue
sot.enqueue("q_kr_input", task)
# worker 가 polling, 처리 후 자기 출력 큐에 enqueue
# 결과는 시간차로 도착 — synchronous wait 없음
# 별도 wait_for_artifact 로 polling 또는 FileChanged hook
```

#### 품질 게이트 적용 차이

```python
# === Centralized ===
# 모든 게이트가 Orchestrator 흐름 안
result = subagent_call(...)
validate_l0(result)        # 빈 출력 차단
validate_l1(result)        # 도메인 규칙
pacs = result.pacs         # L1.5 self-rating
review = call_reviewer(result)  # L2
if review.verdict == "FAIL":
    retry_or_escalate()

# === Distributed ===
# 게이트가 별도 worker (reviewer queue)
worker_kr writes result → q_kr_output
review_worker polls q_kr_output, runs review, writes → q_kr_reviewed
downstream worker (cross-market) polls q_kr_reviewed only
# 즉 게이트가 큐 사이의 필터로 분산
```

#### 재시도 정책 차이

```python
# === Centralized ===
def call_with_retry(agent, max=3):
    for attempt in range(max):
        result = AgentCall(subagent_type=agent, ...).run()
        if validate(result):
            return result
        sleep(2**attempt)
    raise EscalateException()

# === Distributed ===
# 재시도는 task의 attempts 카운터 + scheduler 결정
def worker_fail(task_id, error):
    sot.execute("""
      UPDATE tasks
         SET status = CASE WHEN attempts+1 >= 3 THEN 'failed' ELSE 'pending' END,
             attempts = attempts + 1,
             error = ?
       WHERE id = ?
    """, [error, task_id])
# 같은 worker 가 reclaim 할 수도, 다른 worker 가 처리할 수도
```

#### 컨텍스트 복구 차이 (R02-PI-A7)

```python
# === Centralized ===
# SessionStart hook이 Orchestrator 컨텍스트만 복구
# restore_context.py: Orchestrator의 최근 task graph, SOT 포인터 reload
# → Orchestrator가 SOT 보고 in_progress 부터 idempotent 재실행

# === Distributed ===
# 각 worker의 SessionStart hook 이 자기 컨텍스트 복구
# 그러나 worker는 상태가 적음 (stateless polling 패턴)
# → 복구 부담이 분산되고 작음
```

#### 디버깅 차이

```python
# === Centralized ===
# .claude/hooks/scripts/query_workflow.py dashboard
# 단일 view 로 전체 흐름 visible

# === Distributed ===
# 추가 도구 필요: trace_task.py
# 한 task의 fan-out / fan-in 을 그래프로
python trace_task.py --task-id 01HXYZ...
# → kr-screener → cross-market → risk-officer → ...
#   각 단계의 handoff_log timestamp, owner, retries
```

---

## 파킹 로트

| ID | 항목 | 이유 | 우선순위 |
|---|---|---|---|
| OC-P1 | `/fork-session` vs `EnterWorktree` 의 정확한 사양 차이 — 둘이 같은 메커니즘의 진화인지 직교인지 | R01-WA-A6 unverified-facts #4, R02-PI-A2 에서 "두 메커니즘 동등 가능성" 미해결 | High — 시나리오 분기 패턴 결정에 직결 |
| OC-P2 | Claude Code 동시 subagent 실행 cap 미문서화 | R02-PI-A2 "동시 실행 cap 미문서화 (확인 필요)" | Med — 병렬 한도 결정에 영향 |
| OC-P3 | Agent Teams `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` 의 production-readiness 시점 | R02-PI-A2 EXPERIMENTAL — 본 PRD 채택 여부 결정 보류 | Med — Branch 2.2 의 직접 백본 |
| OC-P4 | Parallel tool use 실패율의 정량적 측정 (5-15% 비공식 추정의 검증) | R02-LM-A4 GitHub #29181 비공식 보고 — 자체 측정 필요 | High — retry 정책 + 비용 |
| OC-P5 | `query_workflow.py` 가 distributed 모드의 task graph 도 다룰 수 있게 확장 가능 여부 | 본 시스템의 P1 (SOT 스키마 검증) 이 single-writer 가정 — distributed multi-writer 적용 시 영향 | Med |
| OC-P6 | KR 브로커 (KIS, LS) 의 자체 MCP 서버 구현 우선순위 | R01-WA-A6 "공식 MCP 없음, 자체 구현 필요" — KIS 먼저? LS 먼저? | High — 분산 worker의 통신 백본 |
| OC-P7 | `output_secret_filter.py` (이미 존재, 25+ 패턴) 가 distributed 환경에서 mailbox 메시지에도 적용되는지 확인 | 보안 — worker간 mailbox 통과 시 시크릿 leak 가능성 | High |
| OC-P8 | Worker 가 cookie / 인증 토큰을 갖고 있어야 하는 경우 (Anthropic API key 등) — keychain 접근 (macOS LaunchDaemon 한계) | R02-AR-A2 "macOS LaunchDaemon user keychain 접근 불가" | Med — 멀티 OS 지원 시 |
| OC-P9 | 24h+ 운영 환각 회귀 (R02-AR-A2 "이미 처리했다 환각") 완화 — task fresh session 강제 메커니즘 | "task당 fresh session 안전" (R02-PI-A7) 을 구체적으로 구현하는 방식 | High |
| OC-P10 | Distributed 환경의 L0-L2 품질 게이트 적용 — review-worker 가 자기 큐 처리 시 latency 폭증 가능성 | review 가 직렬화 병목 | Med |
| OC-P11 | Self-Verification (R02-AT-A1 적용도 4) 을 backtest 와 결합한 구체적 패턴 | R02-AT-A1: "Self-Verification 트레이딩에 자연스러움 (백테스트 결합)" — 어떤 워크플로우 단계에 둘지 결정 보류 | Med |
| OC-P12 | Centralized 패턴에서 Orchestrator 사망 시 in-process subagent 어떻게 복구되나 | R02-AR-A2: 셸 child 종료 시 자식 process 도 죽음 — atomic write 가 어디까지 보존되는지 자체 테스트 | High |
| OC-P13 | Agent Teams 의 mailbox 구조가 본 시스템의 `state/mailbox/` 디렉토리 구조와 충돌하지 않는지 | 마이그레이션 경로 평가 | Low |
| OC-P14 | bull/bear/quant Debate 의 비용 vs 가치 검토 — 같은 base model echo chamber (R02-AT-A3 CAMEL 한계) | R02-AT-A3 "echo chamber 위험" — 다른 모델 또는 다른 system prompt 강제? | Med |
| OC-P15 | Distributed 모드의 PreCompact 동작 — 각 worker 가 독립 PreCompact 가능한지 | R02-PI-A7: 각 세션 독립 compact — 자체 PreCompact hook 등록이 worker 마다 필요한가 확인 | Med |

---

## 조사 메모

### 참조한 디지스트 (round-02, 일부 round-01)

| ID | 핵심 인용 |
|---|---|
| R02-PI-A2 (subagent-fork-worktree) | Subagent 단방향 회신 / Agent Teams EXPERIMENTAL lead 죽으면 붕괴 / `/fork-session` transcript 복제 / EnterWorktree cwd 격리 / nested subagent 불가 / "Task status can lag" 공식 인정 |
| R02-PI-A1 (hooks) | 29 이벤트 catalog / exit 2 = blocking / `PostToolUse + Stop + PreCompact + UserPromptSubmit` 4핵심 hook |
| R02-PI-A3 (claudemd-hierarchy) | 200 lines 초과 adherence 저하 → `@import` 분할 / PreCompact 후 nested CLAUDE.md lost |
| R02-PI-A7 (context-compaction) | ~150K threshold hardcoded / 1M context 에서 15% 사용에 compact 발화 / "task당 fresh session 안전" |
| R02-AT-A1 (agent-paradigms) | ReAct/CoT 5/5 적용도 / Huang 2024 self-correct 반증 / Self-Verification 4/5 (백테스트 결합) / ToT/GoT/LATS 본 도메인 부적합 |
| R02-AT-A3 (multi-agent-patterns) | **Swarm 거부 (격리 제약)** / Hierarchical 5/5 / MetaGPT SOP 5/5 / AutoGen 무한 회의 사례 / Debate n×r 비용 / CAI runtime 한계 |
| R02-AT-A4 (memory-architecture) | 메모리 triad (working/episodic/semantic) 5/5 / **정형은 SQL, 비정형은 RAG** / 정량 데이터 압축 금지 / "표 LLM 직접 해석 금지" |
| R02-AR-A2 (process-persistence) | 24/7 backbone 은 NSSM/launchd/systemd / Claude Code 세션은 셸 child / 장시간 세션 환각 회귀 / 미체결 주문 idempotency 필수 |
| R02-AR-A4 (file-locking) | SQLite WAL 가 file lock 문제 자동 해결 / OneDrive 폴더 SOT 금지 / `os.replace` atomic |
| R02-LM-A4 (tool-calling-paradigms) | Anthropic parallel tool use 실패율 5-15% 비공식 / vLLM + XGrammar 로컬 대안 |
| R01-WA-A6 (multi-teammate) | 격리·결과 통합 / "/fork EnterWorktree 사양 unverified-facts #4" / MCP 자체 구축 필요 / `mcp__claude_ai_*` SaaS-FLAG |

### 부모 AgenticWorkflow 의 기존 에이전트 (DNA 유전 원천)

`D:\claude\AgenticWorkflow-main\.claude\agents\` 에 3개:
- `reviewer.md`: Adversarial reviewer, Enhanced L2, **read-only**, Orchestrator 가 review-logs/ 에 쓴다 (line 17), `isolation: worktree` 권장 (line 167-178)
- `fact-checker.md`: Claim-by-claim 검증, Read+Web only, 부모와 동일 isolation 패턴
- `translator.md`: EN→KO, glossary 기반, self-review + Translation pACS, Write tool 사용 가능 (단 SOT 외 — `pacs-logs/`, `translations/glossary.yaml`)

이 3개 패턴은 **Centralized 의 정확한 본보기** — Orchestrator main thread + 단방향 회신 + 격리. 자식 시스템 (KR+US 주식) 에서 그대로 유전됨.

### BLOCKED 도구 목록 (트레이딩 핵심 경로에서 제외)

| 도구 | 사유 | 출처 |
|---|---|---|
| OpenAI Swarm 라이브러리 그대로 | "교육용/실험용, production 아님" + Claude Code 격리 충돌 | R02-AT-A3 |
| AutoGen group chat 그대로 | Claude Code 단일 main 제약 | R02-AT-A3 |
| LATS (MCTS rollout) | 트레이딩 look-ahead bias + rollout 비용 비현실 | R02-AT-A1 [LOCAL-BLOCKED] |
| GoT (Graph of Thoughts) | 운영 사례 부재, toy task만 | R02-AT-A1 |
| Worker-to-worker direct messaging | Claude Code 격리 제약 | R02-PI-A2 |
| `mcp__claude_ai_Figma__*`, Gmail/Calendar (트레이딩 결정 경로) | SaaS, 트레이딩 핵심 경로 외 | R01-WA-A6, SaaS-FLAG |
| `mcp__claude_ai_Notion__*` (저널 사본 외) | SaaS, 사본 동기화만 허용 | R01-WA-A6 |
| Cloud-hosted vector store (Pinecone, Weaviate cloud) | local-only 원칙 | 본 PRD 절대 조건 |
| Self-Refine 매매 판단 적용 | Huang 2024 oracle 없으면 정확도 하락 | R02-AT-A1 |
| LLM 직접 표 데이터 해석 (raw CSV/JSON dump) | T8 환각 hard rule | R02-AT-A4 |
| 단일 세션 24h+ 운영 | 환각 회귀 + auto-compact 누락 | R02-AR-A2, R02-PI-A7 |
| Cloud sync 폴더 (OneDrive/iCloud/Dropbox) 내 SOT | 락 무시 + partial sync 데이터 손상 | R02-AR-A4 |
| Agent Teams 24/7 production backbone | EXPERIMENTAL, lead 죽으면 붕괴 | R02-PI-A2 |
| HTTP hook 외부 endpoint (트레이딩 결정) | local-only 위반 | R02-PI-A1 [LOCAL-PARTIAL] |
| Anthropic/OpenAI/Gemini API tool calling (로컬 강제 필요 시 대안 있음) | [SaaS-FLAG] — vLLM+XGrammar+Qwen3 로컬 대안 | R02-LM-A4 |

### 절대 기준 관점에서의 성찰 (CLAUDE.md 절대 기준 1/2/3)

- **절대 기준 1 (품질)**: 본 보고서는 두 패턴을 표면 비교 대신 R02 디지스트 인용으로 근거 부여, 의사 코드로 구현 가능성 검증, 한계와 반증을 명시. 토큰/분량 무제한 적용.
- **절대 기준 2 (SOT)**: Centralized 는 Orchestrator-only writer 자연스러움. Distributed 는 SQLite WAL + claim-based update + atomic write 로 단일 writer 의 정신을 유지 (각 worker 가 자기 책임 task 의 writer). 두 패턴 모두 본 절대 기준 준수 가능.
- **절대 기준 3 (CCP)**: 본 보고서 자체는 코드 변경이 아니라 연구 산출물. 그러나 두 패턴 구현 단계에서 CCP-1 (의도 파악) → 2 (영향 범위) → 3 (변경 설계) 가 워크플로우 단계로 들어가야 함 — 각 specialist subagent 의 `.claude/agents/*.md` 가 CCP 를 명시적으로 따르도록 system prompt 작성.

### 최종 권장

- **Branch 2.1 Centralized 를 default**, Branch 2.2 Distributed 를 **specific bounded domains 에서 보조** (시장별 24/7 데몬, 분기 시나리오, 대등 의견 다양성).
- 부모 AgenticWorkflow 의 reviewer/fact-checker/translator 패턴을 그대로 자식 시스템에 유전.
- Agent Teams 는 EOD 분석 한정, 24/7 backbone 미사용 (R02-PI-A2 EXPERIMENTAL).
- Self-built MCP (KIS, Alpaca) 를 distributed worker 의 통신 백본으로 우선 구현.
- 모든 게이트는 항상 코드 layer (Hook exit 2 + Pydantic + 부모 reviewer subagent) — LLM 자체 게이트 금지 (Huang 2024 + R02-AT-A3 MetaGPT 비판).
