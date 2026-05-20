# Code Quality Guide

Quality gates, metrics, and review standards for the KR + US stock AI
investment system. Companion to `code-convention.md` (style) and
`architectural-decision-records.md` (decisions).

Language policy: English-only internal artifact (see ADR-004).

---

## 1. Quality Hierarchy

Per `CLAUDE.md` parent and `prompt/workflow-coding.md §0.1`:

> **Quality is the absolute standard. Speed, token cost, work volume, and
> length limits are completely ignored.**

This guide operationalizes that principle into measurable gates.

## 2. Test Coverage Targets

| Layer | Tool | Target |
|---|---|---|
| Unit | pytest + `pytest-cov` | **90% line coverage** (`fail_under = 90`) |
| Branch | pytest-cov branch mode | **80% branch coverage** |
| Integration | pytest with `@pytest.mark.integration` | **70%** |
| Property | Hypothesis | Smoke on every public API of `engine.*` |
| Mutation | mutmut | **70% kill rate** |

### 2.1 Mutation Testing

```bash
mutmut run
mutmut results
mutmut html  # browse failures
```

A mutation surviving = an untested code path. Target kill rate is per-module,
not project-aggregate. Modules below 70% require an inline ADR explaining
why (e.g., generated code, framework boilerplate).

### 2.2 Property Tests

Every public function with non-trivial logic gets at least one property test
in `tests/property/test_<module>.py`:

```python
from hypothesis import given, strategies as st

@given(
    workflow_id=st.uuids().map(str),
    task_id=st.text(min_size=1, max_size=64).filter(lambda s: s.strip()),
    attempt=st.integers(min_value=1, max_value=10),
    broker=st.sampled_from(["kis", "alpaca", "ibkr", "kiwoom", "ls"]),
)
def test_dedup_key_is_deterministic(workflow_id, task_id, attempt, broker):
    k1 = compute_dedup_key(broker, workflow_id, task_id, attempt)
    k2 = compute_dedup_key(broker, workflow_id, task_id, attempt)
    assert k1 == k2
    assert len(k1) == 16
```

Hypothesis seeds (`@hypothesis.settings(database=...)`) are committed to
`tests/property/.hypothesis/` so regressions reproduce.

## 3. Complexity Limits

| Metric | Limit | Tool |
|---|---|---|
| Cyclomatic complexity (function) | ≤ 10 | ruff `C901` |
| Function length | ≤ 50 lines | manual review |
| Module length | ≤ 500 lines | manual review |
| Class length | ≤ 400 lines | manual review |
| Maximum function arguments | ≤ 6 (use a dataclass for more) | manual review |
| Nesting depth | ≤ 4 | manual review |

Exceeding any limit requires a refactor OR an inline `# ADR-NNN` reference.

## 4. Type Strictness

`mypy --strict` mandatory. Specifically:

- `disallow_untyped_defs = true` — every function must annotate.
- `disallow_incomplete_defs = true` — no partial annotation.
- `check_untyped_defs = true` — body of legacy code still checked.
- `warn_return_any = true` — no implicit `Any` leak.
- `no_implicit_optional = true` — `None` must be explicit in unions.
- `warn_unused_ignores = true` — stale `# type: ignore` flagged.

Use `cast(T, value)` sparingly and with a comment explaining why.

## 5. Pre-Merge Gates

A pull request may be merged only if **all** of the following pass:

1. `ruff check engine tests` — zero warnings.
2. `ruff format --check engine tests` — zero diff.
3. `mypy engine` — zero errors.
4. `pytest -q` — zero failures, coverage `fail_under = 90`.
5. `mutmut run` (delta only) — no regression in kill rate.
6. Property tests pass (`pytest tests/property/`).
7. Reviewer approval (human + `@reviewer` subagent for L2 quality).
8. No new ADRs introduced without entry in
   `architectural-decision-records.md`.
9. No SOT invariant violations (`tests/property/test_concurrency.py` green).
10. Documentation updated for any public API change.

CI enforces 1-6 + 9 automatically. 7-8 + 10 are reviewer-enforced.

## 6. Review Checklist

Reviewers verify the following per PR. The `@reviewer` subagent (parent DNA,
L2 quality) produces a structured report.

### 6.1 Functional Correctness

- [ ] Does the code do what the PR description claims?
- [ ] Are edge cases handled (empty input, None, max size, concurrent access)?
- [ ] Are error paths tested?
- [ ] Are timezone-aware datetimes used (no naive datetimes)?

### 6.2 SOT / RLM Compliance

- [ ] Does this PR write to `state.yaml`? If yes, only via `StateManager`
      and only from the orchestrator?
- [ ] Does this PR touch `journal/*.jsonl`? If yes, append-only via
      `Journal.append`?
- [ ] Does this PR touch `dedup.sqlite`? If yes, only via `DedupManager`?
- [ ] Are RLM pointer files appended (never modified)?
- [ ] Is the lock hierarchy respected (`ADR-008`)?

### 6.3 Security

