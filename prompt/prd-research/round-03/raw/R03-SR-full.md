---
id: R03-SR-full
round: 3
teammate: SR
axis_id: X
axis_name: State & Recovery Coder 전체 raw (Branch 5.1 File-Based + Branch 5.2 Structured FSM)
canonical_axis: state-file-schema  # 다축
kind: raw
raw_full: true
agent_id: a121df396b3466c20
agent_duration_ms: 501036
agent_output_tokens: 68222
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  SOT 스키마 + 에이전트 간 상태 전달 + 에러 복구 + Saga compensation +
  KIS idempotency dedup 을 File-Based(투명·단순) vs Structured FSM
  (invariant 강제·재현성) 두 접근. 의사 코드 + JSON/YAML 예시 + AgenticWorkflow
  `_context_lib.py` 재사용 평가 + R02-AR-A8 RPO 5m/RTO 30m.
sources:
  - "R02-AR-A2-process-persistence (24/7 backbone NSSM/launchd/systemd)"
  - "R02-AR-A4-file-locking (filelock/portalocker/SQLite WAL/DuckDB/SOT single-writer/atomic write)"
  - "R02-AR-A5-failure-recovery (tenacity/pybreaker/saga/DLQ/kill-switch/KIS idempotency 미지원)"
  - "R02-AR-A8-disaster-recovery (RPO 5m/RTO 30m/sops/age secret backup)"
  - "R02-PI-A2-subagent-fork-worktree (subagent context isolation)"
  - "R02-PI-A7-context-compaction (PreCompact critical state dump)"
  - "R02-AT-A4-memory-architecture (Working/Episodic/Semantic; MemGPT/Letta; RAG vs SQL vs in-context)"
  - "R02-AT-A6-determinism (Idempotency, Saga compensation, LLM seed 미지원)"
  - "R02-AT-A7-classical-principles (FSM, Event Sourcing/CQRS, Hexagonal, Bulkhead-CB)"
  - "R01-WA-A3-sot-persistence"
  - "CLAUDE.md (existing context-preservation system; SOT single-file single-writer)"
  - "docs/protocols/context-preservation-detail.md"
  - ".claude/hooks/scripts/_context_lib.py + generate_context_summary.py"
linked:
  - R02-AR-A2-process-persistence
  - R02-AR-A4-file-locking
  - R02-AR-A5-failure-recovery
  - R02-AR-A8-disaster-recovery
  - R02-AT-A6-determinism
  - R02-AT-A7-classical-principles
  - R01-WA-A3-sot-persistence
saas_flag: false
unresolved:
  - "SR-P1 Per-symbol FSM (idle→watching→entered→exit) 도입 ROI"
  - "SR-P2 Guard DSL 표준 (AST whitelist vs YAML 구조화)"
  - "SR-P3 FSM visualization 자동 생성 (Mermaid)"
  - "SR-P4 Per-task FSM granularity"
  - "SR-P5 State machine 라이브러리 (transitions vs python-statemachine vs 자체 구현)"
  - "SR-P6 CRDT 기반 다중 writer (KOR+US orchestrator 분리)"
  - "SR-P7 Backup strategy interplay (VACUUM INTO + rsync + sops + age)"
  - "SR-P8 OneDrive 위험 자동 검출 hook"
  - "SR-P9 FSM mid-flight migration"
  - "SR-P10 Action 함수 격리 idempotency"
  - "SR-P11 validate_fsm.py hook integration"
  - "SR-P12 결정성 vs LLM 비결정성 (효과 idempotency)"
notes: |
  Raw verbatim preservation. SR은 5 teammate 중 마지막 완료. output_tokens 68K.
  핵심 발견: Control plane = FSM (5.2) + Data plane = File (5.1) 직교 조합.
  AgenticWorkflow `_context_lib.py` + restore_context.py + PreCompact hook 90%+ 재사용.
---

I now have enough grounding from the digests, the existing AgenticWorkflow context-preservation system, and the existing single-file SOT policy. Let me produce the final structured report.

# Round-03 / SR — State & Recovery Coder

> Scope: persist workflow state + recover from failures in a LOCAL-ONLY Claude
> Code agentic stock workflow (KOSPI/KOSDAQ + US). Two branches: file-based vs
> structured FSM. Grounded in R02-AR-A2/A4/A5/A8, R02-PI-A2/A7, R02-AT-A4/A6/A7,
> R01-WA-A3, AgenticWorkflow's existing `_context_lib.py` / context-snapshots /
> Knowledge Archive / single-writer SOT policy.

---

## Branch 5.1 — File-Based State

### 관점

**Thesis**: 모든 워크플로우 상태를 **사람이 읽을 수 있는 JSON/YAML 파일**로
디스크에 직접 영속화한다. SOT는 단일 파일 (`state.yaml`)이며, 쓰기는
오케스트레이터(또는 그에 상응하는 단일 entry point)만이 수행한다. 서브에이전트는
SOT를 읽기 전용으로 접근하고, 결과는 별도의 per-task result 파일에 산출한다.
오케스트레이터가 이를 fold-back하여 SOT를 갱신한다.

이 브랜치는 AgenticWorkflow가 이미 채택한 패턴(`_context_lib.py`의 `SOT_FILENAMES`
+ atomic write + 읽기 전용 hook 접근 + Knowledge Archive)을 그대로 **트레이딩
워크플로우 도메인으로 확장**한다.

**핵심 가치 명제**:
1. **투명성 / debuggability**: `cat state.yaml` 한 줄로 전체 상태 확인. LLM이
   직접 읽을 수 있어 디버깅 prompt가 단순.
2. **저비용**: 라이브러리 의존성 최소 (`pyyaml`, `filelock`, `pathlib` 정도).
3. **AgenticWorkflow DNA 유전**: SOT 단일 파일 + 단일 writer 정책이 부모 시스템과
   동일.
4. **재해 복구 친화**: rsync/robocopy로 단순 복제 가능 (R02-AR-A8: `.state.yaml`
   + `outputs/` 디렉토리만 복사하면 RPO 5분/RTO 30분 달성 가능).

**핵심 한계**:
- 상태 전이 규칙이 **코드에 흩어진다**. "이미 ORDERED인데 다시 SCREENED로 가도
  되나?" 같은 invariant가 명시적으로 표현되지 않음.
- LLM이 SOT를 직접 편집하면 schema drift 발생 가능 (절대 기준 2 위반 위험).
  → orchestrator 단일 writer 정책으로 보완.
- 빈번한 update (예: 1초마다 호가 캐싱)에는 큰 파일 매번 rewrite가 비효율
  (R02-AR-A4 한계). → 시계열은 별도 Parquet/SQLite로 분리 (R01-WA-A3 Branch B).

---

### 상태 스키마 설계 (JSON/YAML 예시)

#### 3-매체 분리 (R01-WA-A3 합치)

| 매체 | 용도 | 갱신 빈도 |
|---|---|---|
| `state.yaml` (단일 SOT) | 의사결정 상태, 단계 포인터, 포지션 요약, 리스크 예산 | 단계 전환 시 (분~시간 단위) |
| `outputs/step-<N>-<name>.json` | 각 단계 결과 산출물 (universe, screened tickers, signals, risk-checked orders, ...) | 단계 완료 시 한 번 |
| `checkpoints/<timestamp>-<phase>.yaml` | 단계 전환 직후 SOT 전체 스냅샷 (롤백용) | 단계 전환 직후 |
| `journal/orders-YYYY-MM-DD.jsonl` | append-only 주문/체결 이벤트 로그 | 주문/체결마다 |
| `tick-cache/<symbol>-YYYY-MM-DD.parquet` | 호가/체결 시계열 (heavy data) | 분/초 단위 |

> **원칙 (절대 기준 2 합치)**: SOT(`state.yaml`)는 **인덱스/포인터** 역할만 한다.
> 무거운 데이터는 외부 파일로 분리하고 SOT는 경로만 보관. SOT 파일 크기는
> 100KB 미만 유지 (현재 AgenticWorkflow `MAX_SNAPSHOT_CHARS=100_000` 정신 계승).

#### `state.yaml` 예시 — 한국+미국 일일 워크플로우

