---
id: R03-SR-A5-resume-from-disk
round: 3
teammate: SR
axis_id: A5
axis_name: Resume from disk + integrity check (FSM + file 양 branch)
canonical_axis: failure-recovery  # 다축
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§시나리오 1: 세션 만료 → checkpoint resume", "§FSM 상태 재개", "§Integrity check"]
tradeoffs:
  - "in_progress → failed 강등 (resume safety) vs retries 카운트 보존"
  - "transition_log replay (FSM 무결성) vs YAML schema_version assertion (file)"
choices_count: 2  # file resume + FSM resume
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Session 만료 / PreCompact 후 어떻게 재개? Integrity check 무엇.
sources: []
linked: [R03-SR-full, R03-SR-A3-file-based-state, R03-SR-A4-fsm-transitions, R02-PI-A7-context-compaction, R02-AR-A2-process-persistence]
saas_flag: false
notes: |
  AgenticWorkflow `restore_context.py` 패턴 그대로 차용 + FSM resume 추가
  (Branch 5.2).
---

# SR A5 — Resume from Disk

## 시나리오 1: Session 만료 (Branch 5.1 — File-based)

```python
def resume_from_disk(workflow_id: str) -> WorkflowContext:
    """SessionStart hook 또는 새 세션 첫 행동."""
    sot = yaml.safe_load(Path("state.yaml").read_text())

    # 1) Integrity check
    validate_sot_schema(sot)
    if sot["workflow_id"] != workflow_id:
        raise StateMismatch(f"SOT belongs to {sot['workflow_id']}, expected {workflow_id}")

    # 2) Resume point = last "succeeded" + 1
    pending = [t for t in sot["tasks"] if t["status"] in ("pending", "running", "failed")]
    if not pending:
        return WorkflowContext(phase="complete", next_action=None)

    # 3) "running" 비정상 (이전 세션 중간 죽음) → "failed" 강등
    for t in pending:
        if t["status"] == "running":
            t["status"] = "failed"
            t["error"] = {"type": "session_died",
                          "message": "previous session terminated mid-execution",
                          "classified_as": "timeout"}
            t["retries"] = t.get("retries", 0)  # do NOT increment

    # 4) Save (atomic) demoted state
    sot_atomic_update(lambda _: sot)

    # 5) Next action
    next_task = next((t for t in pending if can_run(t, sot)), None)
    return WorkflowContext(phase=sot["current_phase"], next_action=next_task)


def can_run(task, sot) -> bool:
    """모든 depends_on이 succeeded?"""
    for dep_id in task.get("depends_on", []):
        dep = next((t for t in sot["tasks"] if t["id"] == dep_id), None)
        if not dep or dep["status"] != "succeeded": return False
    return True
```

→ 핵심: **"running" 상태 자동 "failed" 강등** + retries 카운트 보존 (다음 시도가
첫 시도처럼 보이지 않게).

## 시나리오 2: FSM 상태 재개 (Branch 5.2)

```python
def resume_from_disk_with_fsm(workflow_id: str) -> WorkflowFSM:
    sot = yaml.safe_load(Path("state.yaml").read_text())

    # 1) Integrity: FSM def hash matches?
    current_def_hash = sha256_file("transitions.yaml")
    if sot["fsm"]["transitions_sha256"] != current_def_hash:
        raise FSMDefinitionDrift(
            "transitions.yaml changed since last run. Migration required.")

    # 2) Replay transition log to verify current_state consistency
    replay_state = "INIT"
    for log in sot["fsm"]["transition_log"]:
        replay_state = log["to"]
    if replay_state != sot["fsm"]["current_state"]:
        raise StateCorruption(
            f"transition_log reduces to {replay_state} but current_state="
            f"{sot['fsm']['current_state']}")

    # 3) Detect "in-flight" failure
    last_log = sot["fsm"]["transition_log"][-1] if sot["fsm"]["transition_log"] else None
    if last_log and last_log["outcome"] == "in_flight":
        # Action 시작 but commit 없음 → side effects 가능 (주문!)
        # MUST go through compensation
        force_state_to_compensating(sot)

    return WorkflowFSM("transitions.yaml", "state.yaml")
```

