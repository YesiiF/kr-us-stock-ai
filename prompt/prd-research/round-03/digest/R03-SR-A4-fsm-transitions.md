---
id: R03-SR-A4-fsm-transitions
round: 3
teammate: SR
axis_id: A4
axis_name: Structured FSM (Branch 5.2 — transitions.yaml + WorkflowFSM + forbidden + Saga)
canonical_axis: fsm-transitions-declaration
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["Branch 5.2 §관점 + §transitions.yaml + §WorkflowFSM + §FSM 상세"]
tradeoffs:
  - "invariant 강제 (장점) vs over-engineering 비용"
  - "선언적 review (장점) vs guard DSL 복잡도"
choices_count: 1  # FSM 단일 접근
created_at: 2026-05-19
status: final
confidence: medium  # Guard DSL 표준 미확정 (SR §파킹 2)
source_question: |
  FSM 어떻게 선언적으로 정의 (transitions.yaml + WorkflowFSM Python). 9 state +
  10 transition + 4 forbidden + Saga compensation.
sources: []
linked: [R03-SR-full, R03-SR-A1-sot-schema-design, R03-SR-A5-resume-from-disk, R02-AT-A7-classical-principles, R02-AT-A6-determinism]
saas_flag: false
unresolved:
  - "Guard DSL 표준 (SR §파킹 2): AST whitelist vs YAML 구조화 vs Python callable"
notes: |
  R02-AT-A7 §5 정면 채택. "트레이딩 시스템 데이터·주문·상태 layer 는 이 5 패턴
  절대 우선" — FSM + Event Sourcing + Circuit Breaker + Hexagonal + Unix.
---

# SR A4 — Structured FSM

## State list (9 states)

```
INIT → UNIVERSE_LOADED → SCREENED → SIGNAL_GENERATED → RISK_CHECKED → ORDERED → JOURNALED
   │            │              │              │                │             │
   └─────────────────────── HALTED ←─────────────────────────── COMPENSATING ─┘
            (kill-switch trigger from any state)
```

| State | Description | Special |
|---|---|---|
| INIT | Workflow created | is_initial |
| UNIVERSE_LOADED | Daily universe fetched (KR + US) | requires outputs/step-1 |
| SCREENED | Screeners applied | requires outputs/step-2 |
| SIGNAL_GENERATED | Buy/sell/hold signals derived | requires outputs/step-3 |
| RISK_CHECKED | Position sizing + heat | guards: kill_switch == false |
| ORDERED | Orders submitted to brokers | requires journal/orders-*.jsonl |
| JOURNALED | Fills posted + decision log | is_terminal |
| HALTED | Kill-switch / hard failure | is_error |
| COMPENSATING | Saga rollback in progress | is_error: false (explicit rollback) |

## transitions.yaml (10 transitions + 4 forbidden + 3 Saga compensations)

```yaml
schema_version: "1.0.0"
workflow_kind: "daily-kor-us"

states: [...]   # 9개 위 표

transitions:
  - id: T01
    from: INIT
    to: UNIVERSE_LOADED
    trigger: "load_universe"
    guards:
      - "now() >= today_at('07:00:00 KST')"
      - "kill_switch_active == false"
    action: "dispatch_universe_loaders"

  - id: T02
    from: UNIVERSE_LOADED
    to: SCREENED
    trigger: "run_screeners"
    guards:
      - "all_outputs_exist(['outputs/step-1-universe-kor.json',
                            'outputs/step-1-universe-us.json'])"
      - "all_outputs_pass_schema()"
    action: "dispatch_screener_subagents"

  # ... T03 (signal), T04 (risk_check), T05 (submit_orders), T06 (journal_fills),
  # T07 (cancel_orders ORDERED→COMPENSATING), T08 (compensation_complete COMPENSATING→HALTED)

  - id: T09
    from: "*"
    to: HALTED
    trigger: "kill_switch"
    guards:
      - "kill_switch_active == true"
    action: "stop_all_pending"

  - id: T10  # retry transitions
    from: SIGNAL_GENERATED
    to: SIGNAL_GENERATED
    trigger: "retry_signal"
    guards:
      - "task.retries < task.max_retries"
      - "now() >= task.retry_after"
    action: "redispatch_with_same_idempotency_key"

forbidden:
  - from: ORDERED
    to: SCREENED
    reason: "Cannot re-screen after orders submitted. Use COMPENSATING."
  - from: JOURNALED
    to: ORDERED
    reason: "Workflow is terminal once journaled."
  - from: HALTED
    to: ORDERED
    reason: "Manual approval required before exiting HALTED."
  - from: INIT
    to: ORDERED
    reason: "Must pass through screening + risk-check stages."

compensations:
  ORDERED:
    compensating_action: "submit_cancel_for_each_pending"
    note: "Slippage may prevent full reversal — book residual P&L."
  RISK_CHECKED:
    compensating_action: "noop"
  SIGNAL_GENERATED:
    compensating_action: "noop"
```

## WorkflowFSM Python class

