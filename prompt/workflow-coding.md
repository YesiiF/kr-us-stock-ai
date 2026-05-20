---
id: workflow-coding-v1
stage: 03-1
created_at: 2026-05-19
status: draft
source_files:
  - PRD.md
  - prompt/workflow.md
  - prompt/workflow-idea/workflow-idea.md
  - prompt/prd-research/final-research.md
  - prompts/03_workflow_coding/03-0_rationale.md
  - prompts/03_workflow_coding/03-1_infra_design.md
external_references:
  - https://code.claude.com/docs/en/agent-teams
  - https://docs.claude.com/en/docs/claude-code/sub-agents
  - https://docs.claude.com/en/docs/claude-code/hooks
  - https://docs.claude.com/en/docs/claude-code/skills
notes: |
  03-1 specification (12-step sequence: design proposal -> save -> English/translator
  policy reflection -> apply -> senior architect critical reflection -> apply -> ...)
  compressed to single-turn under the 01-3/02 tolerance pattern with user approval.
  D1-D7 provisional recommendations from workflow.md preserved.
language_policy: |
  Internal artifacts (agents, skills, hooks, scripts, verifications) authored in English.
  User-facing reports / alerts / questions authored in Korean.
  Final deliverables (Stage 03-7 manuals) provided as English + Korean pair via
  @translator subagent.
absolute_anchors:
  - quality_absolute
  - sot_rlm_immutable
  - local_execution_immutable
  - approval_before_implementation
saas_flag: false
---

# workflow-coding.md — Infrastructure Build Design

> Design specification for the **execution engine** that drives `prompt/workflow.md`.
> This document is a design specification only; **no source code is written in this turn**.
> Actual implementation is gated by user approval (03-2).

---

## §0. Preamble (Korean — 사용자 진입점)

본 문서는 03 단계의 1차 산출물입니다. **실행 엔진 설계도** 이며, 실제 코드는 다음 turn (03-2) 에서 작성됩니다.

### §0.1 절대 기준 (한국어)

| Anchor | 내용 |
|---|---|
| ① 품질 절대우선 | 속도·토큰 비용 완전 무시. 최종 결과물의 품질·질적 수준이 유일 기준. |
| ② SOT + RLM 불변 | 단일 파일 SOT + 계층적 메모리 + RLM 패턴 절대 유지. 다수 에이전트 동시 작동 시 데이터 불일치 없어야 함. |
| ③ 로컬 실행 불변 | 모든 구성은 사용자 PC 에서 자동 실행 전제. |
| ④ 승인 후 구현 | 본 turn 은 설계만. 실제 코드 작성·파일 생성은 03-2 부터. |

### §0.2 언어 정책 (한국어)

- **내부 산출물** (agents, skills, hooks, scripts, task verification, ADR, code conventions) = **영어**.
- **사용자 대면** (보고서, 알림, 질문, 메뉴얼) = **한국어**.
- **최종 산출물** (사용자 메뉴얼 / 자식 시스템 md 문서, 03-7) = 영어 원본 + 한국어 번역 쌍.
- **한국어 번역 서브에이전트** (`@translator`) 가 모든 사용자 노출 산출물의 번역을 책임.

이유: (1) 토큰 효율 — 한국어는 영어 대비 2-3× 소비 / (2) 정확도 — LLM 주 학습 언어 = 영어 / (3) 일관성 — 영어 프롬프트의 해석 모호성이 낮음.

### §0.3 본 문서의 사용법

| 독자 | 진입점 |
|---|---|
| Claude Code (03-2 구현 실행자) | §1-§14 영어 본문 — 설계 명세 |
| 사용자 (검토자) | §0 Preamble (한국어) + §15 한국어 요약 |
| 미래 유지보수자 | §13 ADR (Architectural Decision Records) + §14 code-quality-guide |

---

## §1. Architecture Overview

### §1.1 The Execution Engine — Why?

Per `03-0_rationale.md`: Approach A (PRD → workflow.md → ad-hoc Claude execution) loses 200+ deterministic judgments to LLM hallucination across 38-55 sessions. Approach B (PRD → workflow-coding.md → Execution Engine → workflow.md) routes these judgments through deterministic Python scripts, leaving only creative code generation to the LLM.

**P1 Principle (Priority 1 Hallucination Prevention)**: Repeatedly-100%-accurate work is never delegated to the LLM.

### §1.2 Five-Layer Architecture (extends `workflow.md §0.3`)

```
L0. Dashboard UI Layer        Streamlit (Phase 1) -> NiceGUI (Phase 2-3)
                              D1 provisional: Streamlit. User entry point.
                              Read-only on SOT + atomic HITL rename only.

L1. Daemon Layer              NSSM / launchd / systemd unit
                              market monitor, trigger watcher, order router,
                              MCP supervisor, heartbeat, dashboard backend.

L2. Orchestrator Layer        Centralized — workflow.md sole SOT writer.
                              Spawns Claude Code subprocess per task
                              (fresh session, no 24h+ continuation).

L3. Specialist Subagents      ~10 named subagents (PRD §6.3).
                              Isolated context, summary-only return.

L4. /fork-session             Scenario branching (4-replay, multi-broker test).
                              Sequential execution, max 2 concurrent.
```

### §1.3 The Engine Components (deterministic, scripted)

| Component | Type | Purpose | LOCAL |
|---|---|---|---|
| `engine/workflow_engine.py` | Python CLI | Next-step query, dispatch lookup, state transitions | [LOCAL-OK] |
| `engine/run_verification.py` | Python CLI | V0-V5 validation runner per task | [LOCAL-OK] |
| `engine/validate_step_outputs.py` | Python CLI | Output file existence + schema check | [LOCAL-OK] |
| `engine/state_manager.py` | Library | `state.yaml` atomic writer (Orchestrator only) | [LOCAL-OK] |
| `engine/dedup_manager.py` | Library | KIS dedup SQLite WAL 5s window | [LOCAL-OK] |
| `engine/hitl_resolver.py` | Library | 5-channel HITL atomic rename | [LOCAL-OK] |
| `engine/circuit_breaker.py` | Library | Per-broker / per-API circuit state | [LOCAL-OK] |
| `engine/saga.py` | Library | Compensation transaction support | [LOCAL-OK] |
| `engine/rlm/recursive_loader.py` | Library | RLM (Recursive Language Model) memory pointer chain | [LOCAL-OK] |
| `engine/sot/single_writer_lock.py` | Library | File-lock (`portalocker` + SQLite WAL) | [LOCAL-OK] |
| `engine/tdd/test_harness.py` | Library | Pytest harness with property + mutation hooks | [LOCAL-OK] |
| `engine/translator/translator_agent.py` | Subagent runtime | Glossary-based EN -> KO translation | [LOCAL-OK] |
| `engine/dashboard/streamlit_app.py` | Streamlit app | L0 entry point | [LOCAL-OK] |
| `engine/daemon/trigger_watcher.py` | Daemon | Polls `.workflow/triggers/` (1s) | [LOCAL-OK] |
| `engine/daemon/health_monitor.py` | Daemon | 5min heartbeat → Telegram | [LOCAL-PARTIAL] |

