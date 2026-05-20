---
id: R03-SR-A3-file-based-state
round: 3
teammate: SR
axis_id: A3
axis_name: File-Based state (Branch 5.1 — sot_atomic_update + filelock + fold-back)
canonical_axis: state-file-schema  # 다축
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["Branch 5.1 §관점 + §에이전트 간 상태 전달 + §sot_atomic_update + §fold_back_subagent_result"]
tradeoffs:
  - "투명성·debuggability (장점) vs invariant 약함 (한계)"
  - "filelock advisory only vs portalocker mandatory"
choices_count: 1  # Branch 5.1 단일 접근
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  File-Based state 의 실제 구현 — sot_atomic_update, fold_back_subagent_result,
  filelock 패턴.
sources: []
linked: [R03-SR-full, R03-SR-A1-sot-schema-design, R03-SR-A5-resume-from-disk, R02-AR-A4-file-locking, R02-PI-A2-subagent-fork-worktree]
saas_flag: false
notes: |
  AgenticWorkflow `_context_lib.py:atomic_write` 패턴 그대로 트레이딩 도메인
  으로 확장. Branch 5.1 = 부모 시스템 90% 재사용.
---

# SR A3 — File-Based State (Branch 5.1)

## sot_atomic_update — 단일 writer 강제

```python
def sot_atomic_update(mutate_fn) -> None:
    """Single-writer SOT mutation."""
    lock_path = "state.yaml.lock"
    with filelock.FileLock(lock_path, timeout=30):
        # 1) Read current
        current = yaml.safe_load(Path("state.yaml").read_text())
        # 2) Validate schema BEFORE mutation
        validate_sot_schema(current)
        # 3) Mutate (caller-supplied)
        mutated = mutate_fn(current)
        mutated["updated_at"] = now_iso()
        # 4) Validate schema AFTER mutation (invariants)
        validate_sot_schema(mutated)
        # 5) Atomic write (R02-AR-A4)
        tmp = Path("state.yaml.tmp." + str(os.getpid()))
        tmp.write_text(yaml.safe_dump(mutated, sort_keys=False, allow_unicode=True))
        os.fsync(tmp.open("rb").fileno())  # ensure on disk
        tmp.replace("state.yaml")            # atomic rename (POSIX / MoveFileEx)
        # 6) Trigger checkpoint if phase changed
        if mutated["current_phase"] != current["current_phase"]:
            write_checkpoint(mutated)
```

**핵심 정책**:
- Subagent 코드는 이 함수 **호출 안 함** — orchestrator + 명시적 fold-back 단계만.
- Teammate (별도 프로세스) 가 SOT 쓰기 시도 → lock 경합 → timeout=30s 후 fail-loud.
- Hook 은 SOT **읽기 전용** 만 (AgenticWorkflow `_context_lib.py` 주석).

## Orchestrator → Subagent 약속

오케스트레이터가 Subagent spawn 시 전달:
1. 읽기 대상 파일 경로 (절대): state.yaml, 의존 산출물 (`outputs/step-1-*.json`)
2. 쓰기 대상 파일 경로: `outputs/step-N-<name>.json` (해당 subagent 전용)
3. task_id, idempotency_key
4. 검증 schema 경로

```markdown
# Subagent prompt 예
Read inputs:
- SOT (read-only): /work/state.yaml
- Universe data: /work/outputs/step-1-universe-kor.json

Task: Apply VCP screening criteria from SOT.tasks[T03-screener-kor].criteria.

Write output (and ONLY this file):
- /work/outputs/step-2-screened-kor.json (schema: screener-result/v1)

Constraints:
- Output must conform to /work/schemas/screener-result-v1.json
- Include idempotency_key: "screen:kor:2026-05-19"
- Do NOT modify state.yaml or any file outside outputs/.
- On error, exit with non-zero and write outputs/step-2-screened-kor.error.json
```

## Subagent → Orchestrator (fold-back)

R02-PI-A2: "subagent summary 자연어 신뢰 X." → **파일 기반 fold-back**:

```python
def fold_back_subagent_result(task_id: str) -> None:
    task = sot.tasks.find(task_id)
    output_path = task.output_ref
    error_path = output_path.replace(".json", ".error.json")

    if Path(error_path).exists():
        err = json.loads(Path(error_path).read_text())
        sot_update_task(task_id, status="failed", error=err,
                        retries=task.retries + 1)
        return

    if not Path(output_path).exists():
        sot_update_task(task_id, status="failed",
                        error={"type": "missing_output", "message": f"{output_path} not found"})
        return

    # Schema validation (P1 — 코드, LLM 회신 신뢰 X)
    data = json.loads(Path(output_path).read_text())
    schema = json.loads(Path("schemas/screener-result-v1.json").read_text())
    jsonschema.validate(data, schema)

    # SHA256 integrity
    output_sha = sha256_file(output_path)

    # Idempotency check
    if data["idempotency_key"] != task.idempotency_key:
        raise StateCorruption(f"idempotency key mismatch")

    # Success: SOT update (filelock + atomic)
    with filelock.FileLock("state.yaml.lock", timeout=30):
        sot_update_task(task_id, status="succeeded",
                        output_sha256=output_sha, finished_at=now_iso())
```

## File lock 선택 (R02-AR-A4)

| 라이브러리 | 특성 | LOCAL |
|---|---|---|
| `filelock` (tox-dev) | cross-platform, **advisory only** | [LOCAL-OK] — default |
| `portalocker` (BoboTiG) | Windows mandatory lock 가능 | [LOCAL-OK] — Windows enforce 필요 시 |
| `fcntl` (POSIX) / `msvcrt.locking` (Win) | stdlib, 저수준 | [LOCAL-OK] — embed |

권장: **filelock** primary, Windows mandatory 필요 시 portalocker.

## AgenticWorkflow 재사용 매트릭스

| 부모 컴포넌트 | 트레이딩 활용 |
|---|---|
| `_context_lib.py:atomic_write` | state.yaml 쓰기 그대로 |
| `_context_lib.py:SOT_FILENAMES` | state.yaml 이미 포함, 트레이딩 SOT 추가 |
| `_context_lib.py:capture_sot` | SessionStart hook 가 트레이딩 SOT 캡처 |
| `restore_context.py` | 워크플로우 재개 hint 추가 |
| `update_work_log.py` | PostToolUse 트레이딩 도구 추적 |
| `save_context.py` (PreCompact / SessionEnd) | 미체결 주문 + portfolio dump 추가 |
| `block_destructive_commands.py` | `rm state.yaml`·`del state.yaml` 차단 추가 |
| `output_secret_filter.py` | KIS API key 시크릿 차단 그대로 |
| `validate_workflow.py` (W1-W8) | 트레이딩 DNA 검증 |
| `query_workflow.py` | 트레이딩 FSM 시각화 확장 |

→ **90%+ 재사용**. 신규 의존성 거의 없음.

## 강점 / 한계

**강점**:
- 투명성 1순위 (`cat state.yaml`).
- AgenticWorkflow DNA 호환.
- rsync/robocopy 단순 백업 (R02-AR-A8 RPO 5m).
- Schema 진화 부담 적음 (YAML).
- R02-AT-A4 정형+working 분리.

**한계**:
- Invariant 코드에 흩어짐 (ORDERED→SCREENED 같은 룰 review 의존).
- Race condition (filelock advisory only).
- Heavy update IO 부담 (시계열 분리 필수).
- Schema drift (LLM 직접 편집 위험).
- OneDrive sync 폴더 위험 (R02-AR-A2/A4).

## 권장 (PRD §9 입력)

- Branch 5.1 단독 사용 = **MVP** (1-2주). Saga / FSM 후 추가.
- AgenticWorkflow 인프라 90%+ 재사용.
- Cloud sync 폴더 자동 검출 hook (setup_init).
- 시계열 분리: SOT 에 path 만, 데이터는 Parquet/SQLite.