```python
class WorkflowFSM:
    def __init__(self, transitions_path, sot_path):
        self.definition = yaml.safe_load(Path(transitions_path).read_text())
        self._validate_transitions_schema()
        self.sot_path = sot_path
        self.def_sha = sha256_file(transitions_path)

    def attempt(self, trigger, context) -> TransitionResult:
        """Try to fire a trigger from current state. Single point of mutation."""
        with filelock.FileLock(self.sot_path + ".lock", timeout=30):
            sot = yaml.safe_load(Path(self.sot_path).read_text())

            # 1) Verify FSM def hasn't changed mid-flight
            if sot["fsm"]["transitions_sha256"] != self.def_sha:
                raise FSMDefinitionDrift("transitions.yaml hash mismatch")

            current = sot["fsm"]["current_state"]

            # 2) Find candidate
            candidate = self._find_transition(current, trigger)
            if not candidate:
                return TransitionResult.rejected(f"No transition from {current} via {trigger}")

            # 3) Check forbidden list
            if self._is_forbidden(current, candidate["to"]):
                return TransitionResult.forbidden(f"{current}→{candidate['to']} forbidden")

            # 4) Evaluate guards (deterministic, no LLM)
            for guard_expr in candidate.get("guards", []):
                ok = evaluate_guard(guard_expr, sot, context)
                self._audit_guard(sot, trigger, guard_expr, ok)
                if not ok:
                    return TransitionResult.blocked(guard=guard_expr)

            # 5) Execute action BEFORE commit
            try:
                action_result = run_action(candidate["action"], sot, context)
            except Exception as e:
                sot["fsm"]["blocked_transitions"].append({
                    "tid": candidate["id"], "at": now_iso(),
                    "failed_guard": "action_error", "reason": str(e)[:500]})
                self._atomic_write(sot)
                return TransitionResult.action_failed(error=e)

            # 6) Commit (atomic write)
            sot["fsm"]["transition_log"].append({
                "tid": candidate["id"], "from": current, "to": candidate["to"],
                "at": now_iso(), "trigger": trigger, "outcome": "ok"})
            sot["fsm"]["current_state"] = candidate["to"]
            sot["fsm"]["entered_at"] = now_iso()
            sot["current_phase"] = candidate["to"].lower()  # B5.1 mirror
            self._atomic_write(sot)
            return TransitionResult.ok(new_state=candidate["to"], action_result=action_result)
```

## SOT extension — fsm 섹션

Branch 5.1 의 state.yaml 에 `fsm:` 섹션 추가:

```yaml
fsm:
  workflow_kind: "daily-kor-us"
  transitions_ref: "transitions.yaml"
  transitions_sha256: "f1a4...9b80"   # pin FSM definition version
  current_state: "SIGNAL_GENERATED"
  entered_at: "2026-05-19T09:01:30+09:00"
  guard_evaluations: [...]             # last guard check audit
  transition_log: [...]                # append-only (CQRS read view)
  blocked_transitions: [...]           # diagnostics
  circuit_breakers:
    kis:    {state: "closed", fail_count: 0, last_failure: null}
    alpaca: {state: "closed", fail_count: 0, last_failure: null}
    fmp:    {state: "half-open", fail_count: 3, last_failure: "..."}
    claude: {state: "closed", fail_count: 0, last_failure: null}
```

## Guard DSL — AST whitelist (보안)

```python
# 자체 구현 권장 (SR §파킹 5: transitions package vs python-statemachine vs 자체)
import ast

ALLOWED_NODES = (ast.Module, ast.Expression, ast.Compare, ast.BoolOp, ast.UnaryOp,
                 ast.BinOp, ast.Name, ast.Load, ast.Constant, ast.Call, ast.Attribute,
                 ast.GeneratorExp, ast.comprehension, ast.Set, ast.SetComp, ast.List,
                 ast.ListComp)

def evaluate_guard(expr, sot, context):
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            raise ValueError(f"disallowed node: {type(node).__name__}")
    env = {"sot": sot, "context": context, "now": now,
           "all_outputs_exist": all_outputs_exist,
           "circuit_breaker": get_cb, "kill_switch_active": ...}
    return eval(compile(tree, "<guard>", "eval"),
                {"__builtins__": {"len": len, "all": all, "any": any}},
                env)
```

`eval(guard)` 직접 호출 = **보안 사고** — AST whitelist 필수.

## 강점 / 한계

**강점**:
- Invariant 구조적 강제 (ORDERED→SCREENED 금지).
- R02-AT-A7 5 패턴 정합 (FSM + ES + CB + Hexagonal + Unix).
- Saga compensation 명시화 (transitions.yaml `compensations:`).
- Observability (transition_log audit).
- 재현성 (같은 input → 같은 sequence).

**한계**:
- Over-engineering 비용 (단순 backtest 무거움).
- LLM 이 FSM 우회 가능 (state.yaml 직접 편집).
- schema evolution 부담 (transitions.yaml 변경 시 진행 중 워크플로우 호환).
- Guard DSL 복잡도 (자체 evaluator).

## 반증 사례

- FSM 너무 거시적 → 종목 1개 실패 시 SCREENED 전체 blocked → **per-symbol FSM** 추가 (SR §파킹 1).
- transitions.yaml ↔ 코드 sync drift → action 함수 없는 yaml → runtime crash → setup_init 검증.
- `eval(guard)` 보안 → AST whitelist 필수.
- 인간 수동 편집 (긴급 운영) → 강제 unlock + audit trail.
- LLM wrong trigger 반복 호출 → 같은 state 무한 retry → retry budget + CB 필수.

## 권장 (PRD §9 입력)

- Branch 5.2 단독 = **over-engineered for MVP**. Saga / Order 단계만 우선 도입 (Phase 2).
- 전체 FSM 승격 = Phase 3 (Balanced) ~ Phase 3 후속 (Full-Defensive).
- Guard DSL AST whitelist 표준화.
- transitions.yaml ↔ action 함수 setup_init 자동 검증.
- per-symbol FSM 도입 ROI 평가 (round-04).