```yaml
# state.yaml — Single Source of Truth (SOT)
# Writer: orchestrator only. Readers: any subagent.
# Lock: filelock advisory. Atomic write via tmp + os.replace.

schema_version: "1.0.0"
workflow_id: "daily-2026-05-19-kor-us"
run_id: "01HZ8Q3J5X9W7K4N2M1V8Y6T5R"   # ULID (sortable, monotonic)
created_at: "2026-05-19T08:30:00+09:00"
updated_at: "2026-05-19T09:42:18+09:00"

# ─────────────────────────────────────────────────────────────────────
# Phase pointer — orchestrator advances this after each step
# ─────────────────────────────────────────────────────────────────────
current_phase: "signal_generated"          # see "phases" list below
phase_history:                              # append-only audit trail
  - {phase: "init",              entered_at: "2026-05-19T08:30:00+09:00", exited_at: "2026-05-19T08:30:12+09:00"}
  - {phase: "universe_loaded",   entered_at: "2026-05-19T08:30:12+09:00", exited_at: "2026-05-19T08:32:45+09:00"}
  - {phase: "screened",          entered_at: "2026-05-19T08:32:45+09:00", exited_at: "2026-05-19T09:01:30+09:00"}
  - {phase: "signal_generated",  entered_at: "2026-05-19T09:01:30+09:00", exited_at: null}

# ─────────────────────────────────────────────────────────────────────
# Per-task pointer table — orchestrator looks here when resuming
# ─────────────────────────────────────────────────────────────────────
tasks:
  - id: "T01-universe-kor"
    phase: "universe_loaded"
    market: "KOR"
    status: "succeeded"                     # pending | running | succeeded | failed | dead
    retries: 0
    max_retries: 3
    idempotency_key: "univ:kor:2026-05-19"  # deterministic, replay-safe
    started_at: "2026-05-19T08:30:12+09:00"
    finished_at: "2026-05-19T08:31:20+09:00"
    output_ref: "outputs/step-1-universe-kor.json"
    output_sha256: "9a3b...c41f"            # integrity check
    error: null

  - id: "T02-universe-us"
    phase: "universe_loaded"
    market: "US"
    status: "succeeded"
    retries: 1                              # retried once after FMP timeout
    max_retries: 3
    idempotency_key: "univ:us:2026-05-19"
    output_ref: "outputs/step-1-universe-us.json"
    output_sha256: "7d2e...88ab"
    error: null

  - id: "T03-screener-kor"
    phase: "screened"
    depends_on: ["T01-universe-kor"]
    status: "succeeded"
    output_ref: "outputs/step-2-screened-kor.json"
    output_sha256: "1f9c...22ee"

  - id: "T04-screener-us"
    phase: "screened"
    depends_on: ["T02-universe-us"]
    status: "succeeded"
    output_ref: "outputs/step-2-screened-us.json"
    output_sha256: "4b8a...d5f0"

  - id: "T05-signal-kor"
    phase: "signal_generated"
    depends_on: ["T03-screener-kor"]
    status: "succeeded"
    output_ref: "outputs/step-3-signal-kor.json"

  - id: "T06-signal-us"
    phase: "signal_generated"
    depends_on: ["T04-screener-us"]
    status: "failed"                        # ← current failure
    retries: 2
    max_retries: 3
    last_attempt_at: "2026-05-19T09:42:00+09:00"
    error:
      type: "api_timeout"
      message: "FMP /historical-price-full timeout after 30s"
      stack_ref: "logs/T06-attempt-3.log"
      classified_as: "connection"           # AgenticWorkflow error_taxonomy
      retry_after: "2026-05-19T09:47:00+09:00"  # exponential backoff

# ─────────────────────────────────────────────────────────────────────
# Portfolio state — read by risk checker, write by order-fill handler
# ─────────────────────────────────────────────────────────────────────
portfolio:
  cash_krw: 12_450_000
  cash_usd: 8_200.00
  positions:
    - symbol: "005930.KS"     # Samsung Electronics
      qty: 50
      avg_cost: 71200
      market: "KOR"
      opened_at: "2026-05-12T09:01:00+09:00"
    - symbol: "AAPL"
      qty: 12
      avg_cost: 185.40
      market: "US"
      opened_at: "2026-05-15T22:35:00+09:00"
  risk_budget:
    daily_loss_limit_krw: -500_000
    daily_loss_used_krw: -85_000
    max_position_pct: 0.10
    kill_switch_active: false

# ─────────────────────────────────────────────────────────────────────
# Kill-switch / panic-stop (R02-AR-A5 매 iteration 확인)
# ─────────────────────────────────────────────────────────────────────
control:
  kill_switch_path: ".control/KILL"         # file existence = stop
  pause_until: null                          # ISO-8601 timestamp or null
  manual_review_required: false

# ─────────────────────────────────────────────────────────────────────
# Last checkpoint pointer
# ─────────────────────────────────────────────────────────────────────
checkpoint:
  latest: "checkpoints/2026-05-19T09-01-30-screened.yaml"
  rpo_target_minutes: 5
  rto_target_minutes: 30

# ─────────────────────────────────────────────────────────────────────
# Auxiliary refs
# ─────────────────────────────────────────────────────────────────────
auxiliary:
  glossary: "translations/glossary.yaml"
  order_journal: "journal/orders-2026-05-19.jsonl"
  decision_log: "autopilot-logs/decisions-2026-05-19.jsonl"
```

#### Per-task result 파일 예시 — `outputs/step-2-screened-kor.json`

```json
{
  "schema": "screener-result/v1",
  "task_id": "T03-screener-kor",
  "idempotency_key": "screen:kor:2026-05-19",
  "produced_at": "2026-05-19T09:01:30+09:00",
  "input_ref": "outputs/step-1-universe-kor.json",
  "input_sha256": "9a3b...c41f",
  "tool_versions": {
    "screener_skill": "vcp-screener@1.4.2",
    "data_source": "FDR@0.9.97"
  },
  "criteria": {
    "min_market_cap_krw": 100_000_000_000,
    "min_avg_volume": 100_000,
    "rs_rating_min": 70
  },
  "results": [
    {"symbol": "005930.KS", "name": "삼성전자", "rs": 82, "vol_ratio": 1.4},
    {"symbol": "035420.KS", "name": "NAVER",   "rs": 78, "vol_ratio": 1.1},
    {"symbol": "247540.KQ", "name": "에코프로비엠", "rs": 91, "vol_ratio": 2.2}
  ],
  "row_count": 3,
  "duration_seconds": 1745
}
```

> **불변량**: per-task result 파일은 **immutable** (append-only 디렉토리). 같은
> idempotency_key 재실행 시 결과가 동일해야 한다 (R02-AT-A6 idempotency).

#### Checkpoint 파일 예시 — `checkpoints/2026-05-19T09-01-30-screened.yaml`

```yaml
# Snapshot of state.yaml at phase transition
# Purpose: rollback target if subsequent phase corrupts SOT.
# Trigger: orchestrator just before transitioning OUT of "screened"

snapshot_of: "state.yaml"
captured_at: "2026-05-19T09:01:30+09:00"
phase_at_capture: "screened"
state_sha256: "5e4d...77a1"   # hash of state.yaml at this instant
state_size_bytes: 4823
rationale: "phase transition: screened → signal_generated"
# inline copy of state.yaml content at that instant
inline_state:
  schema_version: "1.0.0"
  workflow_id: "daily-2026-05-19-kor-us"
  current_phase: "screened"
  # ... (full state.yaml content)
```

#### Journal 예시 — `journal/orders-2026-05-19.jsonl`

```
{"ts":"2026-05-19T13:01:05+09:00","ev":"order.submit","oid":"O-01HZ8...","sym":"005930.KS","side":"BUY","qty":10,"px":71500,"key":"ord:01HZ8...","src":"orchestrator","attempt":1}
{"ts":"2026-05-19T13:01:06+09:00","ev":"order.ack","oid":"O-01HZ8...","broker_id":"KIS-99812","key":"ord:01HZ8..."}
{"ts":"2026-05-19T13:01:14+09:00","ev":"order.fill","oid":"O-01HZ8...","qty":10,"px":71500,"slippage":0.0}
{"ts":"2026-05-19T13:01:14+09:00","ev":"portfolio.update","sym":"005930.KS","delta_qty":+10,"delta_cash_krw":-715000}
```

JSONL append-only는 R02-AT-A7 Event Sourcing 원칙 적용 (CQRS read model =
`state.yaml.portfolio`).

---

### 에이전트 간 상태 전달

#### Orchestrator → Subagent

오케스트레이터는 Claude Code의 Subagent를 spawn할 때 **다음 정보만** 명시적으로
전달한다 (R02-PI-A2: subagent는 부모 history 미상속):

1. **읽기 대상 파일 경로** (절대 경로): `state.yaml`, 의존 산출물 (`outputs/step-1-*.json`)
2. **쓰기 대상 파일 경로**: `outputs/step-N-<name>.json` (해당 subagent 전용)
3. **task_id, idempotency_key**: 결과 파일 메타데이터에 기록
4. **검증 schema 경로**: `schemas/screener-result-v1.json` (출력 검증용)

```markdown
# Subagent 호출 예시 prompt (orchestrator → screener subagent)

You are the Korean stock screener subagent.

Read inputs:
- SOT (read-only): /work/state.yaml — confirm current_phase == "universe_loaded"
                                       and your task_id is "T03-screener-kor"
- Universe data: /work/outputs/step-1-universe-kor.json

Task: Apply VCP screening criteria from SOT.tasks[T03-screener-kor].criteria
      (defaults already documented).

Write output (and ONLY this file):
- /work/outputs/step-2-screened-kor.json (schema: screener-result/v1)

Constraints:
- Output must conform to /work/schemas/screener-result-v1.json
- Include idempotency_key: "screen:kor:2026-05-19" in the result
- Do NOT modify state.yaml or any file outside outputs/.
- On error, exit with non-zero and write /work/outputs/step-2-screened-kor.error.json
```

이 패턴은 AgenticWorkflow의 **single-writer SOT 정책**을 부분 재사용한다:
- Subagent는 **자신의 출력 파일만** 쓸 수 있고 SOT는 절대 안 만진다.
- 결과 반영 (`state.yaml` 업데이트)은 오케스트레이터의 책임.

#### Subagent → Orchestrator (결과 회신)

R02-PI-A2 사실: "subagent는 summary만 회신, parent history 미공유."
→ 자연어 summary는 신뢰 불가. **fold-back은 파일 기반으로** 한다.

```python
# 오케스트레이터의 fold-back 의사 코드
def fold_back_subagent_result(task_id: str) -> None:
    task = sot.tasks.find(task_id)
    output_path = task.output_ref  # 사전 약속된 경로
    error_path = output_path.replace(".json", ".error.json")

    if Path(error_path).exists():
        # 실패 처리
        err = json.loads(Path(error_path).read_text())
        sot_update_task(task_id, status="failed", error=err,
                        retries=task.retries + 1)
        return

    if not Path(output_path).exists():
        # subagent가 산출물을 안 만들었음 — 가장 흔한 실패 mode
        sot_update_task(task_id, status="failed",
                        error={"type": "missing_output",
                               "message": f"{output_path} not found"})
        return

    # Schema validation (P1 — 코드로 검증, LLM 회신 신뢰 X)
    data = json.loads(Path(output_path).read_text())
    schema = json.loads(Path("schemas/screener-result-v1.json").read_text())
    jsonschema.validate(data, schema)  # raises on mismatch

    # SHA256 integrity hash
    output_sha = sha256_file(output_path)

    # Idempotency check — same key produced different result? FAIL HARD
    expected_key = task.idempotency_key
    if data["idempotency_key"] != expected_key:
        raise StateCorruption(f"idempotency key mismatch: {data['idempotency_key']} vs {expected_key}")

    # Success: write to SOT (single-writer enforced by file lock)
    with filelock.FileLock("state.yaml.lock", timeout=30):
        sot_update_task(task_id,
                        status="succeeded",
                        output_sha256=output_sha,
                        finished_at=now_iso())
```

#### Agent-Swarm / Teammate 공유 상태 접근 (단일 writer 강제)

R02-PI-A2: Teammate는 별도 Claude Code 인스턴스, **별도 프로세스**. 따라서 OS
레벨 file lock이 필요하다.

