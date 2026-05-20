# Verification Contracts

Each `<task_id>.contract.yaml` defines V0-V5 verification specs for the
task with matching `task_id`. Loaded by `engine.contracts.loader.ContractLoader`
and consumed by `engine.run_verification.VerificationRunner`.

## Schema (enforced by pydantic, `extra="forbid"`)

```yaml
task_id: <step_id matching step-registry.yaml>
br: 1..5                # Blast-radius
verifications:
  v0:                   # Lint
    lint:
      - kind: yaml|json|python
        path_glob: <glob>
  v1:                   # JSON Schema
    schema:
      path: <relative JSON Schema path>
      target_path_glob: <glob>
  v2:                   # Data-driven rules
    rules:
      - field: <dotted.path>
        op: eq|ne|gt|ge|lt|le|in|not_in|regex
        value: <value>
        target_path_glob: <glob>
  v3:                   # pytest smoke
    smoke:
      - test_path: <pytest path>
        marker: <optional marker>
  v4:                   # LLM judge gate (deferred backend)
    judge:
      sampling: 0.0..1.0
      family_count: >=1
      rubric_path: <optional>
  v5:                   # HITL — required for BR-5/4
    hitl:
      required: bool
      timeout_seconds: >0
      channels: [dashboard, cc-permission, telegram, win11toast, smtp]
```

## Status

Current files are **stubs** — minimal V0-V5 wiring sufficient for the
verification runner to accept the task. Production-grade per-task rules
(specific schemas, judge rubrics) are filled in during Phase F+ runtime
implementation.

## Adding a New Task

1. Add entry to `step-registry.yaml`.
2. Add entry to `agent-dispatch-map.yaml`.
3. Create `contracts/<task_id>.contract.yaml`.
4. Verify with `python -m pytest tests/unit/test_contract_loader.py`.
5. CI regression check `test_cli_real_project_files_are_consistent` runs.
