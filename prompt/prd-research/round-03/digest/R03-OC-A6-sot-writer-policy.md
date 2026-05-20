---
id: R03-OC-A6-sot-writer-policy
round: 3
teammate: OC
axis_id: A6
axis_name: SOT writer 정책 + file-mediated handoff (Distributed)
canonical_axis: data-persistence-sot  # 다축
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§Orchestrator–Subagent 패턴 §책임 매트릭스", "§에이전트 역할 정의 + 핸드오프 규칙"]
tradeoffs:
  - "Centralized orchestrator-only writer vs Distributed claim-based + atomic write"
  - "단일 책임 명확 vs handoff_log trace 분산"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  SOT 쓰기는 누구만 하나. Distributed 변종에서 단일 writer 정책을 어떻게
  유지하나 (claim-based + atomic).
sources: []
linked: [R03-OC-full, R03-SR-A3-file-based-state, R02-AR-A4-file-locking]
saas_flag: false
notes: |
  절대 기준 2 (단일 SOT + 단일 writer) 가 본 axis 의 핵심. Distributed 변종도
  "각 worker 가 자기 task의 writer" 로 정신 유지.
---

# OC A6 — SOT Writer Policy

## 절대 기준 2 합치 (양 branch)

**SOT 쓰기는 Orchestrator 만** (또는 Distributed 의 경우 task-claim worker 만).
- Subagent: read-only 권장
- Hook scripts: read-only (`_context_lib.py` 주석 명시)
- LLM agent 직접 SOT 편집: 정책 금지

## Centralized 단일 writer 패턴

```python
# Orchestrator main thread 가 단독 SOT 쓰기
sot.write_run_started(run_id)
sot.write_task_result(run_id, task_id, parsed)
sot.write_review(run_id, "fact_check", fact_check)
sot.write_run_completed(run_id)
```

R02-AR-A4: SQLite WAL = ACID 보장 + reader 다수 + writer 1 자연 정합.

## Distributed file-mediated handoff

```yaml
# state/handoff-rules.yaml — 모든 worker 가 같은 규칙 참조
version: 1
rules:
  - source: kr-screener
    when: "len(candidates) > 0"
    handoff_to: cross-market-analyzer
    delivery: queue
    queue: q_cross_input

  - source: cross-market-analyzer
    when: "ready (kr_input AND us_input within 6h)"
    handoff_to: risk-officer
    queue: q_risk_input

  - source: risk-officer
    when: "always"
    handoff_to: portfolio-synthesizer

  - source: portfolio-synthesizer
    when: "decision.confidence >= 0.6"
    handoff_to: human-or-broker
    delivery: notification + queue
```

이 SOP = MetaGPT 영감 (R02-AT-A3 5/5). 차이: 중앙 PM 없이 SOP **자체**가 흐름 정의.

## Atomic handoff (single transaction)

```python
# kr-screener worker — 단일 transaction
def kr_screener_worker():
    while True:
        task = atomic_dequeue("state/queues/q_kr_input")
        candidates = run_kr_screening(task)
        rules = sot.load_handoff_rules()
        my_rules = [r for r in rules if r.source == "kr-screener"]
        for rule in my_rules:
            if eval_condition(rule.when, candidates):
                sot.transact(lambda tx: (
                    tx.enqueue(rule.queue, {...}),
                    tx.update_task(task.id, status="handed_off"),
                    tx.log_handoff(rule, task.id)))
```

## Worker_complete pattern (atomic 순서)

```python
def worker_complete(task_id, result):
    artifact_path = f"artifacts/{task_id}.json"
    atomic_write(artifact_path, result)        # tmp + fsync + os.replace
    # 그 다음에야 status update — eventual consistency 회피
    sot.execute("UPDATE tasks SET status='completed', result_path=?, updated_at=? "
                "WHERE id=? AND owner=?",
                [artifact_path, now(), task_id, my_agent_id])
```

순서 중요: artifact 작성 후 status 갱신 (R02-AR-A4 atomic).

## Mailbox / event bus

`update_work_log.py` (PostToolUse hook, 이미 존재) 확장:

```python
def emit_event(event_type, payload):
    msg_id = ulid()
    path = f"state/mailbox/{event_type}/{msg_id}.json"
    atomic_write(path, {"id": msg_id, "from": my_agent_id, "type": event_type,
                        "ts": now(), "payload": payload})
```

다른 에이전트는 mailbox polling 또는 FileChanged hook (R02-PI-A1) 으로 watch.

## LOCAL 매핑

| 컴포넌트 | 태그 |
|---|---|
| SQLite WAL `state/workflow.sqlite` | [LOCAL-OK] |
| `os.replace` atomic write | [LOCAL-OK] |
| filelock / portalocker | [LOCAL-OK] |
| Mailbox 디렉토리 | [LOCAL-OK] |
| Worker-to-worker direct messaging | **BLOCKED** (R02-PI-A2 격리) |
| Cloud sync 폴더 (OneDrive/iCloud) 내 SOT | **BLOCKED** (R02-AR-A2/A4) |