```python
# 어떤 에이전트든 SOT 쓰기는 이 함수를 통해야 함
def sot_atomic_update(mutate_fn) -> None:
    """
    Single-writer SOT mutation.
    - filelock: cross-process, advisory (filelock package, R02-AR-A4 [LOCAL-OK])
    - Windows에서 mandatory 필요 시 portalocker 권장
    - atomic write: tmp + fsync + os.replace (POSIX rename atomic, Win MoveFileEx)
    """
    lock_path = "state.yaml.lock"
    with filelock.FileLock(lock_path, timeout=30):
        # 1) Read current
        current = yaml.safe_load(Path("state.yaml").read_text())
        # 2) Validate schema BEFORE mutation
        validate_sot_schema(current)
        # 3) Mutate (caller-supplied)
        mutated = mutate_fn(current)
        mutated["updated_at"] = now_iso()
        # 4) Validate schema AFTER mutation (invariants hold)
        validate_sot_schema(mutated)
        # 5) Atomic write
        tmp = Path("state.yaml.tmp." + str(os.getpid()))
        tmp.write_text(yaml.safe_dump(mutated, sort_keys=False, allow_unicode=True))
        os.fsync(tmp.open("rb").fileno())  # ensure data on disk
        tmp.replace("state.yaml")            # atomic rename
        # 6) Trigger checkpoint if phase changed
        if mutated["current_phase"] != current["current_phase"]:
            write_checkpoint(mutated)
```

**핵심 정책**:
- Subagent 코드는 이 함수를 **호출하지 않는다**. 오직 orchestrator + 명시적
  fold-back 단계만 호출.
- Teammate가 SOT 쓰기를 시도하면 → lock 경합 발생. timeout=30s 후 fail-loud.
- AgenticWorkflow와 동일: hook 스크립트는 SOT를 **읽기 전용**으로만 접근
  (`_context_lib.py` 주석 명시).

---

### 에러 복구 구현 (의사 코드)

#### 시나리오 1: 세션 만료 → checkpoint에서 resume

R02-PI-A7 시사: 150K threshold auto-compaction에서 detailed instructions가 손실
가능. `/clear` 또는 PreCompact 시 SOT/checkpoint가 외부 디스크에 있기 때문에
새 세션이 그대로 읽어들이면 된다.

```python
def resume_from_disk(workflow_id: str) -> WorkflowContext:
    """
    SessionStart hook 또는 새 세션 첫 행동에서 호출.
    AgenticWorkflow의 restore_context.py 패턴 차용.
    """
    sot = yaml.safe_load(Path("state.yaml").read_text())

    # 1) Integrity check
    validate_sot_schema(sot)
    if sot["workflow_id"] != workflow_id:
        # 다른 워크플로우의 SOT — 새로 시작하지 말고 fail-loud
        raise StateMismatch(f"SOT belongs to {sot['workflow_id']}, expected {workflow_id}")

    # 2) Resume point = last "succeeded" task + 1
    pending = [t for t in sot["tasks"] if t["status"] in ("pending", "running", "failed")]
    if not pending:
        return WorkflowContext(phase="complete", next_action=None)

    # 3) "running" 상태는 비정상 (이전 세션이 중간에 죽음)
    #    → "failed"로 강등 + 재시도 큐에 넣음
    for t in pending:
        if t["status"] == "running":
            t["status"] = "failed"
            t["error"] = {"type": "session_died",
                          "message": "previous session terminated mid-execution",
                          "classified_as": "timeout"}
            t["retries"] = t.get("retries", 0)  # do NOT increment — was incomplete

    # 4) Save (atomic) the demoted state
    sot_atomic_update(lambda _: sot)

    # 5) Return next action
    next_task = next((t for t in pending if can_run(t, sot)), None)
    return WorkflowContext(phase=sot["current_phase"], next_action=next_task)


def can_run(task, sot) -> bool:
    """모든 depends_on이 succeeded 인가?"""
    for dep_id in task.get("depends_on", []):
        dep = next((t for t in sot["tasks"] if t["id"] == dep_id), None)
        if not dep or dep["status"] != "succeeded":
            return False
    return True
```

#### 시나리오 2: 컨텍스트 예산 고갈 → 필요한 것만 로드

R02-PI-A7: 1M context도 ~150K에서 compact. R02-AT-A4: "정형 데이터는 SQL/파일,
in-context는 working만." → **상태 파일이 외부에 있다 = LLM 컨텍스트에 다 넣을
필요 없다.**

```python
def load_context_for_phase(phase: str, sot: dict) -> dict:
    """
    현재 phase에 필요한 정보만 LLM 컨텍스트에 주입.
    Rest는 disk에 남겨두고 도구로 lazy fetch.
    """
    base = {
        "workflow_id": sot["workflow_id"],
        "current_phase": sot["current_phase"],
        "run_id": sot["run_id"],
    }
    if phase == "signal_generated":
        # Signal 단계는 screener 결과만 필요. 호가 시계열은 필요 X.
        screened_paths = [t["output_ref"] for t in sot["tasks"]
                          if t["phase"] == "screened" and t["status"] == "succeeded"]
        base["screened_refs"] = screened_paths
        # 실제 데이터는 LLM이 Read tool로 lazy load
    elif phase == "risk_checked":
        # 리스크 단계는 portfolio + signal 결과만
        base["portfolio"] = sot["portfolio"]
        base["signal_refs"] = [t["output_ref"] for t in sot["tasks"]
                                if t["phase"] == "signal_generated" and t["status"] == "succeeded"]
    elif phase == "ordered":
        base["risk_budget"] = sot["portfolio"]["risk_budget"]
        base["pending_orders_ref"] = "outputs/step-4-risk-checked.json"
    return base
```

#### 시나리오 3: 재시도 (idempotency + retry budget)

R02-AR-A5: tenacity + full jitter + budget. R02-AT-A6: idempotency key 필수.
R02-AR-A5 사실: **KIS API는 idempotency key 미지원** → 클라이언트 측 dedup 필요.

```python
import random, time

def dispatch_with_retry(task_id: str, sot: dict) -> None:
    """
    실패한 task를 같은 idempotency_key로 재실행.
    분석/스크리닝은 안전 (read-only). 주문은 broker dedup 별도.
    """
    task = next(t for t in sot["tasks"] if t["id"] == task_id)

    # Retry budget 체크
    if task["retries"] >= task["max_retries"]:
        sot_atomic_update(lambda s: _mark_dead(s, task_id))
        write_to_dlq(task)  # dead-letter queue (R02-AR-A5)
        notify_human("DLQ", task)
        return

    # Backoff (full jitter, AWS)
    base_seconds = 2
    attempt = task["retries"]
    sleep_s = random.uniform(0, base_seconds * (2 ** attempt))  # full jitter
    time.sleep(sleep_s)

    # Kill-switch 체크 (R02-AR-A5: 매 iteration 시작 시)
    if check_kill_switch(sot):
        sot_atomic_update(lambda s: _pause(s, reason="kill-switch tripped"))
        return

    # Re-dispatch with SAME idempotency key
    # → analytic tasks: 결과 동일해야 함 (verify via sha256)
    # → order tasks: KIS dedup layer가 같은 client_order_id로 중복 차단
    sot_atomic_update(lambda s: _mark_running(s, task_id))
    try:
        result_path = run_task(task, idem_key=task["idempotency_key"])
        validate_result(result_path)
        sot_atomic_update(lambda s: _mark_succeeded(s, task_id, result_path))
    except Exception as e:
        sot_atomic_update(lambda s: _record_failure(s, task_id, e))


def _mark_dead(sot, task_id):
    t = next(t for t in sot["tasks"] if t["id"] == task_id)
    t["status"] = "dead"
    return sot


def write_to_dlq(task: dict) -> None:
    """append-only DLQ JSONL (R02-AR-A5)."""
    Path("dlq/dead-letters.jsonl").parent.mkdir(exist_ok=True)
    with open("dlq/dead-letters.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "ts": now_iso(),
            "task_id": task["id"],
            "idempotency_key": task["idempotency_key"],
            "last_error": task["error"],
            "retries": task["retries"],
        }, ensure_ascii=False) + "\n")
```

#### KIS 주문 dedup layer (R02-AR-A5 핵심)

R02-AR-A5 / R02-AT-A6: **KIS API는 표준 idempotency key 미지원**. 클라이언트
측 SQLite 5초 dedup 윈도우 필수.

```python
import sqlite3, hashlib

def submit_order_with_dedup(order: dict) -> dict:
    """
    1) Generate client_order_id from deterministic hash (replay-safe)
    2) Check SQLite dedup table within 5s window
    3) If duplicate → return cached response
    4) Else → submit to KIS + write dedup row before broker call
    """
    # Deterministic key: same (workflow_id, task_id, attempt) → same key
    key = hashlib.sha256(
        f"{order['workflow_id']}|{order['task_id']}|{order['attempt']}".encode()
    ).hexdigest()[:16]

    conn = sqlite3.connect("dedup.sqlite")
    conn.execute("PRAGMA journal_mode=WAL")  # R02-AR-A4: WAL = ACID + concurrency
    conn.execute("""
        CREATE TABLE IF NOT EXISTS order_dedup (
            key TEXT PRIMARY KEY,
            submitted_at TEXT,
            response_json TEXT
        )
    """)

    # Check dedup window
    cur = conn.execute(
        "SELECT response_json FROM order_dedup WHERE key=? AND "
        "julianday('now') - julianday(submitted_at) < (5.0/86400.0)",
        (key,))
    row = cur.fetchone()
    if row:
        return json.loads(row[0])  # already-sent response

    # Write dedup row FIRST (idempotency invariant: at-least-once safe)
    conn.execute("INSERT INTO order_dedup VALUES (?, ?, NULL)",
                 (key, now_iso()))
    conn.commit()

    # Broker call
    response = kis_submit(order, client_order_id=key)
    conn.execute("UPDATE order_dedup SET response_json=? WHERE key=?",
                 (json.dumps(response), key))
    conn.commit()
    return response
```

> **반증**: dedup row 작성 ↔ broker call 사이에 프로세스 죽으면? → 다음 resume
> 시 같은 key로 재시도 → dedup row 존재 → cached(but NULL) response 반환 →
> 코드가 NULL을 빈 성공으로 오해할 위험. **방어**: NULL response_json은 "in
> flight, status unknown" 으로 분류 → 인간 검토.

---

### 구현 복잡도 분석

