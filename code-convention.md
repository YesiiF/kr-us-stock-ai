# Code Convention

Authoritative coding style reference for the KR + US stock AI investment system.

Language policy: this document is English-only (internal artifact per
`prompt/workflow-coding.md §9`). User-facing surfaces are translated via the
`@translator` subagent.

---

## 1. Language & Versions

| Tool | Pin | Notes |
|---|---|---|
| Python | `>=3.11` | `pyproject.toml` `requires-python` |
| ruff | `>=0.4` | Linter + formatter (replaces black + isort + flake8) |
| mypy | `>=1.10` | Strict mode (`strict = true`) |
| pytest | `>=8.2` | Test runner |
| Hypothesis | `>=6.100` | Property-based testing |
| mutmut | `>=2.5` | Mutation testing |

Pin all transitive dependencies in `uv.lock` or `poetry.lock`. CI must
reproduce these pins.

## 2. Style

### 2.1 Formatting

- Line length: **100** (`tool.ruff.line-length = 100`).
- Indentation: 4 spaces. No tabs.
- Trailing whitespace forbidden.
- Final newline mandatory.
- Use double quotes for strings unless apostrophes appear in the literal.

### 2.2 Imports

Three groups, separated by single blank line, in order:

1. Future imports (`from __future__ import annotations` mandatory).
2. Standard library.
3. Third-party.
4. Local (`engine.*`, `tests.*`).

Within each group, lexicographically sorted. ruff's `I` rule enforces.

### 2.3 Type Hints

- Type hints mandatory on every public function / method signature.
- Internal helpers (prefixed `_`) may omit only when the body is trivial.
- Prefer modern syntax: `list[int]`, `dict[str, Any]`, `X | None`.
- For unions: `X | Y` (PEP 604), not `Union[X, Y]`.
- `from typing import` only for: `Any`, `Final`, `Literal`, `Protocol`,
  `TypeAlias`, `TYPE_CHECKING`, `cast`. Avoid `typing.List` etc.

### 2.4 Docstrings

Google style. Mandatory on every public function / class / module.

```python
def compute_dedup_key(
    broker: str,
    workflow_id: str,
    task_id: str,
    attempt: int,
) -> str:
    """Return the 16-character deterministic dedup key.

    Args:
        broker: Broker identifier (kis, alpaca, ibkr, kiwoom, ls).
        workflow_id: Workflow instance identifier.
        task_id: Task identifier within the workflow.
        attempt: Retry attempt counter (1-based).

    Returns:
        16-character hexadecimal dedup key.

    Raises:
        ValueError: If broker is not in the supported set.
    """
```

Module-level docstrings: summary line + design notes + examples (if useful).

### 2.5 Naming

| Construct | Convention | Example |
|---|---|---|
| Module | `snake_case` | `state_manager` |
| Package | `snake_case` | `engine.sot` |
| Class | `PascalCase` | `DedupManager` |
| Function / method | `snake_case` | `check_and_record` |
| Constant | `UPPER_SNAKE_CASE` | `DEDUP_WINDOW_SECONDS` |
| Type alias | `PascalCase` | `WorkflowId = NewType(...)` |
| Private | leading `_` | `_open`, `_SCHEMA` |
| Test function | `test_<unit>_<scenario>_<expected>` | `test_dedup_key_is_deterministic` |
| Test class | `Test<Subject>` | `TestDedupManager` |

Names must read like prose. Avoid abbreviations (use `dedup` not `ddp`).

### 2.6 Errors & Exceptions

- Custom exception hierarchy in `engine/_errors.py`.
- Never raise `Exception` directly; subclass `EngineError` or its descendants.
- Include structured `context` dict for journal correlation.
- Re-raise with `from`: `raise FooError(...) from e`.
- Bare `except:` forbidden. `except Exception:` allowed only at top-level
  boundaries (HTTP handler, hook entry), and must re-raise after logging.

### 2.7 Async

Use `asyncio` only for I/O-bound code (HTTP, sockets, subprocess). CPU-bound
work stays synchronous. Mixing async and sync via `asyncio.run()` is allowed
only at process entry points.

## 3. Structure

### 3.1 Module Layout