### §1.4 SOT (Single Source of Truth) Topology

```
.workflow/
├── state.yaml                       # FSM control plane (Orchestrator only)
├── transitions.yaml                 # Forbidden transitions
├── step-registry.yaml               # Step -> {agent, verification, output_path}
├── agent-dispatch-map.yaml          # Skill/task -> subagent mapping
├── outputs/                         # Data plane
├── checkpoints/                     # Phase snapshots
├── journal/{date}.jsonl             # Append-only decision log
├── tick-cache/                      # Parquet
├── filings/                         # Raw blob
├── fundamentals.sqlite              # XBRL parsed
├── metrics.sqlite                   # 36 metrics
├── dedup.sqlite                     # KIS WAL 5s
├── triggers/                        # Dashboard -> daemon
├── hitl/                            # 5-channel resolution
│   ├── pending/req-{uuid}.json
│   ├── approved/req-{uuid}.json
│   └── rejected/req-{uuid}.json
├── dlq/                             # Failed tasks
├── rlm/                             # RLM pointer chain (recursive memory)
│   ├── pointers/{session_id}.yaml
│   ├── archives/{session_id}/
│   └── index.sqlite
└── snapshots/                       # PreCompact + SessionEnd dumps
```

**Single-Writer Discipline**:
- **`state.yaml`**: Orchestrator (L2) only. Atomic rename via temp file + `os.rename`.
- **`dedup.sqlite`**: L1 daemon order router only.
- **`hitl/{approved,rejected}/`**: First responder (dashboard / CC / Telegram / win11toast / SMTP) via atomic rename.
- **`journal/*.jsonl`**: Append-only by all subagents (line-by-line, `O_APPEND` flag).
- **`outputs/*`**: Per-task subagent writes its own file under `outputs/{task_id}-*.{ext}`. No file shared by multiple agents.

### §1.5 RLM (Recursive Language Model) Pattern

Inherited from parent AgenticWorkflow. The RLM pattern preserves context across sessions / `/clear` events / PreCompact events without loading the entire history.

**Mechanism**:
1. Each session writes a pointer file `rlm/pointers/{session_id}.yaml` summarizing key artifacts (file paths + 1-line description).
2. New session on start: `restore_context.py` (parent hook reuse) loads the most recent pointer chain, NOT the full history.
3. Knowledge Archive (parent pattern) emits an incremental snapshot at every `Stop` event.
4. RLM index `rlm/index.sqlite` allows fast lookup: `latest_for_workflow(workflow_id)`, `pointer_chain(session_id)`.

**Invariants**:
- The pointer chain MUST always resolve (no dangling pointers).
- Pointer files are append-only; existing pointers never rewritten.
- A new session NEVER reads the full prior transcript — only the pointer chain summary.

### §1.6 Diagram — Request Flow

```
[ User clicks dashboard button ]
        |
        v
[ L0 Streamlit ] writes .workflow/triggers/{ts}-{skill}.json (atomic rename)
        |
        v
[ L1 daemon trigger_watcher ] polls 1s, picks up file
        |
        v
[ engine/workflow_engine.py next-step ] reads state.yaml -> {step, action}
        |
        v
[ engine/workflow_engine.py get-dispatch <step> ] reads agent-dispatch-map.yaml
        |
        v
[ L2 Orchestrator subprocess: claude-code -p "..." ] fresh session
        |
        v
[ L3 Subagent ] executes, writes outputs/{task}-*.* + journal append
        |
        v
[ engine/run_verification.py --step <n> ] V0-V5 checks
        |
        v
[ engine/validate_step_outputs.py --step <n> ] file existence + schema
        |
        v
[ Orchestrator ] state.yaml atomic transition (e.g., PENDING -> ORDERED)
        |
        v
[ Optional: HITL request -> 5-channel resolver -> atomic approved/rejected rename ]
        |
        v
[ Orchestrator ] journal append + dashboard refresh signal
```

---

## §2. Teammate Composition

Teammates are virtual agents the Orchestrator spawns. Composition is determined by analyzing `workflow.md` Phase 0-6 (26 tasks).

### §2.1 Subagent Roster (English-only definitions in `.claude/agents/`)

Inherited from parent + new for this child system:

| ID | Role | Source | Trigger |
|---|---|---|---|
| `kr-data-fetcher` | Fetch KR EOD / KIS quote / DART filings | New | Phase 1 |
| `us-data-fetcher` | Fetch US EOD / SEC EDGAR / FMP / Finnhub | New | Phase 1 |
| `kr-fundamentals` | DART XBRL parser | New | Phase 1 |
| `us-fundamentals` | SEC EDGAR XBRL parser | New | Phase 1 |
| `macro-fetcher` | FRED / BOK ECOS / VIX | New | Phase 1 |
| `thesis-synthesizer` | LLM-driven thesis from data | New | Phase 2 |
| `risk-sizer` | Kelly / fixed-fractional / vol-target | New | Phase 2 |
| `regime-classifier` | sklearn isolation forest + CUSUM | New | Phase 2 |
| `kr-order-router` | KIS / 키움 / LS order placement | New | Phase 3 (HITL mandatory) |
| `us-order-router` | Alpaca / IBKR order placement | New | Phase 3 (HITL mandatory) |
| `kr-bracket-simulator` | TP/SL simulation (KIS lacks native) | New | Phase 3 |
| `journal-committer` | SOT writer for journal/*.jsonl | New | Phase 4 |
| `cost-tracker` | LLM + broker fee + data API cost aggregation | New | Phase 4 |
| `metric-updater` | metrics.sqlite live update | New | Phase 4 |
| `dashboard-html-generator` | nightly HTML | New | Phase 4 |
| `kill-switch-monitor` | Daemon trigger + state.yaml mutation | New | Phase 5 |
| `replay-runner` | 4-scenario replay | New | Phase 6 |
| `secret-rotator` | Quarterly rotation runbook | New | Phase 6 |
| `dr-mock-drill-runner` | RPO/RTO mock drill | New | Phase 6 |
| `promotion-gate-checker` | Phase 1/2/3 promotion criteria | New | Phase 6 |
| **`@translator`** | **EN -> KO translation (glossary-based)** | **Parent DNA (extended)** | **All user-facing deliverables** |
| `@reviewer` | Adversarial review, L2 quality | Parent DNA | Critical sections |
| `@fact-checker` | Claim-by-claim verification | Parent DNA | External claims |

### §2.2 The `@translator` Subagent (NEW for child system)

**Mandate**: Every user-facing deliverable is produced as `<original_en>` + `<translated_ko>` pair.

| Trigger | Action |
|---|---|
| Stage 03-7 manuals (README, ARCHITECTURE, USER-MANUAL) | EN written first, KO translation appended below or in sibling file |
| Workflow execution alerts (Telegram, dashboard banner) | KO output, but the underlying skill prompt remains EN |
| Replay reports / cost reports | EN body + KO summary at top |
| Error messages (HITL queue cards) | KO surface, EN trace in expanded view |

**Glossary**: Inherited from `translations/glossary.yaml` (parent). Extended with trading-specific terms (e.g., "체결" = fill, "손절" = stop-loss, "공매도" = short-selling).

**SOT integration**: Translation is NEVER a SOT writer — it produces sibling files under `outputs/{task}-{ext}.ko.md` etc.

### §2.3 Orchestrator — `agentic-orchestrator`

Single Centralized Orchestrator (per `R02-AT-A3` 4/5 consensus, Swarm rejected). Lives as the L2 Claude Code subprocess spawned by L1 daemon.

Responsibilities:
- Read `step-registry.yaml` → identify subagent for current task.
- Spawn subagent via Claude Code `Agent` tool (isolated context).
- Receive summary back, write to `outputs/` and `journal/`.
- Atomically transition `state.yaml` (single-writer).
- On failure: invoke saga compensation, escalate HITL, or kill-switch.

Never spawns multiple writers to the same SOT file.

### §2.4 Agent Teams — when used

Agent Teams (Claude Code's experimental multi-agent feature) is **NOT used as a 24/7 production backbone** (per `R02-PI-A2` EXPERIMENTAL + lead SPOF concern).

Used only for:
- 4-scenario replay (sequential within a single team, max 2 concurrent forks).
- multi-judge verification in BR-5/BR-4 (3 judges in different families — Anthropic + Qwen3 + Llama 3.1).

Fallback when teams fail: Orchestrator sequentially invokes each subagent and reconciles results.

### §2.5 Fork (`/fork-session`) — Purpose

Per `R03-OC-A4`:
- Scenario branching for 4-replay (GFC, COVID, 2022 bear, JPY carry 2024).
- Multi-broker dry-run (Phase 3 only): same thesis routed through KIS-paper and Alpaca-paper concurrently to compare slippage.

Rule: maximum 2 concurrent forks (5-15% failure rate per `R02-LM-A4`). Sequential preferred.

---

## §3. Skills & Hooks Catalog

### §3.1 Hooks (`.claude/hooks/scripts/`) — English internal logic

Parent hooks inherited (13) + 5 new for this child system:

| Hook event | Script | Role | Origin |
|---|---|---|---|
| `SessionStart` | `restore_context.py` | RLM pointer + index | Parent |
| `SessionEnd` | `save_context.py` | Full snapshot | Parent |
| `PreCompact` | `save_context.py` | Pre-compaction dump | Parent |
| `Stop` | `generate_context_summary.py` | Incremental snapshot | Parent |
| `PostToolUse` (9 tools) | `update_work_log.py` | Work log | Parent |
| `PostToolUse` (Bash, Read) | `output_secret_filter.py` (extended +8 broker patterns) | Secret detection | Parent + extended |
| `PostToolUse` (Edit, Write) | `security_sensitive_file_guard.py` | Sensitive file warning | Parent |
| `PreToolUse` (Bash) | `block_destructive_commands.py` (extended +Gemini detect) | Destructive cmd block | Parent + extended |
| `PreToolUse` (Edit, Write) | `predictive_debug_guard.py` | Risky file warning | Parent |
| `Setup --init` | `setup_init.py` (extended: disk/RAM/GPU detect) | Infra health | Parent + extended |
| `Setup --maintenance` | `setup_maintenance.py` | Periodic health | Parent |
| **New** `PreToolUse` (Bash) | `block_gemini_cli.py` | Gemini ToS guard | NEW |
| **New** `PreToolUse` (Bash) | `block_api_key_envvars.py` | API key envvar guard | NEW |
| **New** `PreToolUse` (Edit, Write) | `block_cloud_sync_sot.py` | OneDrive/iCloud SOT block | NEW |
| **New** `PostToolUse` (Bash) | `kis_dedup_check.py` | KIS dedup InFlightUnknown detection | NEW |
| **New** `PostToolUse` (Bash) | `broker_circuit_breaker.py` | Circuit OPEN on error_rate_5m > 30% | NEW |
| **New** `PreToolUse` (mcp_tool) | `kr_order_router_hitl.py` | KR order HITL gate | NEW |
| **New** `PreToolUse` (mcp_tool) | `us_order_router_hitl.py` | US order HITL gate | NEW |

**Hook contract** (PRD §7.1):
- `command/http/mcp_tool` default **600s** timeout.
- `prompt` 30s; `agent` 60s; `UserPromptSubmit` forced to 30s.
- `exit 0` = JSON parse; **`exit 1` = silent ignore (Unix-inverted, important pitfall)**; `exit 2` = blocking + stderr feedback.

### §3.2 Skills (`.claude/skills/`)

#### §3.2.1 L2 General-purpose (9)

| Skill | Path | Purpose |
|---|---|---|
| `sot-writer` | `.claude/skills/sot-writer/` | Atomic file rename + journal append |
| `journal-committer` | `.claude/skills/journal-committer/` | Append-only JSONL + metrics.sqlite |
| `secret-scanner` | `.claude/skills/secret-scanner/` | Pre-output secret filter (parent extended) |
| `position-sizer` | `.claude/skills/position-sizer/` | Kelly / fixed / vol-target |
| `regime-classifier` | `.claude/skills/regime-classifier/` | sklearn |
| `kis-dedup-checker` | `.claude/skills/kis-dedup-checker/` | SQLite WAL 5s window |
| `replay-runner` | `.claude/skills/replay-runner/` | 4-scenario replay engine |
| `multi-judge` | `.claude/skills/multi-judge/` | LLM family-separated judging |
| `cost-tracker` | `.claude/skills/cost-tracker/` | LLM + fees aggregation |

#### §3.2.2 L3 Domain-specific (12 priority for Phase 2)

| Skill | `disable-model-invocation` |
|---|---|
| `kr-order-router` | **true** (HITL mandatory) |
| `us-order-router` | **true** |
| `kr-bracket-simulator` | false |
| `kr-fundamentals-fetcher` | false |
| `us-fundamentals-fetcher` | false |
| `kr-macro-fetcher` | false |
| `us-macro-fetcher` | false |
| `tax-account-locator-kr` (round-05 dep) | false |
| `tax-account-locator-us` (round-05 dep) | false |
| `paper-trader` | false |
| `kill-switch-trigger` | false |
| `dr-mock-drill-runner` | false |

#### §3.2.3 Skill operating constraints (per `R02-PI-A5`)

- Listing budget **1%** — `paths:` scoping mandatory.
- Body **5K tokens / skill**, **25K total cap**.
- All skills authored in English (frontmatter + body).
- Korean translation produced by `@translator` only at deliverable boundary (Stage 03-7).

### §3.3 Slash Commands (`.claude/commands/`)

L4 commands (14, all English internal, Korean output via @translator):

```
/install              ← Setup init (extends parent)
/maintenance          ← Periodic health (parent)
/02-prd-finalize      ← User self-assessment 12-item form
/03-workflow-generate ← Calls parent's workflow-generator skill
/04-paper-trade-start
/05-live-promote
/06-replay-quarterly
/07-secret-rotate     ← Plus /07-secret-rotate --emergency
/08-dr-mock-drill
/09-kill-switch-test
/10-ultrareview       ← Parent reused
/11-cost-report
/12-paper-vs-live-divergence
/start                ← NEW: natural-language entry router (Stage 03-6)
```

---

## §4. Task Verification — V0 to V5 + TDD

### §4.1 V0-V5 Layers (per `R03-VQ-A1`)

| Layer | Method | Tool |
|---|---|---|
| V0 Lint | Syntax / type | ruff / mypy / yamllint / jsonschema-cli |
| V1 Schema | JSON Schema / YAML | `jsonschema` python lib / `cuelang` |
| V2 Rule | YAML rule expressions | OPA or in-house evaluator |
| V3 Smoke | Pytest fixtures | `pytest` |
| V4 LLM Judge | Family-separated | Anthropic + Qwen3-32B local + Llama 3.1 70B |
| V5 HITL | 5-channel (PRD §10.5.3 + workflow §11) | dashboard / CC / Telegram / win11toast / SMTP |

### §4.2 BR-1 to BR-5 Risk Mapping (Balanced default)

| BR | V0 | V1 | V2 | V3 | V4 | V5 |
|---|---|---|---|---|---|---|
| BR-5 (large live / irreversible) | ✓ | ✓ | ✓ | ✓ | ✓ multi-judge | **MANDATORY** |
| BR-4 (small live) | ✓ | ✓ | ✓ | ✓ | ✓ single judge | **MANDATORY** |
| BR-3 (paper) | ✓ | ✓ | ✓ | sampling 0.20 | sampling 0.20 | escalation only |
| BR-2 (notify) | ✓ | ✓ | — | — | — | — |
| BR-1 (read) | ✓ | — | — | — | — | — |

### §4.3 TDD Discipline

Per `03-1` anchor "각 기능마다 TDD 테스트 검증 필수":

```
project_root/tests/
├── unit/                            # 1 test file per src module
├── integration/                     # Cross-module tests
├── property/                        # Hypothesis (sticky assumptions)
├── mutation/                        # mutmut (kill rate >=70%)
├── replay/                          # 4-scenario replay datasets
└── fixtures/                        # Synthetic + real-anonymized data
```

**Conventions**:
- One test file per source module (`tests/unit/test_<module>.py`).
- TDD red-green-refactor cycle for every new function before commit.
- `engine/tdd/test_harness.py` automates: collect tests → run → emit pACS-style score.
- CI hook: `PreCommit` runs `pytest -q` + ruff. Failure = exit 2.

**Test naming**:
- `test_<unit>_<scenario>_<expected>` (e.g., `test_dedup_within_window_returns_false`).

**Property test seeds** for KIS dedup edge case:
```python
@hypothesis.given(
    workflow_id=st.uuids(),
    task_id=st.text(min_size=1, max_size=64),
    attempt=st.integers(min_value=1, max_value=10),
)
def test_dedup_key_is_deterministic(workflow_id, task_id, attempt):
    k1 = _dedup_key(workflow_id, task_id, attempt, "kis")
    k2 = _dedup_key(workflow_id, task_id, attempt, "kis")
    assert k1 == k2
    assert len(k1) == 16
```

### §4.4 Continuous Verification

| Trigger | Verification |
|---|---|
| Per task completion | V0-V5 per BR (table above) |
| Per phase transition | `engine/validate_step_outputs.py` |
| Per workflow run end | `engine/run_verification.py --full` |
| Quarterly | `/06-replay-quarterly` (4 scenarios) |
| Quarterly | `/08-dr-mock-drill` (RPO/RTO) |

---

## §5. SOT Implementation (Single Writer + WAL)

### §5.1 `state.yaml` — Atomic single-writer

```python
# engine/state_manager.py (illustrative)
import yaml, os, tempfile, portalocker
from pathlib import Path

class StateManager:
    """L2 Orchestrator-only writer. Single producer enforced via file lock."""

    def __init__(self, path: Path):
        self.path = path
        self.lock_path = path.with_suffix(".lock")

    def transition(self, new_state: dict) -> None:
        with portalocker.Lock(self.lock_path, timeout=10):
            # 1. Write to temp
            tmp = self.path.with_suffix(".tmp")
            with tmp.open("w", encoding="utf-8") as f:
                yaml.safe_dump(new_state, f, sort_keys=False, allow_unicode=True)
                f.flush()
                os.fsync(f.fileno())
            # 2. Atomic rename (POSIX atomic on same filesystem)
            os.replace(tmp, self.path)

    def read(self) -> dict:
        with self.path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
```

**Forbidden**: Any non-Orchestrator process attempting to write `state.yaml` is blocked by the file lock + a `block_sot_write.py` PreToolUse hook on `.workflow/state.yaml`.

### §5.2 `dedup.sqlite` — KIS dedup WAL 5s

```sql
CREATE TABLE dedup (
    key TEXT PRIMARY KEY,           -- sha256(broker|workflow_id|task_id|attempt)[:16]
    created_at REAL NOT NULL,
    response_json TEXT,             -- NULL = InFlightUnknown
    broker TEXT,
    workflow_id TEXT,
    task_id TEXT,
    attempt INTEGER
);
CREATE INDEX idx_created_at ON dedup(created_at);
PRAGMA journal_mode = WAL;
PRAGMA synchronous = FULL;          -- trading SOT, safety over speed
```

```python
# engine/dedup_manager.py
class DedupManager:
    DEDUP_WINDOW_SECONDS = 5

    def check_and_record(self, key: str) -> tuple[bool, dict | None]:
        """Returns (is_new, cached_response).
        is_new=True means caller should call broker.
        is_new=False with cached_response=None means InFlightUnknown -> HITL."""
        now = time.time()
        cur = self.conn.execute(
            "SELECT response_json FROM dedup WHERE key=? AND created_at > ?",
            (key, now - self.DEDUP_WINDOW_SECONDS)
        )
        row = cur.fetchone()
        if row is None:
            self.conn.execute(
                "INSERT INTO dedup (key, created_at) VALUES (?, ?)",
                (key, now)
            )
            self.conn.commit()
            return (True, None)
        cached = json.loads(row[0]) if row[0] else None
        return (False, cached)

    def save_response(self, key: str, response: dict) -> None:
        self.conn.execute(
            "UPDATE dedup SET response_json=? WHERE key=?",
            (json.dumps(response), key)
        )
        self.conn.commit()
```

### §5.3 `journal/*.jsonl` — Append-only

```python
# engine/journal.py
class Journal:
    def append(self, event: dict) -> None:
        line = json.dumps(event, ensure_ascii=False, sort_keys=True)
        path = self.dir / f"{date.today().isoformat()}.jsonl"
        with path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
```

`O_APPEND` flag ensures atomic write of lines up to OS page size; no separate lock needed for multi-writer append.

### §5.4 `hitl/` — 5-channel atomic resolution

```python
# engine/hitl_resolver.py
class HitlResolver:
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

    def request(self, req_id: str, payload: dict, timeout_seconds: int) -> str:
        path = self.dir / self.PENDING / f"{req_id}.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, sort_keys=True))
        # Emit alerts in parallel: dashboard refresh, Telegram, win11toast, SMTP fallback
        return req_id

    def resolve(self, req_id: str, action: str, by: str) -> bool:
        """First responder wins (atomic file rename)."""
        src = self.dir / self.PENDING / f"{req_id}.json"
        if not src.exists():
            return False  # Already resolved
        dst_dir = self.dir / (self.APPROVED if action == "approve" else self.REJECTED)
        dst_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.replace(src, dst_dir / src.name)  # POSIX atomic
            with (dst_dir / src.name).open("a", encoding="utf-8") as f:
                f.write(f"\n# resolved_by={by} action={action} ts={time.time()}\n")
            return True
        except OSError:
            return False  # Race lost
```

---

## §6. RLM (Recursive Language Model) Pattern

### §6.1 Pointer Chain

```yaml
# rlm/pointers/{session_id}.yaml
session_id: 2026-05-19T15:30:00Z-orch-001
parent_pointer: 2026-05-19T15:00:00Z-orch-000.yaml
workflow_id: kr-us-eod-2026q2
phase: implementation
key_artifacts:
  - path: outputs/thesis-kr-2026-05-19.yaml
    role: thesis_input
    hash: sha256:abc...
  - path: outputs/orders-kr-2026-05-19.yaml
    role: order_decision
    hash: sha256:def...
summary: |
  Spawned kr-order-router with thesis 5 picks. 3 approved by user via dashboard,
  2 rejected. KIS dedup confirmed all 3 orders unique. State transitioned
  PENDING -> ORDERED -> FILLED for all 3.
next_session_hint: |
  Phase 4 post-trade: journal-committer + cost-tracker + nightly HTML.
```

### §6.2 Recursive Loader

```python
# engine/rlm/recursive_loader.py
class RecursiveLoader:
    def load_chain(self, session_id: str, max_depth: int = 10) -> list[dict]:
        """Load pointer chain in reverse-chronological order.
        Never reads full transcripts — only the summary fields."""
        chain = []
        current = session_id
        for _ in range(max_depth):
            ptr_path = self.dir / f"{current}.yaml"
            if not ptr_path.exists():
                break
            ptr = yaml.safe_load(ptr_path.read_text(encoding="utf-8"))
            chain.append(ptr)
            current = ptr.get("parent_pointer")
            if not current:
                break
        return chain
```

### §6.3 Knowledge Archive Integration

`generate_context_summary.py` (parent hook) on `Stop` event:
1. Reads session's tool calls, outputs created.
2. Distills into RLM pointer YAML.
3. Writes to `rlm/pointers/{session_id}.yaml`.
4. Updates `rlm/index.sqlite` (workflow_id, session_id, parent_pointer, created_at).

**Invariants**:
- Existing pointers NEVER rewritten (append-only via new pointer file).
- Pointer chain MUST resolve (`block_dangling_pointer.py` test in CI).
- Index SQLite reads are read-only by all but the archive hook.

---

## §7. Fallback Paths

### §7.1 Per-Failure-Mode Fallbacks

| Failure | Primary | Fallback 1 | Fallback 2 | Final |
|---|---|---|---|---|
| Agent teams collapse | Orchestrator sequential invocation | — | — | Manual user trigger |
| Teammate unresponsive | Retry 3× backoff (5/15/60s) | Sibling subagent | DLQ + Telegram | Kill-switch |
| Subscription CLI break (Codex) | Anthropic only | Local LLM (Qwen3-32B) | Manual review | Stop workflow |
| Subagent infinite loop | Bounded retry (ULW I-3) | Timeout 600s | DLQ + journal | Kill-switch |
| SOT lock timeout 10s | Retry 2× | Manual lock-clear with audit | DLQ | HITL escalation |
| Dashboard crash | CLI fallback (`/start` slash command) | — | — | Daemon-only mode |
| Telegram CN block | win11toast + SMTP | ntfy self-host | — | Local-only |
| Anthropic API 5xx | Retry 3× | Codex fallback (option A) | Qwen3-32B (BR <= 3) | Stop on BR >= 4 |
| Daemon dead | Auto restart (NSSM/launchd) | Manual user | — | Telegram alert |
| State.yaml corruption | Read latest snapshot | Manual restore | — | Recovery runbook |
| HITL timeout (BR-5) | Auto-cancel | journal log | Alert all channels | — |

### §7.2 Saga Compensation

Per `R03-SR-A6` — partial recovery with explicit slippage limits.

```python
# engine/saga.py
class Saga:
    def __init__(self):
        self.steps: list[tuple[Callable, Callable]] = []  # (forward, compensation)

    def execute(self):
        completed = []
        try:
            for fwd, comp in self.steps:
                fwd()
                completed.append(comp)
        except Exception as e:
            # Rollback in reverse
            for comp in reversed(completed):
                try:
                    comp()
                except Exception as ce:
                    # Compensation failure -> HITL mandatory
                    self._escalate(ce)
                    break
            raise
```

Slippage limit: compensation cannot guarantee full recovery (per `R02-AT-A6`). Compensation = "attempt to undo"; final reconciliation may require HITL.

---

## §8. Concurrency Safety — "Multi-agent simultaneous operation without data inconsistency"

### §8.1 Threats and Mitigations

| Threat | Mitigation |
|---|---|
| Two writers to `state.yaml` | Single-writer (Orchestrator only) + file lock (`portalocker`) + atomic rename |
| Multi-process append to `journal/*.jsonl` | `O_APPEND` flag (POSIX-atomic for line writes ≤ page size) |
| Concurrent KIS order placement | SQLite WAL + deterministic key + 5s window |
| HITL race (dashboard vs Telegram) | First-responder wins via atomic file rename |
| RLM pointer rewrite | Append-only (new files, never modify existing) |
| Subagent shared mutable state | Each subagent writes its own `outputs/{task_id}-*.{ext}` (no shared file) |
| `/fork-session` simultaneous outputs | Each fork writes to `outputs/forks/{fork_id}/` namespace |

### §8.2 Lock Hierarchy (to prevent deadlock)

```
state.yaml lock (10s timeout)
    > dedup.sqlite WAL (auto)
        > journal/*.jsonl (O_APPEND, no lock)
            > outputs/*.* (per-task, no lock)
                > hitl/*/req-*.json (atomic rename, no lock)
                    > rlm/pointers/*.yaml (append-only via new file)
                        > rlm/index.sqlite (read-mostly, WAL)
```

Lock acquisition order is strict (top-down). Releasing always happens in reverse order.

### §8.3 Verification

`tests/property/test_concurrency.py` uses Hypothesis to stress:
- 100 concurrent journal appends → no torn lines.
- 50 concurrent dedup inserts on same key → exactly 1 succeeds.
- Orchestrator + dashboard concurrent HITL resolve → first wins, second returns False.

---

## §9. Language Policy Implementation

### §9.1 English-internal artifacts

All under `.claude/agents/`, `.claude/skills/`, `.claude/hooks/scripts/`, `.claude/commands/`, `engine/**/*.py`, `contracts/**/*.{schema.json,rules.yaml,judge.yaml}`, `tests/**/*.py`.

Linter rule (`.claude/hooks/scripts/check_language_policy.py` — PreCommit):
- Detects Korean characters in `.py`, `.json`, `.yaml` files under above paths.
- Exit 2 if found (with exemption list: docstring `# ko:` blocks allowed for translation glossary).