| 항목 | 비용 추정 |
|---|---|
| 코드 분량 | `state_lib.py` ~300줄 (read/validate/write/lock), `orchestrator.py` ~400줄, schemas/*.json ~5개 |
| 의존성 | `pyyaml` + `filelock` (or `portalocker`) + `jsonschema` + `sqlite3`(stdlib) — 모두 [LOCAL-OK] |
| 디버깅 도구 | `state.yaml`을 그냥 `cat` 또는 텍스트 에디터로 열기. JSON Schema는 IDE auto-complete. AgenticWorkflow의 `query_workflow.py` 같은 관측 스크립트 1개 추가 |
| 동시성 부담 | filelock cross-platform 표준 패턴, 학습 곡선 낮음. SOT 쓰기 빈도가 낮으므로 (단계 전환마다) lock 경합 적음 |
| 테스트 | atomic_write·schema_validate·idempotency·resume 단위 테스트 ~40개 |
| 운영 부담 | 매일 SOT/checkpoints/outputs를 robocopy /MON로 NAS 미러링 (R02-AR-A8 RPO 5m) |

**총합**: 1~2주 인시. **새 의존성 거의 없음** (AgenticWorkflow 기존 인프라 90% 재사용).

---

### 강점 / 한계 / 반증 사례

**강점**:
1. **투명성 1순위**: 디버깅 시 `state.yaml` 한 파일이면 충분. LLM도 그대로 읽음.
2. **AgenticWorkflow DNA 호환**: 단일 SOT + 단일 writer + atomic write 패턴
   동일. 기존 hook (`update_work_log.py`, `restore_context.py`)에 트레이딩
   도메인을 얹는다.
3. **재해 복구 단순**: `state.yaml` + `outputs/` + `checkpoints/` 디렉토리
   robocopy 만으로 RPO 5분 (R02-AR-A8).
4. **schema 진화 부담 적음**: YAML는 backward-compatible 필드 추가 자유로움.
5. **R02-AT-A4 합치**: 정형(SQL/파일) + working(in-ctx) 분리. 정량 데이터는
   외부 파일로, LLM 컨텍스트엔 포인터만.

**한계**:
1. **invariant가 코드에 흩어짐**: "ORDERED 상태에서 SCREENED로 절대 가지 마라"
   같은 규칙이 명시적이지 않다. 잘못된 phase 전이를 막는 게 review 의존.
2. **race condition 위험**: filelock advisory only (R02-AR-A4 한계). Teammate
   (R02-PI-A2)가 별도 프로세스라면 lock을 무시하는 코드 작성 가능. → policy
   강제 + audit.
3. **큰 파일 매번 rewrite**: 시계열을 SOT에 넣으면 비효율 (R02-AR-A4). 분리
   필수.
4. **schema drift**: LLM이 직접 SOT를 편집하면 의도치 않은 필드 추가/삭제.
   → orchestrator만 쓴다는 정책 강제.
5. **OneDrive sync 폴더 위험** (R02-AR-A2 / A4): SOT를 클라우드 sync 폴더에
   두면 lock 무시 + -wal 미동기화 가능. **로컬 disk 강제**.

**반증 사례**:
- **장중 1초마다 호가 캐싱을 SOT에 넣음** → 분당 60회 rewrite, IO 부하 + lock
  경합. → 별도 Parquet/SQLite로 분리해야 살아남음.
- **세션 죽음 → "running" 그대로 남음**: resume 시 자동으로 "failed"로 강등
  안 하면 영원히 stuck. (위 `resume_from_disk` 의사 코드에서 명시적 처리.)
- **두 orchestrator가 동시 동작 (예: cron + 수동 실행)**: 두 프로세스가 같은
  state.yaml 쓰면 → filelock 30s timeout 후 두 번째가 실패. **단일 entry-point
  enforced** by PID lock (R02-AR-A2).
- **OneDrive 동기화 폴더 SOT**: -wal 누락 + partial sync = 트랜잭션 손실
  (R02-AR-A4 반증).
- **schema_version 무관심**: v1 → v1.1 마이그레이션 누락 시 old code가 new SOT
  를 읽다 KeyError. → 모든 read에 schema_version assertion.

---

### LOCAL 태그 매핑

| 도구/의존성 | 태그 | 비고 |
|---|---|---|
| `pyyaml` | [LOCAL-OK] | stdlib 외부 라이브러리, 순수 로컬 |
| `filelock` (tox-dev) | [LOCAL-OK] | cross-platform, advisory only (R02-AR-A4) |
| `portalocker` (BoboTiG) | [LOCAL-OK] | Windows mandatory lock 필요 시 권장 (R02-AR-A4) |
| `jsonschema` | [LOCAL-OK] | 순수 Python |
| `sqlite3` (stdlib) | [LOCAL-OK] | Python 표준 라이브러리, dedup table용 |
| SQLite WAL | [LOCAL-OK] | 호가 시계열·dedup·journal에 권장 (R02-AR-A4) |
| `os.replace` atomic rename | [LOCAL-OK] | POSIX 표준, Windows MoveFileEx 매핑 (R02-AR-A4) |
| `robocopy /MON` (Windows) NAS 미러링 | [LOCAL-OK] | 외장 SSD/NAS = offsite (R02-AR-A8) |
| `rsync` (macOS/Linux) | [LOCAL-OK] | 동등 |
| `sops + age` 시크릿 백업 | [LOCAL-OK] | 시크릿 export, YubiKey 2부 (R02-AR-A8) |
| Cloud sync (OneDrive/iCloud) for SOT | [LOCAL-BLOCKED] | lock 무시 + -wal 미동기화 = 데이터 손상 (R02-AR-A2/A4 반증) |

---

## Branch 5.2 — Structured State Machine

### 관점

**Thesis**: 워크플로우의 상태와 전이를 **명시적인 FSM (Finite State Machine,
Mealy 1955 / Harel Statecharts 1987 — R02-AT-A7)**으로 선언적으로 정의한다.
모든 phase 변경은 FSM의 transition 함수를 통과해야 하며, 금지된 전이는
구조적으로 차단된다. 상태 데이터는 여전히 디스크에 (file-based로) 저장될 수
있으나, **무엇이 가능한 다음 상태인가**를 코드/설정이 명시적으로 표현한다.

이 브랜치는 **R02-AT-A7 §5 PRD 함의**를 정면으로 채택한다:
> "트레이딩 시스템의 데이터·주문·상태 layer는 이 5 패턴이 절대 우선."
> "종목 상태 FSM, 모든 외부 API circuit breaker, SOT는 event sourcing."

**핵심 가치 명제**:
1. **invariant 강제**: 잘못된 phase 전이는 컴파일/런타임에서 즉시 실패.
2. **예측 가능성**: "지금 ORDERED 상태에서 다음으로 갈 수 있는 상태는?"가
   FSM 다이어그램 한 장으로 답해진다.
3. **부분 실패 처리 형식화**: Saga compensation (R02-AT-A6 / R02-AR-A5)을
   FSM의 보상 전이로 표현 가능.
4. **R02-AT-A7 5 패턴 정합**: Event Sourcing(append-only) + FSM(상태 전이) +
   Circuit Breaker(외부 의존) + Hexagonal(broker/LLM port) + Unix(JSON 강제).

**핵심 한계**:
- **over-engineering 위험**: 단순 linear workflow에 FSM은 무거움 (R02-AT-A7
  Event Sourcing 한계와 동일 — "작은 시스템에 over-engineering").
- **LLM이 FSM을 무시할 수 있음** (R02-AT-A7 한계): "LLM이 FSM 상태 무시·창의적
  행동" → 코드 layer 강제 필수.
- 라이브러리 선택 부담: Python의 `transitions`, `python-statemachine` 등 추가
  의존성.

---

### 상태 스키마 설계 (JSON/YAML 예시)

#### FSM 선언 — `transitions.yaml`

워크플로우의 모든 phase, 전이, guard, compensating action을 **선언적**으로
정의한다. 코드와 분리되어 review/audit가 쉽다.

```yaml
# transitions.yaml — FSM definition for daily KOR+US workflow
# Loaded by orchestrator at startup. Validated against transitions-schema.json.

schema_version: "1.0.0"
workflow_kind: "daily-kor-us"

# ────────────────────────────────────────────────────────────────
# State definitions
# ────────────────────────────────────────────────────────────────
states:
  - name: INIT
    description: "Workflow created, nothing executed yet."
    is_initial: true

  - name: UNIVERSE_LOADED
    description: "Daily universe fetched for KOR + US markets."
    requires_outputs: ["outputs/step-1-universe-kor.json",
                        "outputs/step-1-universe-us.json"]

  - name: SCREENED
    description: "VCP/dividend/CANSLIM screeners applied."
    requires_outputs: ["outputs/step-2-screened-kor.json",
                        "outputs/step-2-screened-us.json"]

  - name: SIGNAL_GENERATED
    description: "Buy/sell/hold signals derived from screened set."
    requires_outputs: ["outputs/step-3-signal-kor.json",
                        "outputs/step-3-signal-us.json"]

  - name: RISK_CHECKED
    description: "Position sizing + portfolio heat + sector concentration."
    requires_outputs: ["outputs/step-4-risk-checked.json"]
    guards:
      - "portfolio.risk_budget.kill_switch_active == false"
      - "portfolio.risk_budget.daily_loss_used_krw > portfolio.risk_budget.daily_loss_limit_krw"

  - name: ORDERED
    description: "Orders submitted to brokers."
    requires_outputs: ["journal/orders-YYYY-MM-DD.jsonl"]

  - name: JOURNALED
    description: "Fills posted, decision log written, postmortem queued."
    is_terminal: true

  - name: HALTED
    description: "Kill-switch tripped or hard failure. Human review required."
    is_error: true

  - name: COMPENSATING
    description: "Saga rollback in progress (e.g., cancel pending order)."
    is_error: false   # not a failure — explicit rollback path

# ────────────────────────────────────────────────────────────────
# Transition definitions
# ────────────────────────────────────────────────────────────────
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

  - id: T03
    from: SCREENED
    to: SIGNAL_GENERATED
    trigger: "generate_signals"
    guards:
      - "all_outputs_exist(['outputs/step-2-screened-kor.json',
                            'outputs/step-2-screened-us.json'])"
    action: "dispatch_signal_subagents"

  - id: T04
    from: SIGNAL_GENERATED
    to: RISK_CHECKED
    trigger: "risk_check"
    guards:
      - "all_outputs_exist(['outputs/step-3-signal-kor.json',
                            'outputs/step-3-signal-us.json'])"
      - "kill_switch_active == false"
    action: "run_risk_check"

  - id: T05
    from: RISK_CHECKED
    to: ORDERED
    trigger: "submit_orders"
    guards:
      - "outputs.step-4-risk-checked.json.approved == true"
      - "circuit_breaker('kis').state != 'open'"
      - "circuit_breaker('alpaca').state != 'open'"
      - "manual_review_required == false"
    action: "submit_orders_with_dedup"
    rate_limit: "max 1 per 60 seconds"

  - id: T06
    from: ORDERED
    to: JOURNALED
    trigger: "journal_fills"
    guards:
      - "all_orders_acked_or_timed_out()"
    action: "write_decision_log"

  # ── Compensation / rollback transitions ──
  - id: T07
    from: ORDERED
    to: COMPENSATING
    trigger: "cancel_orders"
    guards:
      - "some_order_failed() or kill_switch_tripped()"
    action: "submit_cancel_for_each_pending"

  - id: T08
    from: COMPENSATING
    to: HALTED
    trigger: "compensation_complete"
    guards:
      - "all_cancels_acked_or_filled()"
    action: "alert_human"

  # ── Kill-switch transitions (any state → HALTED) ──
  - id: T09
    from: "*"
    to: HALTED
    trigger: "kill_switch"
    guards:
      - "kill_switch_active == true"
    action: "stop_all_pending"

  # ── Retry transitions (failed → re-attempt same state) ──
  - id: T10
    from: SIGNAL_GENERATED
    to: SIGNAL_GENERATED
    trigger: "retry_signal"
    guards:
      - "task.retries < task.max_retries"
      - "now() >= task.retry_after"
    action: "redispatch_with_same_idempotency_key"

# ────────────────────────────────────────────────────────────────
# Forbidden transitions (explicit deny list — defense in depth)
# ────────────────────────────────────────────────────────────────
forbidden:
  - from: ORDERED
    to: SCREENED
    reason: "Cannot re-screen after orders submitted. Use COMPENSATING."
  - from: JOURNALED
    to: ORDERED
    reason: "Workflow is terminal once journaled. Start new workflow_id."
  - from: HALTED
    to: ORDERED
    reason: "Manual approval required before exiting HALTED. Use new workflow_id."
  - from: INIT
    to: ORDERED
    reason: "Must pass through screening + risk-check stages."

# ────────────────────────────────────────────────────────────────
# Saga compensation map (R02-AT-A6)
# ────────────────────────────────────────────────────────────────
compensations:
  ORDERED:
    compensating_action: "submit_cancel_for_each_pending"
    note: "Slippage may prevent full reversal — book residual P&L."
  RISK_CHECKED:
    compensating_action: "noop"  # nothing irreversible yet
  SIGNAL_GENERATED:
    compensating_action: "noop"
```

#### SOT extension — `state.yaml` 추가 필드

Branch 5.1의 `state.yaml`은 그대로 두고, **FSM 인스턴스 상태**를 추가한다:

```yaml
# ... (Branch 5.1 fields) ...

fsm:
  workflow_kind: "daily-kor-us"
  transitions_ref: "transitions.yaml"
  transitions_sha256: "f1a4...9b80"   # pin FSM definition version
  current_state: "SIGNAL_GENERATED"
  entered_at: "2026-05-19T09:01:30+09:00"
  guard_evaluations:                   # last guard check audit
    - {trigger: "risk_check", guard: "all_outputs_exist(...)", result: false,
       at: "2026-05-19T09:42:18+09:00"}
  transition_log:                       # append-only audit (CQRS read view)
    - {tid: "T01", from: "INIT",            to: "UNIVERSE_LOADED",
       at: "2026-05-19T08:30:12+09:00", trigger: "load_universe", outcome: "ok"}
    - {tid: "T02", from: "UNIVERSE_LOADED", to: "SCREENED",
       at: "2026-05-19T08:32:45+09:00", trigger: "run_screeners",   outcome: "ok"}
    - {tid: "T03", from: "SCREENED",        to: "SIGNAL_GENERATED",
       at: "2026-05-19T09:01:30+09:00", trigger: "generate_signals", outcome: "ok"}
  blocked_transitions:                  # diagnostics
    - {tid: "T04", at: "2026-05-19T09:42:18+09:00",
       failed_guard: "all_outputs_exist(['outputs/step-3-signal-us.json'])",
       reason: "T06-signal-us still failed (retries=2)"}
  circuit_breakers:
    kis:    {state: "closed", fail_count: 0, last_failure: null}
    alpaca: {state: "closed", fail_count: 0, last_failure: null}
    fmp:    {state: "half-open", fail_count: 3, last_failure: "2026-05-19T09:42:00+09:00"}
    claude: {state: "closed", fail_count: 0, last_failure: null}
```

이 구조는 **R02-AT-A7 Event Sourcing**: `transition_log`가 append-only event
stream, `current_state`는 reduce 결과 (CQRS read model).

---

### 에이전트 간 상태 전달

Branch 5.1과 동일한 파일 기반 메커니즘을 유지하되, **모든 SOT 쓰기는 FSM
transition 함수를 통과**해야 한다.

```python
class WorkflowFSM:
    """
    FSM enforcement layer. Wraps state.yaml writes.
    """
    def __init__(self, transitions_path: str, sot_path: str):
        self.definition = yaml.safe_load(Path(transitions_path).read_text())
        self._validate_transitions_schema()
        self.sot_path = sot_path
        # Pin transitions hash to SOT to prevent silent FSM swaps
        self.def_sha = sha256_file(transitions_path)

    def attempt(self, trigger: str, context: dict) -> TransitionResult:
        """
        Try to fire a trigger from the current state.
        Single point of state mutation — single-writer principle preserved.
        """
        with filelock.FileLock(self.sot_path + ".lock", timeout=30):
            sot = yaml.safe_load(Path(self.sot_path).read_text())

            # 1) Verify FSM definition hasn't changed mid-flight
            if sot["fsm"]["transitions_sha256"] != self.def_sha:
                raise FSMDefinitionDrift(
                    "transitions.yaml hash mismatch — refusing to advance")

            current = sot["fsm"]["current_state"]

            # 2) Find candidate transition
            candidate = self._find_transition(current, trigger)
            if not candidate:
                return TransitionResult.rejected(
                    reason=f"No transition from {current} via {trigger}")

            # 3) Check forbidden list
            if self._is_forbidden(current, candidate["to"]):
                return TransitionResult.forbidden(
                    reason=f"{current}→{candidate['to']} is explicitly forbidden")

            # 4) Evaluate guards (deterministic, no LLM)
            for guard_expr in candidate.get("guards", []):
                ok = evaluate_guard(guard_expr, sot, context)
                self._audit_guard(sot, trigger, guard_expr, ok)
                if not ok:
                    return TransitionResult.blocked(guard=guard_expr)

            # 5) Execute action (side effect) BEFORE commit
            try:
                action_result = run_action(candidate["action"], sot, context)
            except Exception as e:
                # Action failure: stay in current state, record blocked
                sot["fsm"]["blocked_transitions"].append({
                    "tid": candidate["id"], "at": now_iso(),
                    "failed_guard": "action_error",
                    "reason": str(e)[:500],
                })
                self._atomic_write(sot)
                return TransitionResult.action_failed(error=e)

            # 6) Commit transition (atomic write)
            sot["fsm"]["transition_log"].append({
                "tid": candidate["id"],
                "from": current, "to": candidate["to"],
                "at": now_iso(),
                "trigger": trigger,
                "outcome": "ok",
            })
            sot["fsm"]["current_state"] = candidate["to"]
            sot["fsm"]["entered_at"] = now_iso()
            sot["current_phase"] = candidate["to"].lower()  # keep B5.1 mirror
            self._atomic_write(sot)

            return TransitionResult.ok(new_state=candidate["to"],
                                        action_result=action_result)
```

#### Orchestrator → Subagent (FSM 합치)

Subagent는 **FSM에 대해 무지**하다. 자기 task만 수행하고 산출물을 약속된 경로에
쓴다. 오케스트레이터는 fold-back 후 `fsm.attempt(trigger)`를 호출한다.

```python
# orchestrator main loop
def run_daily_workflow(workflow_id: str):
    fsm = WorkflowFSM("transitions.yaml", "state.yaml")

    while True:
        state = fsm.current_state()

        # Kill-switch는 어떤 상태에서도 우선
        if check_kill_switch():
            fsm.attempt("kill_switch", {})
            break

        if state == "INIT":
            fsm.attempt("load_universe", {})
        elif state == "UNIVERSE_LOADED":
            wait_for_subagents(["T01-universe-kor", "T02-universe-us"])
            fsm.attempt("run_screeners", {})
        elif state == "SCREENED":
            wait_for_subagents(["T03-screener-kor", "T04-screener-us"])
            fsm.attempt("generate_signals", {})
        elif state == "SIGNAL_GENERATED":
            wait_for_subagents(["T05-signal-kor", "T06-signal-us"])
            result = fsm.attempt("risk_check", {})
            if result.blocked:
                # Some subagent task failed — try retry
                fsm.attempt("retry_signal", {})
        elif state == "RISK_CHECKED":
            fsm.attempt("submit_orders", {})
        elif state == "ORDERED":
            fsm.attempt("journal_fills", {})
        elif state == "JOURNALED":
            break  # terminal
        elif state == "HALTED":
            notify_human(reason="HALTED — manual review required")
            break
        elif state == "COMPENSATING":
            fsm.attempt("compensation_complete", {})
```

#### Agent-Swarm 공유 상태 (Branch 5.1과 동일 + FSM 게이트)

여러 에이전트가 같은 SOT를 보는 패턴은 5.1과 동일. **차이점**:
- 5.1: 어떤 에이전트도 임의 필드 수정 가능 (정책으로만 제어)
- 5.2: 모든 mutation이 FSM transition 호출을 통과 → 구조적으로 제약

---

### 에러 복구 구현 (의사 코드)

#### FSM 상태 재개 (Branch 5.1보다 풍부)

```python
def resume_from_disk_with_fsm(workflow_id: str) -> WorkflowFSM:
    sot = yaml.safe_load(Path("state.yaml").read_text())

    # 1) Integrity: FSM def hash matches?
    current_def_hash = sha256_file("transitions.yaml")
    if sot["fsm"]["transitions_sha256"] != current_def_hash:
        # Schema evolution detected — refuse autopilot, require human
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

    # 3) Detect "in-flight" failure: action started but transition not committed
    last_log = sot["fsm"]["transition_log"][-1] if sot["fsm"]["transition_log"] else None
    if last_log and last_log["outcome"] == "in_flight":
        # Action started but no commit. → may have side effects (orders!).
        # MUST go through compensation.
        force_state_to_compensating(sot)

    return WorkflowFSM("transitions.yaml", "state.yaml")
```

#### Saga compensation (R02-AT-A6 / R02-AR-A5)

```python
def submit_orders_with_saga(orders: list, sot: dict) -> None:
    """
    Each order has its own compensating action.
    On failure, walk backwards through completed orders.
    """
    completed = []
    try:
        for order in orders:
            # Write "in_flight" log row BEFORE broker call (R02-AT-A6 idempotency)
            log_order_event("submit_start", order)
            ack = submit_order_with_dedup(order)
            completed.append((order, ack))
            log_order_event("submit_ack", order, ack)
    except OrderRejected as e:
        log_order_event("submit_fail", order, error=str(e))
        # Compensate: cancel each completed-but-not-yet-filled order
        for ord_done, ack in reversed(completed):
            try:
                cancel = submit_cancel(ord_done, broker_id=ack["broker_id"])
                log_order_event("compensate_cancel", ord_done, cancel)
            except Exception as cancel_err:
                # Compensation failure → human required (R02-AR-A5 한계)
                log_order_event("compensate_fail", ord_done, error=str(cancel_err))
                fsm.attempt("kill_switch", {"reason": "compensation_failure"})
                notify_human_critical(
                    f"Saga compensation failed for {ord_done}: {cancel_err}")
                raise
        # Transition to HALTED via COMPENSATING
        fsm.attempt("cancel_orders", {})
        fsm.attempt("compensation_complete", {})
```

> **R02-AR-A5 / R02-AT-A6 한계 명시**: 트레이딩 Saga는 "주문 체결 후 보상 =
> 반대 주문"이지만 **슬리피지로 완전 복구 불가**. → 보수적 설계: 부분 손실
> 수용 + 인간 보고.

#### Integrity check (corrupted state detection)

```python
def validate_sot_invariants(sot: dict) -> list[str]:
    """
    Return list of invariant violations. Empty = clean.
    Called at every FSM transition (before commit) + on resume.
    """
    errors = []

    # I1: schema version known
    if sot["schema_version"] not in {"1.0.0", "1.1.0"}:
        errors.append(f"unknown schema_version: {sot['schema_version']}")

    # I2: current_state ∈ states defined in transitions.yaml
    valid = {s["name"] for s in fsm_def["states"]}
    if sot["fsm"]["current_state"] not in valid:
        errors.append(f"current_state '{sot['fsm']['current_state']}' not in FSM")

    # I3: phase_history is monotonic (no time-travel)
    times = [ph["entered_at"] for ph in sot["phase_history"]]
    if times != sorted(times):
        errors.append("phase_history not monotonic")

    # I4: portfolio cash never negative (without margin)
    if sot["portfolio"]["cash_krw"] < 0 and not sot["portfolio"].get("margin_enabled"):
        errors.append(f"negative KRW cash without margin: {sot['portfolio']['cash_krw']}")

    # I5: task dependencies acyclic
    if has_cycle(sot["tasks"]):
        errors.append("task dependency cycle detected")

    # I6: every "succeeded" task has output_sha256 matching disk
    for t in sot["tasks"]:
        if t["status"] == "succeeded" and t.get("output_ref"):
            actual = sha256_file(t["output_ref"])
            if actual != t["output_sha256"]:
                errors.append(f"output drift: {t['id']} sha mismatch")

    # I7: kill_switch_active true → current_state in {HALTED, COMPENSATING}
    if sot["portfolio"]["risk_budget"]["kill_switch_active"]:
        if sot["fsm"]["current_state"] not in {"HALTED", "COMPENSATING"}:
            errors.append(f"kill-switch active but state is {sot['fsm']['current_state']}")

    return errors
```

이 함수가 FSM transition 직전 + 직후에 호출되면 어떤 단계에서 SOT가 corrupted
되었는지 즉시 감지된다 (R02-AT-A7 FSM 한계 — "LLM이 FSM 무시" 방어).

#### 재시도 (idempotency + FSM 합치)

```python
def retry_failed_task(task_id: str, fsm: WorkflowFSM) -> None:
    sot = fsm.read_sot()
    task = next(t for t in sot["tasks"] if t["id"] == task_id)

    if task["retries"] >= task["max_retries"]:
        # Move to DLQ + transition FSM to HALTED via kill_switch
        write_to_dlq(task)
        fsm.attempt("kill_switch", {"reason": f"{task_id} exhausted retries"})
        return

    # Backoff
    sleep_s = random.uniform(0, 2 * (2 ** task["retries"]))
    time.sleep(sleep_s)

    # Same idempotency_key → analytic tasks: same result, order tasks: dedup
    fsm.attempt(f"retry_{task['phase']}", {"task_id": task_id})
```

---

### FSM 상세 (Branch 5.2 only)

#### State list (트레이딩 워크플로우)

```
INIT → UNIVERSE_LOADED → SCREENED → SIGNAL_GENERATED → RISK_CHECKED → ORDERED → JOURNALED
   │            │              │              │                │             │
   └─────────────────────── HALTED ←─────────────────────────── COMPENSATING ─┘
            (kill-switch trigger from any state)
```

#### Transition guards (모든 advance 전 평가)

| Transition | Guards (must be true) |
|---|---|
| INIT → UNIVERSE_LOADED | `now >= today 07:00 KST` AND `not kill_switch` |
| UNIVERSE_LOADED → SCREENED | `outputs/step-1-*.json exist` AND `schemas pass` |
| SCREENED → SIGNAL_GENERATED | `outputs/step-2-*.json exist` |
| SIGNAL_GENERATED → RISK_CHECKED | `outputs/step-3-*.json exist` AND `not kill_switch` |
| RISK_CHECKED → ORDERED | `outputs.step-4.approved == true` AND `cb('kis') != open` AND `cb('alpaca') != open` AND `not manual_review_required` |
| ORDERED → JOURNALED | `all_orders_acked_or_timed_out()` |
| ANY → HALTED | `kill_switch_active == true` |
| ORDERED → COMPENSATING | `some_order_failed() OR kill_switch_tripped()` |
| COMPENSATING → HALTED | `all_cancels_acked_or_filled()` |

#### Forbidden transitions (defense in depth)

| From | To | 차단 이유 |
|---|---|---|
| ORDERED | SCREENED | 주문 후 다시 스크리닝 = 잘못된 상태 회귀 (COMPENSATING 경유 필수) |
| JOURNALED | * (except new workflow) | terminal — 새 workflow_id 시작 필요 |
| HALTED | ORDERED | 수동 검토 통과 + 새 workflow 강제 |
| INIT | ORDERED | screening + risk-check 단계 우회 차단 |
| INIT | JOURNALED | 모든 단계 우회 차단 |
| INIT | RISK_CHECKED | 동일 |

#### Transition logic 위치

| Layer | 책임 |
|---|---|
| `transitions.yaml` (declarative) | FSM 형식 정의. review/audit 친화 |
| `orchestrator.py:WorkflowFSM` (Python) | guard 평가, action dispatch, atomic commit |
| `validate_sot_invariants()` | transition 전후 SOT 무결성 검증 |
| `.claude/hooks/scripts/validate_fsm.py` (proposed) | PostToolUse hook — orchestrator 변경 후 SOT가 transition 안 거치고 바뀌었는지 감지 |
| Subagent prompts | FSM 지식 X. 자기 task만 수행 (정책으로 격리) |

#### Integrity check (corrupted state 탐지)

위 `validate_sot_invariants()` 함수 7개 invariant (I1~I7). 추가로:
- `transitions_sha256` 핀: FSM 정의가 mid-flight으로 바뀌면 거부.
- `transition_log` replay: log를 INIT부터 reduce해서 `current_state`와 일치
  여부 확인 (Event Sourcing read-model 검증).

#### Rollback / 부분 실패 / idempotency proofs

**Rollback strategies**:
1. **Pre-transition rollback** (cheap): action 시작 전이면 그냥 state 유지.
2. **Saga compensation** (expensive): action이 외부 부작용 (주문) 발생시켰으면
   compensating action 호출. **완전 복구 보장 X** (R02-AR-A5 한계).
3. **State restore from checkpoint** (last resort): 체크포인트 파일을
   state.yaml로 복사 + transition_log truncate.

**Idempotency proofs**:
- `idempotency_key`는 deterministic: `sha256(workflow_id|task_id|attempt)`.
- 같은 key로 재제출 시 KIS 클라이언트 dedup table이 차단 (5초 윈도우).
- Analytic task는 input_sha256 일치하면 output_sha256도 일치해야 함 (assert).
- FSM transition도 멱등: 같은 trigger 두 번 호출 = 같은 결과 (state.yaml에
  transition_log 중복 검사 시 무시).

---

### 구현 복잡도 분석

| 항목 | 비용 추정 |
|---|---|
| 코드 분량 | `transitions.yaml` ~200줄, `WorkflowFSM` ~500줄, `validate_sot_invariants` ~150줄, guard expression evaluator ~200줄, validate_fsm hook ~100줄 — 총 ~1100줄 |
| 의존성 | Branch 5.1 + (`transitions` package OR 자체 구현) + (guard DSL 또는 단순 eval) |
| 디버깅 도구 | `validate_fsm.py` 호출로 SOT integrity check, `query_workflow.py`(현재 hook) 확장으로 FSM 시각화 (Mermaid diagram 자동 생성) |
| 동시성 부담 | Branch 5.1 + FSM transition 단일 진입점 enforcement → race 더 적음 |
| 테스트 | FSM transition 단위 테스트(transition 매트릭스 × guards) ~60개, integration 테스트 ~20개 |
| 운영 부담 | transitions.yaml 변경 시 schema migration 절차 필요. SOT 호환 보장 |

**총합**: 3~5주 인시. Branch 5.1 대비 +2~3주 (FSM 정의 + guard evaluator +
invariants + 마이그레이션 절차).

---

### 강점 / 한계 / 반증 사례

**강점**:
1. **invariant 구조적 강제**: "ORDERED 후 SCREENED 금지" 같은 도메인 규칙이
   `transitions.yaml`에 명시 + 코드가 차단. review 부담 감소.
2. **R02-AT-A7 5 패턴 정합**: FSM + Event Sourcing + Circuit Breaker +
   Hexagonal + Unix(JSON) → 50년 검증된 안전망.
3. **부분 실패 형식화**: Saga compensation이 transitions.yaml에 명시 →
   "잊었어요"가 발생하지 않음.
4. **Observability**: `transition_log`가 결정 audit trail. 어떤 state에서
   어떤 guard 때문에 blocked 되었는지 즉시 확인 가능.
5. **재현성**: 같은 input + 같은 transitions.yaml → 같은 transition sequence.
   regression test 가능 (R02-EM-A7).

**한계**:
1. **Over-engineering 비용**: 한 번만 실행하는 backtest 같은 단순 작업에 FSM
   은 무거움.
2. **LLM이 FSM 우회 가능** (R02-AT-A7 핵심 한계): LLM이 직접 state.yaml을
   편집하면 transition 우회. → SOT 쓰기는 오케스트레이터만, hook으로 검증.
3. **schema evolution 부담**: transitions.yaml 변경 시 진행 중인 워크플로우와
   호환성 깨짐. `transitions_sha256` 핀으로 감지하지만 migration 절차 필요.
4. **Guard expression complexity**: 위 transitions.yaml의 guard 문자열
   (`all_outputs_exist(...)`)이 자체 DSL로 발전 → 복잡도 누적.
5. **R02-AR-A5 / R02-AT-A6 한계 계승**: 트레이딩 Saga 완전 복구 불가 (슬리피지).

**반증 사례**:
- **FSM 정의가 너무 거시적**: SCREENED 한 상태에 모든 종목 결과를 묶으면 한
  종목만 실패해도 SCREENED 전체가 blocked. → per-task FSM (종목별
  idle→watching→entered→exit) 추가 필요 (R02-AT-A7 §5 시사).
- **transitions.yaml과 코드 sync drift**: action 함수 이름이 yaml에 있는데
  코드에 없는 함수면 runtime crash. → `setup_init` 검증 추가 필요.
- **Guard expr eval = 임의 코드 실행**: `eval(guard)`로 구현하면 보안 사고.
  → AST-based safe evaluator 필수.
- **인간이 SOT 수동 편집** (긴급 운영 개입): FSM이 거부 → 강제 unlock
  메커니즘 + audit trail 필요.
- **R02-AT-A7 반증**: "ReAct agent 종료 상태 미인식·무한 루프 (FSM 결여 시)."
  FSM 있어도 LLM이 wrong trigger 반복 호출하면 같은 state에서 retry loop.
  → retry budget + circuit breaker 필수.

---

### LOCAL 태그 매핑

| 도구/의존성 | 태그 | 비고 |
|---|---|---|
| `python-statemachine` (사용 시) | [LOCAL-OK] | 순수 Python, dependency-free |
| `transitions` package | [LOCAL-OK] | 순수 Python |
| 자체 구현 FSM | [LOCAL-OK] | stdlib only |
| `pyyaml` (transitions.yaml 파싱) | [LOCAL-OK] | 5.1과 동일 |
| AST-based guard evaluator | [LOCAL-OK] | stdlib `ast` |
| Mermaid 시각화 (FSM diagram 출력) | [LOCAL-OK] | 텍스트 출력, mermaid CLI 옵션 |
| Branch 5.1의 모든 도구 | [LOCAL-OK] | 그대로 계승 |
| 외부 BPMN 엔진 (Camunda 등) | [LOCAL-PARTIAL] | 로컬 deploy 가능하지만 무거움 + JVM 의존 |

---

## Branch 5.1 vs 5.2 비교

### 구성 요소별 적합한 전략

| 워크플로우 구성 요소 | 5.1 적합도 | 5.2 적합도 | 권장 |
|---|---|---|---|
| Universe 로드 (linear, idempotent) | 5/5 | 3/5 (over-engineered) | **5.1** |
| 스크리너 (병렬, 독립 task) | 5/5 | 3/5 | **5.1** |
| Signal 생성 (LLM 분석 포함) | 4/5 | 4/5 | **혼합** (FSM은 phase만, 내부는 file) |
| Risk check + guard 평가 | 3/5 (invariant 약함) | 5/5 | **5.2** |
| 주문 (irreversible, Saga 필요) | 2/5 (위험) | 5/5 | **5.2 (필수)** |
| Order journal (append-only) | 5/5 | 4/5 | **5.1** (Event Sourcing JSONL) |
| 종목별 lifecycle (idle→watch→entered→exit) | 2/5 | 5/5 | **5.2** (per-symbol FSM) |
| Postmortem 분석 | 5/5 | 3/5 | **5.1** |
| 백테스트 reproducibility | 3/5 | 5/5 | **5.2** (FSM = 결정성) |
| 사람 디버깅·로그 분석 | 5/5 | 4/5 | **5.1** (텍스트 검색) |
| 컴플라이언스·audit | 3/5 | 5/5 | **5.2** (transition_log) |

**핵심 통찰**: 비가역 외부 부작용 (주문)이 있는 경계에서는 FSM이 강제로
도움. 가역적 분석 단계에서는 파일 기반이 가볍고 유연.

### 혼합 가능 여부 및 패턴 — 권장 아키텍처

> R02-AT-A7 §5: "검증된 인프라(5.2) 위에 modern agentic(5.1) 얹는다 — 반대
> 순서면 시스템 무너짐." 본 분석은 이를 strict하게 채택.

**하이브리드 패턴 — Branch 5.1 + 5.2의 직교적 조합**:

```
┌────────────────────────────────────────────────────────────────┐
│  Control Plane (Branch 5.2 — FSM)                              │
│  ──────────────────────────────────────                        │
│  transitions.yaml + WorkflowFSM:                               │
│    INIT → UNIVERSE_LOADED → SCREENED → SIGNAL_GENERATED →      │
│    RISK_CHECKED → ORDERED → JOURNALED                          │
│                                                                 │
│  - Phase 전이 강제                                              │
│  - Forbidden transition 차단                                    │
│  - Guard evaluation + invariant check                          │
│  - Saga compensation 정의                                       │
│  - Circuit breaker state                                       │
└────────────────────────────────────────────────────────────────┘
                            ↑ writes via FSM only
┌────────────────────────────────────────────────────────────────┐
│  Data Plane (Branch 5.1 — File-Based)                          │
│  ──────────────────────────────────────                        │
│  state.yaml (SOT)        — pointer / phase / portfolio summary │
│  outputs/step-N-*.json   — per-task artifacts (immutable)      │
│  checkpoints/*.yaml      — phase transition snapshots          │
│  journal/orders-*.jsonl  — append-only event log               │
│  tick-cache/*.parquet    — heavy time-series                   │
│  dedup.sqlite (WAL)      — client-side idempotency             │
│                                                                 │
│  - 사람 읽기 가능, debuggable                                    │
│  - rsync/robocopy로 단순 백업                                    │
│  - LLM이 Read tool로 직접 접근                                   │
└────────────────────────────────────────────────────────────────┘
```

**규칙**:
1. **모든 SOT 쓰기는 FSM transition을 통과** (5.2 강제).
2. **모든 무거운 데이터는 file/SQLite로 외부화** (5.1 분리).
3. **subagent는 5.1만 본다**: state.yaml + outputs/. FSM 존재 모름.
4. **orchestrator만 5.2를 본다**: fsm.attempt() 호출 + fold-back.
5. **Hook은 둘 다 본다**: validate_fsm.py + validate_sot_invariants(),
   AgenticWorkflow 기존 `update_work_log.py`·`restore_context.py` 그대로 활용.

이 혼합은 AgenticWorkflow의 절대 기준과 정확히 합치:
- **절대 기준 1 (품질)**: 비가역 부작용에 FSM 강제 → 사고 방지.
- **절대 기준 2 (단일 SOT + 단일 writer)**: FSM이 단일 writer 역할.
- **절대 기준 3 (CCP)**: transitions.yaml = 코드 변경 전 영향 범위 분석 자료.

### 코드 수준 구체적 차이

| 측면 | Branch 5.1 only | Branch 5.2 only | 혼합 (권장) |
|---|---|---|---|
| `state.yaml` 크기 | ~3-5KB | ~3-5KB | ~5-8KB (fsm 섹션 추가) |
| `transitions.yaml` 존재 | 없음 | 있음 (~200줄) | 있음 |
| 검증 호출 위치 | atomic write 직전 (schema only) | FSM transition 직전+직후 + atomic write | FSM transition + atomic write + hook validate |
| 새 phase 추가 비용 | 코드 곳곳 if/elif 추가 | transitions.yaml에 state + transition 1개씩 추가 | transitions.yaml 1줄 수정 + action 함수 1개 |
| Forbidden transition 표현 | 코드 review로만 보장 | transitions.yaml `forbidden:` 절 | 동일 |
| Audit trail | `phase_history` (간단) | `transition_log` + `blocked_transitions` + `guard_evaluations` | 전체 |
| 사람 디버깅 진입점 | `cat state.yaml` | `cat state.yaml` + `python -m fsm visualize` (Mermaid) | 둘 다 |
| LLM 디버깅 prompt | "Read state.yaml" | "Read state.yaml + transitions.yaml" | 둘 다 |
| 새 워크플로우 종류 추가 | 코드 fork | 새 `transitions-<kind>.yaml` 추가 | 새 transitions yaml + thin orchestrator |
| Hook 추가 | `validate_workflow.py` 확장 | `validate_fsm.py` 신규 + `validate_workflow.py` 확장 | 둘 다 |

---

## 파킹 로트

1. **Per-symbol FSM**: 워크플로우 레벨 FSM 외에 종목별 lifecycle FSM
   (`idle → watching → entered → exit`)를 별도 도입할지. R02-AT-A7 §5에서
   시사된 패턴. 적용 범위·구현 비용은 round-04 후속.
2. **Guard DSL 표준**: `all_outputs_exist(...)`, `cb('kis') != open` 같은
   guard 표현을 어떻게 안전하게 평가? AST whitelist vs YAML 구조화 vs Python
   콜러블 reference. round-04에서 결정.
3. **FSM visualization 자동 생성**: `transitions.yaml` → Mermaid stateDiagram
   다이어그램 → CLAUDE.md/docs 자동 삽입. AgenticWorkflow `query_workflow.py`
   확장 후보.
4. **Per-task FSM granularity**: T06-signal-us 같은 개별 task에 mini-FSM
   (pending → dispatched → running → succeeded/failed/dead) 도입할지. 현재는
   `tasks[].status` 필드로만 표현. 향후 retry policy가 복잡해지면 정식 FSM
   필요.
5. **State machine 직렬화 라이브러리 선택**: `transitions` vs
   `python-statemachine` vs 자체 구현. dependency 최소화 정책상 자체 구현
   200줄이 더 안전할 수 있음. round-04 prototype.
6. **CRDT 기반 다중 writer**: Teammate가 정말 동시 쓰기 필요할 때 (KOR
   orchestrator + US orchestrator 분리). 본 round에서는 단일 writer 정책
   유지로 회피했으나 향후 필요 시 평가.
7. **Backup strategy interplay**: VACUUM INTO (SQLite) + rsync (file) + sops
   (secrets) + age 3-way 자동화 스크립트. R02-AR-A8 RPO 5m 달성 검증 필요.
8. **OneDrive 위험 자동 검출**: SOT 경로가 cloud sync 폴더 안에 있는지 hook
   에서 자동 감지 + 경고. R02-AR-A2/A4 반증 케이스 자동 방어.
9. **FSM mid-flight migration**: transitions.yaml 변경 시 진행 중인 워크플로우
   를 어떻게 안전하게 이전할지. `transitions_sha256` 핀으로 감지만 하고
   refuse → 안전하지만 운영 불편. round-04에서 migration 절차 설계.
10. **Action 함수 격리**: FSM의 `action`이 호출하는 Python 함수가 외부 부작용
    (broker call)을 일으킬 때 retry 안전성. action 자체를 idempotent하게 작성
    하는 규약 필요.
11. **Hook integration**: `validate_fsm.py`를 AgenticWorkflow의 어느 hook
    이벤트에 붙일지 (PostToolUse | Stop | PreToolUse). PostToolUse Edit/Write
    matcher가 가장 자연스럽지만 SOT 변경마다 호출은 부담. → 트레이딩 SOT만
    monitor하는 matcher 추가 검토.
12. **결정성 vs LLM 비결정성**: R02-AT-A6 — Claude API seed 미지원. signal
    생성 결과가 매번 미묘하게 다르면 idempotency 보장 어려움. → "결과
    idempotency"는 포기하고 "효과 idempotency"만 보장 (R02-AT-A6 한계 명시).

---

## 조사 메모

### 결정 근거 핵심 인용

- **R01-WA-A3 §5**: "SOT 동시성 = 1순위 균열... 금융 도메인에서 holdings·orders
  진실 흔들림은 치명." → 단일 writer + atomic write 강제.
- **R02-AR-A2**: "Claude Code session = 셸 child process — 사용자 로그오프 시
  종료." → 외부 디스크 SOT는 세션 죽음과 무관.
- **R02-AR-A4 PRD 함의**: "자동매매 SOT는 SQLite WAL (file lock 문제 자동
  해결, ACID, append-only event table)." + "OneDrive sync 폴더에 SOT 두지 말
  것." → SQLite WAL은 dedup/journal/tick-cache에 권장. state.yaml은 사람 가독
  목적상 YAML 유지.
- **R02-AR-A5**: "KIS API idempotency key 미지원 → 클라이언트 측 SQLite 5초
  윈도우 dedup layer 필수" + "Knight Capital 2012 45분 $440M 손실 — kill-switch
  부재." → dedup.sqlite + kill-switch 매 iteration 확인 필수.
- **R02-AR-A8**: "RPO 5분 / RTO 30분 (SOT) PRD 명문화" + "분기 1회 모의 복구
  drill 의무." → checkpoint 주기 + robocopy /MON + drill 운영.
- **R02-PI-A2**: "Subagent 부모 history 미상속 → stateful 워크플로우는
  SOT(JSONL/SQLite) 영속 + SessionStart hook reload." → file-based SOT가
  subagent 통신 채널.
- **R02-PI-A7**: "단일 세션 24h+ 운영 가정 금지." + "PreCompact hook으로
  critical state(미체결 주문, position) 디스크 dump 필수." → AgenticWorkflow
  의 PreCompact / SessionEnd / Stop hook을 트레이딩 critical state에도 확장.
- **R02-AT-A4**: "정형 데이터 = SQL, 비정형 리서치 노트 = RAG, in-context는
  working만." + "정량 데이터 절대 압축 금지." → state.yaml은 정형, LLM
  컨텍스트에 다 넣지 말고 포인터로.
- **R02-AT-A6**: "Claude API는 seed 미지원 — 동일 prompt → 동일 답 보장 불가."
  + "트레이딩 Saga 완전 복구 불가." → 결과 idempotency는 검증으로 (sha256),
  주문 보상은 부분 손실 수용.
- **R02-AT-A7 §5**: "트레이딩 시스템의 데이터·주문·상태 layer는 이 5 패턴이
  절대 우선. 종목 상태 FSM, 모든 외부 API circuit breaker, SOT는 event sourcing,
  broker/LLM은 port 추상화." → 본 보고서의 혼합 권장 근거.

### AgenticWorkflow 재사용 자산 매핑

| AgenticWorkflow 컴포넌트 | 트레이딩 워크플로우 활용 |
|---|---|
| `_context_lib.py:atomic_write` | state.yaml 쓰기 그대로 사용 |
| `_context_lib.py:SOT_FILENAMES` | 트레이딩 SOT 이름 추가 (`state.yaml`은 이미 포함) |
| `_context_lib.py:capture_sot` | SessionStart hook이 트레이딩 SOT도 캡처 |
| `restore_context.py` | 트레이딩 워크플로우 재개 hint 추가 |
| `generate_context_summary.py` | Stop hook에서 트레이딩 phase 변화도 기록 |
| `update_work_log.py` | PostToolUse가 트레이딩 도구 호출도 추적 |
| `save_context.py` (PreCompact, SessionEnd) | 미체결 주문 + portfolio dump 추가 |
| `block_destructive_commands.py` | `rm state.yaml`·`del state.yaml` 차단 추가 |
| `output_secret_filter.py` | 시크릿 (KIS API key) 노출 차단 그대로 |
| `validate_workflow.py` (W1-W8 DNA 유전) | 트레이딩 워크플로우 DNA 검증 |
| `query_workflow.py` (dashboard/weakest/retry/blocked) | 트레이딩 FSM 시각화 확장 |
| `setup_init.py` | 트레이딩 디렉토리 (`outputs/`, `checkpoints/`, `dlq/`, `journal/`) 자동 생성 |
| Knowledge Archive (`knowledge-index.jsonl`) | 트레이딩 결정·실패 패턴 cross-session 학습 |
| Error Taxonomy 12 패턴 | 트레이딩 task 실패 분류 그대로 사용 (api_timeout, connection 등) |

### 결정 정합 체크 (절대 기준 적용)

| 절대 기준 | Branch 5.1 | Branch 5.2 | 혼합 |
|---|---|---|---|
| **1. 품질 최우선** | 사람 디버깅 친화 = 품질 ↑. 단 invariant 약함 | invariant 강제 = 비가역 부작용 품질 ↑↑ | 둘 다 — 가장 높은 품질 |
| **2. 단일 SOT + 단일 writer** | filelock + orchestrator-only 정책 | FSM transition 단일 진입점 = 자연스럽게 단일 writer | 양쪽 enforce, FSM이 1차 게이트 |
| **3. CCP (코드 변경 전 분석)** | schema 변경 시 review 필수 | transitions.yaml = 변경 영향 범위 시각화 | transitions.yaml + schema 함께 review |

### 가장 큰 잔존 리스크 (round-04 우선 해결 후보)

1. **transitions.yaml과 action 함수 sync drift** — yaml 변경은 정의만, 함수
   존재는 코드 — setup_init 자동 검증 필요.
2. **LLM 직접 SOT 편집 우회** — orchestrator만 쓴다는 정책의 자동 강제
   메커니즘 (hook 차단).
3. **부분 fill 주문의 saga 복구** — KIS 응답 timeout + 부분 체결 시 SOT
   재구성 방법 명세 필요.
4. **재해 복구 drill 미실시** — RPO 5m / RTO 30m가 문서상 목표일 뿐 실측 안
   되어 있음. round-04에서 drill 시나리오 설계.
5. **OneDrive/iCloud 경로 자동 검출 부재** — 사용자 PC 환경별 SOT 경로 안전성
   검증 hook 필요.

### 적용 우선순위 권장 (round-04 PRD 작성 시)

1. **MVP** (1주차): Branch 5.1만으로 daily workflow 동작 — state.yaml +
   outputs/ + checkpoints/ + AgenticWorkflow hook 재사용.
2. **Saga / Order 단계** (2주차): ORDERED 전후를 Branch 5.2로 승격 —
   transitions.yaml의 ORDERED / COMPENSATING / HALTED + dedup.sqlite + 인간
   notification.
3. **전체 FSM 승격** (3주차): 모든 phase를 transitions.yaml로 이전 + 혼합
   아키텍처 완성.
4. **per-symbol FSM** (선택, 4주차): 종목별 lifecycle FSM 추가 — 복잡도 vs
   투명성 ROI 평가 후 결정.

---

> **요약**: Branch 5.1은 AgenticWorkflow의 DNA(단일 파일 SOT + 단일 writer +
> atomic write) 그대로 트레이딩 도메인으로 확장한다. Branch 5.2는 R02-AT-A7
> FSM/Event Sourcing/Circuit Breaker/Hexagonal 패턴으로 비가역 부작용
> (주문)에 invariant를 구조적으로 강제한다. **권장 = 혼합**: control plane =
> FSM, data plane = file/SQLite. 모든 외부 도구는 [LOCAL-OK] (filelock,
> portalocker, SQLite WAL, sops+age). cloud sync 폴더는 [LOCAL-BLOCKED].
> R02-AR-A8 RPO 5분 / RTO 30분은 robocopy /MON + checkpoint + drill로 달성
> 가능.