→ 핵심: **transition_log replay 로 current_state 일관성 검증** + in-flight 감지.

## Integrity check (양 branch 공통)

```python
def validate_sot_invariants(sot: dict) -> list[str]:
    """Return list of invariant violations. Empty = clean."""
    errors = []
    # I1: schema version known
    if sot["schema_version"] not in {"1.0.0", "1.1.0"}:
        errors.append(f"unknown schema_version: {sot['schema_version']}")
    # I2: current_state ∈ states (FSM 일 때)
    if "fsm" in sot:
        valid = {s["name"] for s in fsm_def["states"]}
        if sot["fsm"]["current_state"] not in valid:
            errors.append(f"current_state '{sot['fsm']['current_state']}' not in FSM")
    # I3: phase_history 단조 (no time-travel)
    times = [ph["entered_at"] for ph in sot["phase_history"]]
    if times != sorted(times): errors.append("phase_history not monotonic")
    # I4: portfolio cash 양수 (margin 없을 때)
    if sot["portfolio"]["cash_krw"] < 0 and not sot["portfolio"].get("margin_enabled"):
        errors.append(f"negative KRW cash without margin")
    # I5: task dependencies acyclic
    if has_cycle(sot["tasks"]): errors.append("task dependency cycle")
    # I6: succeeded task 의 output_sha256 == disk
    for t in sot["tasks"]:
        if t["status"] == "succeeded" and t.get("output_ref"):
            actual = sha256_file(t["output_ref"])
            if actual != t["output_sha256"]:
                errors.append(f"output drift: {t['id']} sha mismatch")
    # I7: kill_switch_active → state ∈ {HALTED, COMPENSATING}
    if sot["portfolio"]["risk_budget"]["kill_switch_active"]:
        if "fsm" in sot and sot["fsm"]["current_state"] not in {"HALTED", "COMPENSATING"}:
            errors.append(f"kill-switch active but state={sot['fsm']['current_state']}")
    return errors
```

이 함수가 **FSM transition 직전 + 직후 + on resume** 호출되면 어떤 단계에서
SOT 가 corrupted 되었는지 즉시 감지.

## 컨텍스트 예산 고갈 대응 (R02-PI-A7)

R02-PI-A7: 1M context 도 ~150K compact. R02-AT-A4: "정형 → file/SQL, in-context는 working만."

```python
def load_context_for_phase(phase: str, sot: dict) -> dict:
    """현재 phase 에 필요한 정보만 LLM 컨텍스트에 inject."""
    base = {"workflow_id": sot["workflow_id"], "current_phase": sot["current_phase"],
            "run_id": sot["run_id"]}
    if phase == "signal_generated":
        # Signal 단계 = screener 결과만, 호가 시계열 X
        base["screened_refs"] = [t["output_ref"] for t in sot["tasks"]
                                 if t["phase"] == "screened" and t["status"] == "succeeded"]
    elif phase == "risk_checked":
        base["portfolio"] = sot["portfolio"]
        base["signal_refs"] = [...]
    elif phase == "ordered":
        base["risk_budget"] = sot["portfolio"]["risk_budget"]
        base["pending_orders_ref"] = "outputs/step-4-risk-checked.json"
    return base
```

→ **LLM 컨텍스트 ≠ SOT 전체**. 필요한 section 만 inject, 나머지는 disk lazy load.

## AgenticWorkflow PreCompact hook 확장

기존 `save_context.py` (PreCompact + SessionEnd) 가 트레이딩 critical state 도 dump:
- 미체결 주문
- Position summary
- Risk budget 잔량
- Last transition_log entry
- FSM current_state + transitions_sha256

→ Compact 후에도 즉시 resume 가능.

## 권장 (PRD §9/§19 입력)

- SessionStart hook → resume_from_disk 자동 호출 (양 branch).
- "running" → "failed" 자동 강등 (retries 보존).
- validate_sot_invariants 매 transition / resume 호출.
- transitions_sha256 핀 (FSM definition drift 감지).
- LLM 컨텍스트 load_context_for_phase 로 필요한 section 만.
- PreCompact hook 트레이딩 critical state dump.