### §9.2 Korean user-facing surfaces

| Surface | Source | Mechanism |
|---|---|---|
| Dashboard banners | `engine/dashboard/streamlit_app.py` Korean strings | Direct Korean |
| Telegram messages | Template files `templates/telegram/*.ko.txt` | Direct Korean |
| win11toast titles/bodies | `templates/desktop/*.ko.txt` | Direct Korean |
| Nightly HTML report | Generated EN, translated by `@translator` to KO | Pair |
| HITL queue cards | EN trace + KO summary | Pair |
| Cost report | EN body + KO TL;DR | Pair |

### §9.3 `@translator` Workflow

```yaml
# .claude/agents/translator.md (English internal)
---
name: translator
description: |
  English-to-Korean translator for user-facing deliverables.
  Uses translations/glossary.yaml for terminology consistency.
  Built-in self-review for quality.
tools: [Read, Write, Glob, Grep, Edit]
---

You are a translator agent. Apply the following protocol:
1. Read source file (English).
2. Look up technical terms in translations/glossary.yaml.
3. Produce Korean translation as sibling file `<source>.ko.<ext>`.
4. Run self-review: each Korean paragraph back-translated to English (mental check) — flag drift.
5. Emit translation + drift report.
```

Translator NEVER modifies source files (read-only on source).