```
engine/
    __init__.py          # exports, version, public re-exports
    _errors.py           # exception hierarchy
    state_manager.py     # one class per module preferred
    dedup_manager.py
    journal.py
    sot/
        __init__.py
        single_writer_lock.py
    tdd/
        test_harness.py
    rlm/
        recursive_loader.py
    dashboard/
        streamlit_app.py
    daemon/
        trigger_watcher.py
```

- Public symbols re-exported from `__init__.py` of each subpackage.
- Private symbols stay module-local, names prefixed `_`.

### 3.2 File Size Limits

| Scope | Soft cap | Hard cap |
|---|---|---|
| Module | 300 lines | 500 lines |
| Function | 30 lines | 50 lines |
| Class | 200 lines | 400 lines |

Exceeding hard cap requires either refactoring or an inline ADR reference.

### 3.3 Cyclomatic Complexity

- Functions: ≤ **10**.
- Classes (sum of methods): ≤ **50**.
- Measured by `ruff` rule `C901`.

## 4. Tests

### 4.1 Test Pyramid

| Layer | Target coverage | Tool |
|---|---|---|
| Unit | **90%+** | pytest |
| Integration | **70%+** | pytest, real SQLite / real filesystem |
| Property | smoke-level on every public API | Hypothesis |
| Mutation | **70%+ mutation kill rate** | mutmut |

### 4.2 Test Naming

`test_<unit>_<scenario>_<expected_result>`.

Examples:
- `test_dedup_key_is_deterministic`
- `test_state_manager_transition_respects_forbidden_rule`
- `test_lock_times_out_when_already_held`

### 4.3 Fixtures

- Shared fixtures in `tests/conftest.py`.
- Sub-package fixtures in `tests/<subpackage>/conftest.py`.
- Prefer parametrized fixtures over duplicate fixtures.
- No reliance on `tmp_path` order across tests.

### 4.4 Test Isolation

- No test may write outside `tmp_path` or `workflow_dir` fixtures.
- No test may import network resources without `@pytest.mark.integration`.
- No test may rely on real broker / data API endpoints without an explicit
  opt-in marker.

## 5. Git Conventions

### 5.1 Commit Messages (Conventional Commits)

```
<type>(<scope>): <subject>

<body>

<footer>
```

Types: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`.

Scope: subpackage or filename without extension.

Examples:
- `feat(dedup): add 5-second window for KIS idempotency`
- `fix(state): atomic rename was using rename not replace on Windows`
- `test(journal): property test for line-atomicity under concurrent append`

### 5.2 Branch Naming

```
<type>/<short-description>
```

Examples:
- `feat/dedup-window`
- `fix/win32-atomic-rename`
- `docs/code-convention`

### 5.3 PR Discipline

- One concern per PR.
- All checks must pass before merge.
- Squash-merge with a single Conventional Commit subject.

## 6. Logging

- Use `structlog` everywhere.
- Bind context with `structlog.contextvars` for workflow_id, task_id, agent.
- Levels: DEBUG (development), INFO (state transitions), WARNING (recoverable),
  ERROR (HITL escalation), CRITICAL (kill-switch).

## 7. Configuration

- All configuration via YAML files under `.workflow/` or pyproject sections.
- No hard-coded secrets, hosts, paths, or magic numbers outside named constants.
- Environment variables permitted for: `CLAUDE_*`, `TELEGRAM_BOT_TOKEN`,
  `TELEGRAM_ALLOWED_USERS`. Never broker credentials (those are sops-managed).

## 8. Security

- ruff `S` rules enforced (bandit).
- No `eval`, `exec`, `pickle.load` on untrusted input.
- No `subprocess` with `shell=True`.
- All file paths validated against allowlist directories.
- `output_secret_filter.py` extended with broker patterns (see `R04-AI-A7`).

## 9. Performance

Performance is **not** a primary criterion (quality is absolute per
`prompt/workflow-coding.md §0.1`). Optimize only when profiling proves a
real bottleneck. Premature optimization is rejected at review.

Exception: trading-critical paths (broker call, KIS dedup) where latency
directly affects fill quality. These paths must be benchmarked and ADR'd.

## 10. Documentation

- Each module has a docstring at the top with: summary, design notes, examples.
- Each public class has a class docstring with: purpose, usage, invariants.
- Each ADR-worthy decision is captured in `architectural-decision-records.md`.
- User-facing behavior changes update `USER-MANUAL-*.md` (stage 03-7).
