---
id: R03-OC-A3-task-graph-runner
round: 3
teammate: OC
axis_id: A3
axis_name: Task Management System 활용 (claim-pull / 3-source 완료 검증)
canonical_axis: task-graph-runner
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§Task Management System 활용 + 분산 환경 task 큐 디자인"]
tradeoffs:
  - "Centralized 단일 TaskCreate/Update vs Distributed claim-pull"
  - "completion 신뢰 (status=completed) vs 3-source 검증"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Task graph 를 어떻게 운영하나 — dependency resolution + completion 검증 +
  retry 정책. R02-PI-A2 "Task status can lag" 공식 인정 의 대응.
sources: []
linked: [R03-OC-full, R02-PI-A2-subagent-fork-worktree, R02-AR-A4-file-locking]
saas_flag: false
notes: |
  Distributed 변종의 SQLite WAL claim-based pull 코드 (BEGIN IMMEDIATE) 가
  race condition 자동 회피 (R02-AR-A4 ACID).
---

# OC A3 — Task Management System

## Lifecycle (양 branch 공통)

```
pending → in_progress → completed
                     ↘ blocked (dependency unmet)
                     ↘ failed (max retries exceeded)
                     ↘ escalated (L2 FAIL 후 사람 호출)
```

## Centralized 운영 패턴

```python
# 1. Task 생성 — workflow.md 기반
for step in workflow.steps:
    TaskCreate(id=step.id, title=step.name, agent=step.agent,
               depends_on=step.depends_on, timeout_sec=step.timeout or 1800,
               retry_budget=3)

# 2. Ready queue 선택
ready = sot.query("""
  SELECT id FROM tasks
   WHERE status='pending' AND NOT EXISTS (
     SELECT 1 FROM task_deps d
      WHERE d.task_id=tasks.id
        AND d.depends_on_id NOT IN
            (SELECT id FROM tasks WHERE status='completed'))
""")

# 3. 병렬 limit (R02-PI-A2 동시 cap 미문서화 → 보수적 3 worker)
for batch in chunked(ready, n=3):
    parallel_dispatch([AgentCall(...) for t in batch])

# 4. PostToolUse hook (update_work_log.py 이미 존재) 가 9개 도구 추적
```

## Distributed 변종 — SQLite WAL claim-based pull

```sql
CREATE TABLE tasks (
  id TEXT PRIMARY KEY, type TEXT, status TEXT, owner TEXT,
  payload JSON, result_path TEXT, created_at INT, claimed_at INT,
  updated_at INT, attempts INT DEFAULT 0, sla_deadline INT,
  parent_task TEXT, FOREIGN KEY (parent_task) REFERENCES tasks(id));

CREATE TABLE task_deps (task_id TEXT, depends_on_id TEXT,
                        PRIMARY KEY (task_id, depends_on_id));

CREATE TABLE handoff_log (id INT PRIMARY KEY AUTOINCREMENT,
                          from_agent TEXT, to_agent TEXT, task_id TEXT,
                          rule_id TEXT, at INT);
```

```python
def atomic_claim(agent_id, task_type):
    """경쟁 없이 한 worker만 task 획득."""
    with sot.transaction() as tx:  # SQLite BEGIN IMMEDIATE
        row = tx.execute("SELECT id FROM tasks WHERE type=? AND status='pending' "
                         "AND NOT EXISTS (...) ORDER BY created_at LIMIT 1", [task_type]).fetchone()
        if not row: return None
        tx.execute("UPDATE tasks SET status='claimed', owner=?, claimed_at=? "
                   "WHERE id=? AND status='pending'", [agent_id, now(), row.id])
        return row.id
```

SQLite BEGIN IMMEDIATE = race condition 자동 회피 (R02-AR-A4 ACID).

## 3-source 완료 검증 (R02-PI-A2 한계 대응)

R02-PI-A2 공식 인정: "Task status can lag — teammates sometimes fail to mark
tasks as completed, which blocks dependent tasks."

→ **status=completed 만으로 신뢰 X.**

```python
def is_actually_completed(task_id) -> bool:
    s1 = sot.task_status(task_id) == "completed"
    s2 = sot.artifact_exists(task_id)        # 결과 파일 존재
    s3 = sot.artifact_size(task_id) > MIN_SIZE  # 비어있지 않음
    return s1 and s2 and s3
```

본 시스템 L0 Anti-Skip Guard 와 정확히 일치 — task 단위까지 끌어내림.

## Reclaim stale tasks (Distributed)

```python
def reclaim_stale_tasks():
    """SLA timeout 후 claimed → pending 복귀, 다른 worker 재처리."""
    sot.execute("""
      UPDATE tasks SET status='pending', owner=NULL, claimed_at=NULL
       WHERE status='claimed' AND claimed_at < ? - sla_timeout
    """, [now()])
```

## query_workflow.py 활용 (이미 존재)

```bash
python query_workflow.py blocked   # blocking chain 출력
python query_workflow.py weakest   # 가장 낮은 pACS step
python query_workflow.py retry     # retry budget 소진 step
```

Orchestrator 의 self-introspect (메타 인지) 진입점.