### §9.4 Glossary

`translations/glossary.yaml` extended with trading terms:

```yaml
trading:
  체결: fill
  손절: stop-loss
  익절: take-profit
  공매도: short-selling
  지정가: limit-order
  시장가: market-order
  주문: order
  포지션: position
  잔고: balance
  대시보드: dashboard
  자율성: autonomy
  검증: verification
  ...
```

---

## §10. Code Quality Evaluation Files

Per `03-1` requirement — three reference documents authored once, referenced continuously.

### §10.1 `code-convention.md` (English)

Project root or `docs/`. Topics:
- Python style (PEP 8 + ruff + black settings).
- Type hints mandatory for public functions.
- Docstring format (Google style).
- Imports ordering (stdlib / third-party / local).
- Async usage (asyncio only for I/O bound).
- File naming (`snake_case` for modules, `PascalCase` for classes).
- Test naming (`test_<unit>_<scenario>_<expected>`).
- Commit message convention (Conventional Commits).
- Branch naming (`feature/`, `fix/`, `chore/`).

### §10.2 `architectural-decision-records.md` (English)

ADR format (Michael Nygard pattern):

```markdown
# ADR-001: Centralized Orchestrator over Swarm

Date: 2026-05-19
Status: Accepted
Context: Multi-agent coordination for trading workflow.
Decision: Centralized orchestrator per R02-AT-A3 (Swarm rejected 4/5).
Consequences: + Predictable SOT writer. + Sequential reasoning.
              - Single point of orchestration failure (mitigated by daemon supervisor).

# ADR-002: SQLite WAL for KIS Dedup
...

# ADR-003: Streamlit for Phase 1 Dashboard (D1 provisional)
...

# ADR-004: English-Internal + Korean-User Language Split
...

# ADR-005: RLM Pointer Chain over Full Transcript Loading
...

# ADR-006: 5-Channel HITL with First-Responder-Wins
...

# ADR-007: 4-Scenario Quarterly Replay (GFC/COVID/2022/JPY)
...
```