- [ ] No hard-coded secrets, hosts, or paths.
- [ ] No `subprocess` with `shell=True`.
- [ ] All file paths validated against allowlist.
- [ ] `output_secret_filter` would catch any new secret pattern this code
      could leak.
- [ ] No new SaaS-FLAG endpoint introduced (per `R04-X-saas-flag-inventory`).

### 6.4 Performance

- [ ] No accidental O(n²) over large collections.
- [ ] No synchronous I/O in async code paths.
- [ ] Database queries use prepared statements / parameterized bindings.
- [ ] If a hot path was changed, benchmark numbers are in the PR description.

### 6.5 Maintainability

- [ ] Names read like prose.
- [ ] Functions ≤ 50 lines, classes ≤ 400 lines.
- [ ] Cyclomatic complexity ≤ 10.
- [ ] Module docstring + public API docstrings present.
- [ ] No `# TODO` without an associated issue.

### 6.6 Testability

- [ ] Public functions have unit tests.
- [ ] Property tests cover invariants.
- [ ] No test depends on real network resources without
      `@pytest.mark.integration`.
- [ ] Fixtures live in `conftest.py` and are reused.

### 6.7 Documentation

- [ ] Module docstring summarizes purpose.
- [ ] Public API docstrings include `Args`, `Returns`, `Raises`.
- [ ] ADR added for non-trivial decisions.
- [ ] User-facing change has a draft `@translator` task for Korean copy.

## 7. pACS-Style Quality Scoring

Adapted from parent's L0-L2 verification framework. Applied by `@reviewer`
subagent to each PR.

| Dimension | Weight | Score (0-3) |
|---|---|---|
| **PA1 Correctness** — Does it work? | 0.20 | |
| **PA2 Safety** — SOT/HITL/security preserved? | 0.20 | |
| **PA3 Tests** — Coverage + property + mutation? | 0.15 | |
| **PA4 Style** — Conventions + naming + types? | 0.10 | |
| **PA5 Docs** — Module/class/function docstrings + ADR? | 0.10 | |
| **PA6 Maintainability** — Complexity + cohesion + coupling? | 0.15 | |
| **PA7 Locality** — Anchor ② (local-only) preserved? | 0.10 | |

Weighted sum × 33.33 gives 0-100 score. Merge threshold: **80**. Below 80
requires another iteration.

## 8. Code Smell Catalog

Common smells flagged on review:

- **Shotgun surgery**: a change ripples to 5+ files. Refactor to localize.
- **God class**: any class > 400 lines. Decompose.
- **Long parameter list**: > 6 args. Use a dataclass / pydantic model.
- **Feature envy**: a function uses another class's data more than its own.
- **Primitive obsession**: passing strings where a domain type would clarify.
- **Magic number**: numeric literal without a named constant. Name it.
- **Comment as deodorant**: comment explaining what the code "really does"
  signals unclear code; rename or refactor instead.
- **Dead code**: unreachable or unused. Delete (git remembers).
- **Speculative generality**: abstraction with no concrete second user. Inline.

## 9. Quality Anti-Patterns to Avoid

- **Verification-as-KPI** (Goodhart): chasing schema-pass-rate is not the
  same as chasing PnL. Cross-validate against outcome metrics (per
  `R02-EM-A9`).
- **Self-refine on trading decisions**: forbidden (per `R02-AT-A8`, Huang
  2024 ICLR).
- **LLM seed-based determinism assumption**: forbidden (per `R02-AT-A6`).
- **Single Claude Code session 24h+**: forbidden (per `R02-PI-A7`).
- **Cloud-sync folder SOT**: forbidden (per `R02-AR-A2/A4`).
- **Saga compensation full-recovery assumption**: slippage is real; allow
  for it (per `R02-AT-A6`).
- **Subagent direct messaging**: forbidden by Claude Code isolation
  (per `R02-PI-A2`).

## 10. Continuous Improvement

- **Quarterly review**: each quarter, audit:
  - Coverage trend per module.
  - Mutation kill rate trend.
  - PR review-cycle time.
  - Top 10 churning files.
- **Retro of failures**: every kill-switch trigger, HITL escalation, or
  paper-live divergence > 25% spawns a post-mortem ADR if root cause is
  architectural.
- **Skill listing budget**: review skills annually against the 1% listing
  budget; remove or scope (`paths:`) skills that bloat the catalog.

## 11. Tools Cheat Sheet

```bash
# Linting + formatting
ruff check engine tests
ruff format engine tests

# Type checking
mypy engine

# Tests
pytest -q
pytest -q --cov=engine --cov-report=term-missing
pytest tests/property/ -q

# Mutation
mutmut run
mutmut results
mutmut html

# Full pre-merge bundle (recommended pre-commit hook)
ruff check engine tests \
    && ruff format --check engine tests \
    && mypy engine \
    && pytest -q --cov=engine --cov-fail-under=90
```

CI runs the full bundle on every push to a branch. Reviewer also runs
`@reviewer` subagent and reports pACS score.
