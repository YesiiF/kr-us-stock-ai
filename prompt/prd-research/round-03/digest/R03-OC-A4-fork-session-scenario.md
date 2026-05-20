---
id: R03-OC-A4-fork-session-scenario
round: 3
teammate: OC
axis_id: A4
axis_name: /fork-session 시나리오 분기 + 결과 회수 모더레이터 패턴
canonical_axis: fork-session-usage
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§/fork-session — 시나리오 분기"]
tradeoffs:
  - "transcript clone (메모리 분리) vs task fork (영속)"
  - "Orchestrator 직접 모니터 불가 vs file polling"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: medium
source_question: |
  대조 가설 (FOMC up/down/hold) 또는 전략 시뮬레이션 시 /fork-session 어떻게
  쓸까. 결과 회수 + 모더레이터 패턴.
sources: []
linked: [R03-OC-full, R02-PI-A2-subagent-fork-worktree]
saas_flag: false
unresolved:
  - "R01-WA-A6 #4 /fork-session vs EnterWorktree 직교성 미확정"
notes: |
  Fork 세션은 부모 history 미공유 → file polling 으로 결과 회수.
  부모 세션 불변 보장.
---

# OC A4 — /fork-session 시나리오 분기

## 메커니즘 (R02-PI-A2)

- transcript 복제 + 새 session ID.
- 부모 세션 **불변**, 메모리 공유 없음.
- 별도 conversation.jsonl 영속됨.
- 결과 회수: fork 세션의 출력 = SOT 파일 commit 또는 artifact 디렉토리 → 부모가 `Read` 로 회수.

## 사용 시점

- FOMC 25bp 인하 / 동결 / 인상 같은 대조 가설 병렬 탐색
- 동일 데이터에 Momentum vs Mean Reversion 시뮬레이션
- Orchestrator 본세션 보존, fork된 세션 독립 진행

## 의사 코드 (모더레이터 패턴)

```python
def explore_branching_scenarios(question, scenarios):
    """3개 시나리오 분기 → 결과 회수 → Orchestrator 통합"""
    fork_handles = []
    for sc in scenarios:
        handle = fork_session(
            initial_prompt=f"Analyze under scenario: {sc.label}\n{question}",
            output_artifact_path=f"state/forks/{run_id}/{sc.label}.json")
        fork_handles.append((sc, handle))

    # Orchestrator 가 fork 세션 직접 모니터 못함 — file polling
    for sc, handle in fork_handles:
        wait_for_artifact(handle.output_artifact_path, timeout=1800)

    # 모더레이터 (R02-AT-A3 Debate 변종)
    branches = [sot.read_artifact(f"state/forks/{run_id}/{sc.label}.json")
                for sc, _ in fork_handles]
    moderator_result = AgentCall(
        subagent_type="portfolio-synthesizer",
        prompt=render_moderator_prompt(branches)).run()
    return moderator_result
```

## Distributed 변종 — task fork

분산 환경에서는 fork-session 대신 **task fork** (SOT level 분기):

```python
def cross_market_worker():
    task = atomic_claim(...)
    base = run_base_analysis(task)
    if base.scenarios:
        for sc in base.scenarios:  # ['hawkish_fed', 'dovish_fed', 'hold']
            sub_id = sot.task_create(
                type="risk_under_scenario",
                payload={"base": base, "scenario": sc},
                parent=task.id)
```

Task fork 는 fork-session 보다 영속적 (SOT level) — postmortem 재현 가능.

## 결과 병합 전략

| 패턴 | 적용 |
|---|---|
| **Orchestrator-as-moderator** | bull/bear/quant 의견 충돌 → Orchestrator 종합 |
| **Synthesizer subagent** | 분기 시나리오 통합 → portfolio-synthesizer |
| **Voting / Debate** | n=3 round=2 Debate (R02-AT-A3) |
| **Reviewer veto** | reviewer 가 모든 분기 검토, FAIL 시 fork 재시도 |

## 한계 + 파킹

- R02-PI-A2 "두 메커니즘 (fork-session vs EnterWorktree) 동등 가능성" 미확정 (R01-WA-A6 #4) — round-04
- 부모 history 미공유 → 컨텍스트 다시 빌드 비용
- Fork 세션 fail-loud 보장 필요 (timeout + artifact 미생성 시 escalation)

## LOCAL 매핑

| 도구 | 태그 |
|---|---|
| `/fork-session` | [LOCAL-OK] (모델 호출 API) |
| Fork artifact file polling | [LOCAL-OK] |
| Cross-fork SOT 공유 | [LOCAL-OK] (단일 writer 정책 — Orchestrator 만) |