Each ADR includes:
- Status: Proposed / Accepted / Deprecated / Superseded
- Context
- Decision
- Consequences (positive + negative)
- Alternatives considered
- Source citation (e.g., `R02-AT-A3`)

### §10.3 `code-quality-guide.md` (English)

Topics:
- pACS (parent: PA1-PA7 + L0) — applied to subagent output quality.
- Test coverage targets (unit 90%+, integration 70%+, mutation 70%+).
- Cyclomatic complexity limits (functions ≤ 10, classes ≤ 50).
- File length limits (modules ≤ 500 lines, functions ≤ 50 lines).
- Documentation requirements (every public API docstring + example).
- Code review checklist (security, performance, maintainability, testability).
- Pre-merge gates (ruff pass, mypy pass, pytest pass, coverage ≥ threshold).

---

## §11. Critical Reflection — Senior Architect Lens

Per `03-1` reflection prompt — examine the three principles:

### §11.1 Principle 1: Understand User Intent

| Check | Status |
|---|---|
| Goal (one-sentence) | "Build local KR+US stock AI investment automation with dashboard UI" — clear. |
| Constraint identification | Local-only (anchor ②), SOT/RLM (anchor SOT), English-internal (lang policy), Approval-required (anchor ③). |
| Change classification | New feature (child system from parent agentic-workflow-automation framework). |

### §11.2 Principle 2: Impact Analysis (Dependency / Coupling / Ripple)

| Layer | Dependencies | Coupling | Ripple |
|---|---|---|---|
| Engine modules | Each module depends on `state_manager` + `journal` | Tight on SOT lock hierarchy | Changing lock order ripples to all modules |
| Subagents | Depend on `outputs/` schema + `agent-dispatch-map.yaml` | Loose (file-mediated) | Adding new subagent: 1 file in `.claude/agents/` + 1 entry in `agent-dispatch-map.yaml` |
| Skills | Depend on hook contract | Loose | Adding new skill: independent (1% listing budget watch) |
| Hooks | Depend on Claude Code event semantics | Tight on CC version | CC version upgrade may break hooks |
| Dashboard | Depends on SOT read API + atomic HITL rename | Loose (read-only mostly) | Framework swap (D1) = self-contained |
| RLM | Depends on `Stop` hook + pointer schema | Tight on schema version | Schema change requires migration script |
| Broker MCP wrappers | Depend on vendor API contracts | Tight on broker SDK | Vendor API changes ripple to MCP wrapper only |

**Shotgun surgery risk**: Lock hierarchy change. Mitigation: lock contract documented in §8.2, changes require ADR.

**Strong coupling risk**: Hook contract on Claude Code version. Mitigation: pin CC version in `pyproject.toml`; CI smoke test on CC upgrade.

### §11.3 Principle 3: Change Plan (Single-vs-Phased)

Phased implementation:

**Phase A — Foundation (03-2 turn 1)**:
- `engine/state_manager.py` + tests
- `engine/dedup_manager.py` + tests
- `engine/journal.py` + tests
- `engine/sot/single_writer_lock.py` + tests
- `code-convention.md`, `architectural-decision-records.md`, `code-quality-guide.md`

**Phase B — Verification & TDD (03-2 turn 2)**:
- `engine/run_verification.py` + V0-V5 implementations
- `engine/validate_step_outputs.py`
- `engine/tdd/test_harness.py`
- `tests/property/*` Hypothesis seeds

**Phase C — Orchestrator + Subagents (03-2 turn 3)**:
- `engine/workflow_engine.py` (next-step, dispatch, transition)
- `.claude/agents/*.md` (~20 subagents)
- `.claude/skills/*` (9 L2 + 12 L3)
- `agent-dispatch-map.yaml`, `step-registry.yaml`

**Phase D — Hooks + Translator (03-2 turn 4)**:
- 5 new hooks (block_gemini_cli, kis_dedup_check, etc.)
- `@translator` subagent + `translations/glossary.yaml` extension

**Phase E — RLM + Recovery (03-2 turn 5)**:
- `engine/rlm/recursive_loader.py`
- `engine/saga.py`
- `engine/circuit_breaker.py`
- `engine/hitl_resolver.py`

**Phase F — Dashboard (03-4 Product Build)**:
- `engine/dashboard/streamlit_app.py` + pages

**Phase G — Daemon + Routing (03-6)**:
- `engine/daemon/trigger_watcher.py`
- `engine/daemon/health_monitor.py`
- `/start` natural-language router

**Phase H — Manuals (03-7)**:
- README, ARCHITECTURE-AND-PHILOSOPHY, USER-MANUAL (child-named, EN+KO via @translator)

Each phase is internally cohesive and externally loosely coupled. Phase A→H can each be a single 03-2 sub-turn with its own user approval.

---

## §12. Self-Audit — 3 Layers

### §12.1 Layer 1 — Facts

| Requirement (from 03-1) | Mapping | Status |
|---|---|---|
| 1) Skill/subagent/fork creators | §3.2 + §2.3 | ✓ |
| 2) Task Management / agent-teams / Swarm / fork | §2.4 + §2.5 | ✓ |
| 3) Orchestrator + sub agents + skills + hooks + commands + verification + fork | §2.3 + §3 + §4 | ✓ |
| 4) Fork purpose | §2.5 | ✓ |
| 5) English internal | §0.2 + §9 | ✓ |
| 6) Teammate composition from workflow analysis | §2.1 (workflow.md Phase 0-6) | ✓ |
| 7) Fallback paths (team failure / unresponsive / coordination collapse) | §7 | ✓ |
| Quality absolute / SOT / TDD / orchestrator total | §0.1 + §5 + §4.3 + §2.3 | ✓ |
| code-convention / ADR / code-quality-guide | §10 | ✓ |

→ No missing items.

### §12.2 Layer 2 — Structural Risks (where this design might first break)

1. **Pinned CC version** — any minor upgrade may break hooks. Mitigation: CI smoke test on CC version bump + pinned dependency.
2. **D1 dashboard framework swap** — Streamlit → NiceGUI in Phase 2 may require partial L0 rewrite. Mitigation: §11.3 Phase F is self-contained; rewrite restricted to `engine/dashboard/`.
3. **RLM pointer schema versioning** — version-bump migration required if pointer schema changes. Mitigation: ADR + migration script.
4. **Subagent listing budget** — 20+ agents may hit 1% budget. Mitigation: aggressive `paths:` scoping (mandatory in skill frontmatter).
5. **Anthropic Max weekly limit (F1 partial verified)** — heavy use can trigger throttling. Mitigation: cost-tracker auto-downgrade Opus → Sonnet → Haiku → Codex fallback.

### §12.3 Layer 3 — Philosophy Compliance (SOT/RLM/Original)

| Check | Status |
|---|---|
| SOT writer uniqueness | Orchestrator-only `state.yaml` writer (§5.1). Dashboard read-only + atomic HITL rename exception. **Preserved**. |
| Multi-agent data consistency | Lock hierarchy (§8.2) + atomic rename + WAL + O_APPEND. **Preserved**. |
| RLM pattern | Pointer chain (§6), append-only invariants, recursive loader without full transcript. **Preserved**. |
| Local execution | All components LOCAL-OK or LOCAL-PARTIAL (no LOCAL-BLOCKED in critical path). **Preserved**. |
| First principle (dashboard + Claude skills) | L0 layer + skill catalog mapping (§3.2, workflow.md §10). **Preserved**. |

---

## §13. Architectural Decision Records (preview — full file in 03-2)

```markdown
# ADR-001: Centralized Orchestrator over Swarm
Source: R02-AT-A3 (Swarm rejected 4/5)

# ADR-002: SQLite WAL + Deterministic Key for KIS Dedup
Source: R03-SR-A7, R04-BI-A4

# ADR-003: Streamlit (Phase 1) → NiceGUI (Phase 2-3) Dashboard
Source: workflow-idea §10 D1 provisional

# ADR-004: English-Internal + Korean-User Language Split
Source: 03-1 anchor + parent translator.md pattern

# ADR-005: RLM Pointer Chain (Recursive, not Full Transcript)
Source: AgenticWorkflow parent (_context_lib.py)

# ADR-006: 5-Channel HITL First-Responder-Wins (atomic rename)
Source: R04-OI-A8 + workflow.md §11

# ADR-007: 4-Scenario Quarterly Replay (GFC/COVID/2022/JPY 2024)
Source: R02-EM-A7 + R04-DI-A5

# ADR-008: Single-Writer SOT with Lock Hierarchy
Source: PRD §1.4 + R03-OC-A6

# ADR-009: File-Trigger Daemon (D3-α) over Direct Spawn
Source: workflow-idea §10 D3 provisional

# ADR-010: TDD Discipline with Property + Mutation Testing
Source: 03-1 anchor "각 기능마다 TDD 테스트 검증 필수"

# ADR-011: 5-Layer Architecture (L0 Dashboard + L1-L4)
Source: workflow.md §0.3 (extends PRD §1.4)

# ADR-012: Gemini CLI [LOCAL-BLOCKED-POLICY] + Codex Option A
Source: R04-LI-A4

# ADR-013: Heavy Cache (D-2.1) Default for Data
Source: R04-DI-A2 + workflow.md Phase 1

# ADR-014: Hybrid 5.2-baseline + Prom-light Observability
Source: R04-OI-A9
```

Full ADR text written in 03-2 Phase A.

---

## §14. Implementation Roadmap

### §14.1 03-2 Sub-Turns (phased)

| Sub-turn | Phase | Deliverables | Approval gate |
|---|---|---|---|
| 03-2.A | Foundation | state/dedup/journal/lock + 3 quality docs | User |
| 03-2.B | Verification + TDD | V0-V5 + harness + Hypothesis seeds | User |
| 03-2.C | Orchestrator + Subagents | engine + agents + skills + dispatch maps | User |
| 03-2.D | Hooks + Translator | 5 new hooks + @translator + glossary | User |
| 03-2.E | RLM + Recovery | RLM + saga + circuit + HITL resolver | User |

### §14.2 03-4 Product Build

| Sub-turn | Phase | Deliverables |
|---|---|---|
| 03-4.F | Dashboard | streamlit_app + pages + state read API |
| 03-4.G | Daemon | trigger_watcher + health_monitor |
| 03-4.workflow-run | Workflow Execute | Run Phase 0-6 (paper trading) |

### §14.3 03-6 Workflow Start

| Sub-turn | Phase | Deliverables |
|---|---|---|
| 03-6 | Routing | `/start` natural-language router (NOT exposing "Infrastructure Build re-run") |

### §14.4 03-7 Manuals

| Sub-turn | Phase | Deliverables |
|---|---|---|
| 03-7 | Documentation | README / ARCHITECTURE-AND-PHILOSOPHY / USER-MANUAL — child-named + EN+KO pair via @translator |

---

## §15. Korean Summary (사용자 요약)

> 본 §15 는 영어 본문의 한국어 요약. 본문 §1-§14 가 정식 명세이며, 본 요약은 진입 안내 목적.

### §15.1 본 문서가 정의하는 것

본 `workflow-coding.md` 는 `prompt/workflow.md` 의 26 task 를 실제로 자동 실행할 **실행 엔진의 설계도** 입니다. 실제 코드는 다음 turn (03-2) 에서 작성됩니다.

### §15.2 핵심 결정

| 결정 | 내용 |
|---|---|
| **실행 엔진 분리** | LLM 의 즉흥 판단을 200+ → 0 으로 줄이기 위해 deterministic Python 엔진 (`engine/`) 도입. P1 원칙. |
| **5-Layer 아키텍처** | L0 Dashboard + L1 Daemon + L2 Orchestrator + L3 Subagents + L4 /fork |
| **단일 writer SOT** | `state.yaml` = Orchestrator 단독 쓰기 + 파일 락 + atomic rename. 다중 에이전트 동시 작동 시 데이터 불일치 0. |
| **RLM 패턴 유지** | 부모 패턴 그대로 — pointer chain, append-only, 전체 transcript 미로딩. |
| **영어 내부 + 한국어 사용자 대면** | subagent/skill/hook/script 는 영어. 보고서/알림/메뉴얼 은 한국어. 번역은 `@translator` 가 담당. |
| **TDD 의무** | 모든 함수 red-green-refactor + property test (Hypothesis) + mutation test (mutmut 70%+). |
| **3 평가 기준 파일** | `code-convention.md` + `architectural-decision-records.md` (14 ADR) + `code-quality-guide.md` |
| **HITL 5채널** | 대시보드 (0차) + CC permission (1차) + Telegram (2차) + win11toast (3차) + SMTP (4차). 첫 응답자 win (atomic rename). |
| **D1-D7 잠정 권장** | Streamlit / File watcher / file trigger daemon / 자동 시작 / PC+Telegram / 버튼+검색 / Plotly. 사용자 확정 후 revise 가능. |

### §15.3 구현 phase (03-2 ~ 03-7)

| Stage | Sub-turn | 내용 | 영향 파일 (예상) |
|---|---|---|---|
| 03-2 | A Foundation | state/dedup/journal/lock + 3 docs | engine/state_manager.py, engine/dedup_manager.py, engine/journal.py, engine/sot/, code-convention.md, ADR.md, code-quality-guide.md |
| 03-2 | B Verification + TDD | V0-V5 + tests | engine/run_verification.py, engine/validate_step_outputs.py, engine/tdd/test_harness.py, tests/property/* |
| 03-2 | C Orchestrator | engine/agents/skills + maps | engine/workflow_engine.py, .claude/agents/*.md (~20), .claude/skills/* (21), agent-dispatch-map.yaml, step-registry.yaml |
| 03-2 | D Hooks + Translator | 5 new hooks + @translator | .claude/hooks/scripts/block_*, kis_dedup_check.py, broker_circuit_breaker.py, *order_router_hitl.py, .claude/agents/translator.md, translations/glossary.yaml |
| 03-2 | E RLM + Recovery | RLM + saga + circuit + HITL | engine/rlm/, engine/saga.py, engine/circuit_breaker.py, engine/hitl_resolver.py |
| 03-4 | F Dashboard | Streamlit + pages | engine/dashboard/streamlit_app.py + pages/ |
| 03-4 | G Daemon | trigger watcher + heartbeat | engine/daemon/trigger_watcher.py, engine/daemon/health_monitor.py |
| 03-4 | workflow-run | Phase 0-6 실행 (paper) | (no new code — runs existing engine) |
| 03-6 | Routing | /start 자연어 router | engine/router/, .claude/commands/start.md |
| 03-7 | Manuals | README/ARCH/USER-MANUAL | README-KR-US-STOCK-AI.md, ARCHITECTURE-KR-US-STOCK-AI.md, USER-MANUAL-KR-US-STOCK-AI.md (각 EN+KO) |

### §15.4 사용자 결정 의무

진입 전 권장:
1. **D1 Dashboard framework** 확정 — Streamlit (잠정) vs NiceGUI vs Plotly Dash vs Electron 중 선택. 잠정 권장은 Streamlit (Phase 1) → NiceGUI (Phase 2-3).
2. **자가진단 12항** 채워주세요 — PRD §2 의 yaml (현재 default 가정 사용 중).
3. **F1/F2 검증** — Anthropic Max 한도 + API 단가 공식 page 직접 확인.

### §15.5 본 설계의 의도적 편차 (01-3 / 02 패턴 연속)

| 사양 step | 실제 수행 |
|---|---|
| 12-step 시퀀스 (설계 → 저장 → 영어/번역 반영 → 시니어 아키텍트 성찰 → 반영) | 1 step 압축 (본 문서 단일 적재) |
| 시니어 아키텍트 적대적 성찰 | §11 자체 적용 (3원칙 매핑) — 외부 적대적 검토는 별도 turn 권장 (`/ultrareview` 사용 시) |
| code-convention / ADR / code-quality-guide 별도 파일 작성 | §10 + §13 본 문서 내 미리보기, 정식 작성은 03-2 Phase A 에서 |

---

## §16. Change Log

- 2026-05-19: Initial draft (v1.0). 03-1 12-step sequence compressed under tolerance pattern. 5-Layer architecture inherits from workflow.md §0.3. 14 ADR previewed. English-internal + Korean-user-facing language policy with @translator subagent. RLM pointer chain pattern preserved from parent. SOT single-writer + lock hierarchy + WAL + O_APPEND + atomic rename. TDD with Hypothesis + mutmut. 8 phases (A-H) for 03-2 implementation.

---

**End of workflow-coding.md v1.0.**

> 본 문서는 03-1 산출. 실제 코드 구현은 03-2 단계 (Phase A-E sub-turns).
> D1-D7 사용자 확정 권장 후 03-2 진입. 본 turn 종료.
