# Architecture — KR + US Stock AI Investment Automation System

> Architecture-and-philosophy document for developers, reviewers, future
> maintainers. Reader's reference: **What is this system, why is it built
> this way, and what may never change**.
>
> Companion to:
> - `PRD.md` — formal requirements (1988 lines).
> - `prompt/workflow.md` — declarative workflow specification.
> - `prompt/workflow-coding.md` — implementation specification.
> - `architectural-decision-records.md` — 14 ADRs.
> - `code-quality-guide.md` + `code-convention.md` — quality gates and style.

Language: English primary (engineering audience). Korean summary section
at the end (한국어 요약) for stakeholders.

---

## §1. The System in One Picture

```
              ┌───────────────────────────────────────────────────┐
              │  L0 Dashboard UI  (Streamlit @ localhost:8501)    │
              │  Read-only on SOT + atomic HITL rename only       │
              └────────────┬──────────────────────────────────────┘
                           │  (button click → trigger file)
                           ▼
              ┌───────────────────────────────────────────────────┐
              │  L1 Daemon Layer (NSSM/launchd/systemd, 24/7)     │
              │  trigger_watcher / health_monitor / supervisor    │
              └────────────┬──────────────────────────────────────┘
                           │  (spawn `python -m engine.workflow_engine`)
                           ▼
              ┌───────────────────────────────────────────────────┐
              │  L2 Orchestrator  (Centralized — ADR-001)         │
              │  Sole writer to state.yaml + dispatch coordinator │
              └────────────┬──────────────────────────────────────┘
                           │  (Agent tool → isolated context)
                           ▼
              ┌───────────────────────────────────────────────────┐
              │  L3 Specialist Subagents (24)                     │
              │  Data fetchers / thesis synth / order routers /   │
              │  journal committer / replay runner / DR drill …   │
              └────────────┬──────────────────────────────────────┘
                           │  (file-mediated only — no peer messaging)
                           ▼
              ┌───────────────────────────────────────────────────┐
              │  L4 /fork-session (scenario branching, ≤ 2 concur)│
              └───────────────────────────────────────────────────┘

              ┌───────────────────────────────────────────────────┐
              │  Persistence (.workflow/)                         │
              │  state.yaml ─ FSM control plane (single writer)   │
              │  journal/*.jsonl ─ append-only decision log       │
              │  outputs/ ─ Parquet/YAML data plane               │
              │  dedup.sqlite ─ KIS 5-second WAL                  │
              │  metrics.sqlite ─ 36-metric inventory             │
              │  hitl/{pending,approved,rejected,timed-out}/      │
              │  rlm/pointers/ ─ append-only RLM chain            │
              └───────────────────────────────────────────────────┘
```

## §2. Three Absolutes (Non-Negotiable)

These predate any feature and govern every PR. From `CLAUDE-KR-US-STOCK-AI.md`:

| # | Anchor | What it means in practice |
|---|---|---|
| ① | **Quality absolute** | Speed and token cost are *never* a justification. 297 tests / 93.89% coverage / mypy strict / ruff clean are floors, not ceilings. |
| ② | **Local-execution invariant** | All SOT, secrets, decision log live on the user's PC. Cloud-sync directories (OneDrive, iCloud, Dropbox) are auto-blocked from holding SOT artifacts. Gemini CLI is `[LOCAL-BLOCKED-POLICY]` (ADR-012). API keys for OpenAI / Gemini / Anthropic are blocked in env-var form (`block_api_key_envvars.py`). |
| ③ | **Approval gate** | HITL three-absolutes (new order, stop-loss change, size increase) never bypassable. Code changes require explicit user approval — never autonomous. |

A conflict between Anchors resolves Anchor ② first (local-execution), then ①, then ③.

## §3. SOT + RLM Invariants

### Single-writer SOT (ADR-008)

| Artifact | Writer | Mechanism |
|---|---|---|
| `state.yaml` | L2 Orchestrator only | `engine.state_manager.StateManager` + portalocker + atomic `os.replace` |
| `dedup.sqlite` | L1 daemon order router only | SQLite WAL + 5-second window + sha256-derived deterministic key |
| `journal/*.jsonl` | Any agent | `O_APPEND` + per-instance `RLock` + line ≤ 4096 bytes |
| `outputs/*` | Per-task subagent | Each task owns its own filename — no shared file |
| `hitl/{approved,rejected}/` | First responder | Atomic rename (`SingleWriterLock` per request_id) |
| `rlm/pointers/*.yaml` | `Stop` hook | Append-only — new file per session, never overwrite |
| `rlm/index.sqlite` | RLM archive hook | Read-mostly WAL |

Lock hierarchy (deadlock prevention — top-down acquisition):
1. `state.yaml` (10s timeout)
2. `dedup.sqlite` WAL
3. `journal/*.jsonl` (`O_APPEND`, no lock)
4. `outputs/*` (per-task, no lock)
5. `hitl/*` (atomic rename, per-request lock)
6. `rlm/pointers/*` (append-only, new file)
7. `rlm/index.sqlite` (read-mostly WAL)

### RLM (Recursive Language Model) — ADR-005

Cross-session continuity without re-loading transcripts:

```
SessionStart hook → load_chain(session_id, max_depth=10)
                  → read each rlm/pointers/{id}.yaml
                  → concatenate `summary` fields (NOT full transcripts)
                  → seed the new session with a compact context
Stop hook         → generate_context_summary distills the just-finished
                    session into a new pointer file
                  → append-only — never modify existing pointer
                  → update rlm/index.sqlite for fast workflow lookups
```

Invariants:
- A new pointer with the same `session_id` is rejected (append-only).
- A pointer whose `parent_pointer` does not resolve raises immediately
  (no dangling chains).
- The full transcript is never re-loaded — only the compact `summary`
  field of each pointer.

## §4. 5-Layer Architecture

### L0 — Dashboard (Streamlit Phase 1; NiceGUI Phase 2-3, ADR-003)

- Entry: `engine/dashboard/streamlit_app.py` (multi-page).
- Pages: Home / Orders / Positions / Journal / HITL Queue / Skills / Replay / Settings.
- Permissions: read-only on SOT except for atomic `hitl/pending → approved/rejected` rename.
- Bind: `127.0.0.1` only (anchor ②, `.streamlit/config.toml`).
- Trigger emission: button click → `.workflow/triggers/{ts}-{skill}-{uuid}.json` (atomic temp+rename).

### L1 — Daemon (NSSM / launchd / systemd, 24/7)

- `engine/daemon/trigger_watcher.py` — 1-second polling of `.workflow/triggers/`.
  On parse: spawn the orchestrator subprocess. On parse failure: move to `dlq/`.
  On spawn failure: move to `dlq/`. On success: move to `processed/` and
  emit a `trigger_spawned` journal event.
- `engine/daemon/health_monitor.py` — 5-minute heartbeat for daemon /
  dashboard / MCP supervisor / Telegram bot. Auto-restart on failure.
  GREEN / YELLOW (restart succeeded) / RED (restart failed) status.

### L2 — Orchestrator (Centralized; ADR-001)

- `engine/workflow_engine.py` — CLI + library entry point:
  - `next-step` — what step the engine wants to do next, based on `state.yaml`.
  - `get-dispatch <step_id>` — which subagent + skills + tools to invoke.
  - `transition --to <STATE>` — atomically advance the FSM.
  - `initialize` — write a fresh `state.yaml` for a new workflow run.
  - `current-state` — dump `state.yaml`.
- The Orchestrator is the **only** writer of `state.yaml`. Subagents never touch it.
- Swarm was rejected 4/5 in `R02-AT-A3` — kept Centralized for predictable
  SOT writes and easy auditing.

### L3 — Specialist Subagents (24)

Each subagent lives under `.claude/agents/<name>.md` with:
- English-only `description` and body (ADR-004).
- `tools:` allowlist matching the dispatch map.
- For destructive skills: explicit `disable-model-invocation: true` so the
  LLM cannot auto-invoke (`kr-order-router`, `us-order-router`,
  `paper-trader`, `kill-switch-trigger`).

24 subagents are grouped by phase (see `prompt/workflow.md`):
- Phase 0: dashboard-runner, agentic-orchestrator (entry path).
- Phase 1: kr-data-fetcher, us-data-fetcher, kr-fundamentals-fetcher,
  us-fundamentals-fetcher, macro-fetcher.
- Phase 2: thesis-synthesizer, risk-sizer, regime-classifier.
- Phase 3: kr-order-router, us-order-router, kr-bracket-simulator,
  kis-dedup-checker, paper-trader.
- Phase 4: journal-committer, cost-tracker, metric-updater,
  dashboard-html-generator.
- Phase 5: kill-switch-monitor (plus engine modules that consume its
  decisions).
- Phase 6: replay-runner, secret-rotator, dr-mock-drill-runner,
  promotion-gate-checker.

Three subagents are inherited from the parent AgenticWorkflow framework:
`@translator`, `@reviewer`, `@fact-checker`.

### L4 — `/fork-session` (Scenario Branching)

- Used for: 4-scenario quarterly replay, multi-broker dry-run dispatch.
- Concurrency: max 2 forks at once (per `R02-LM-A4` — Anthropic's parallel
  tool-use 5-15% failure rate). Sequential is the default.

## §5. The Execution Engine (P1 Hallucination Prevention)

Per ADR-001 + ADR-008 + ADR-009 + ADR-010, repeatedly-100%-accurate work
is **never** delegated to the LLM. The engine is a thin set of Python
modules the orchestrator consults for deterministic answers.

| Module | Role | Coverage |
|---|---|---|
| `engine.workflow_engine` | Next-step / get-dispatch / transition CLI | 95% |
| `engine.state_manager` | Atomic `state.yaml` writer | 92% |
| `engine.dedup_manager` | KIS 5-second WAL | 95% |
| `engine.journal` | Append-only JSONL | 93% |
| `engine.sot.single_writer_lock` | portalocker wrapper | 98% |
| `engine.contracts.loader` | Pydantic contract YAML loader | 95% |
| `engine.run_verification` | V0-V5 verification runner | 89% |
| `engine.validate_step_outputs` | Step-output schema checker | 85% |
| `engine.tdd.test_harness` | pytest harness + pACS scoring | 95% |
| `engine.translator` | Glossary-driven EN→KO substitution | 98% |
| `engine.rlm.recursive_loader` | RLM pointer chain | 100% |
| `engine.saga` | Forward+compensation library | 100% |
| `engine.circuit_breaker` | Per-broker / per-API circuit | 95% |
| `engine.hitl_resolver` | 5-channel HITL atomic rename | 92% |
| `engine.dashboard.state_api` | Read-only view-model builders | 92% |
| `engine.daemon.trigger_watcher` | Trigger pickup + spawn | 93% |
| `engine.daemon.health_monitor` | Component heartbeat | 100% |
| `engine.router.{intent_recognizer,start_router,product_modes,onboarding}` | `/start` semantic router | 72-100% |

LLM-driven work is restricted to creative reasoning: thesis synthesis,
multi-judge agreement, code generation, translation. **Never** broker
order routing, FSM transitions, or dedup decisions.

## §6. Verification — V0 to V5 + Risk-Proportional

Per ADR + `R03-VQ-A1/A8`:

| Layer | Method | Tool |
|---|---|---|
| V0 | Lint | ruff / mypy / yamllint / jsonschema-cli |
| V1 | Schema | JSON Schema (jsonschema lib) |
| V2 | Rule | YAML rule expressions (data-driven, no eval) |
| V3 | Smoke | pytest fixtures |
| V4 | LLM Judge (family-separated) | Anthropic + Qwen3 local + Llama 3.1 |
| V5 | HITL | 5-channel (dashboard / CC / Telegram / win11toast / SMTP) |

BR-1 (read) → V0 only. BR-2 (notify) → V0+V1. BR-3 (paper) → V0-V3 + V4
sampling 0.20. BR-4 (small live) → V0-V5 mandatory. BR-5 (large live /
irreversible) → V0-V5 mandatory + V4 multi-judge.

The 28 task contracts live under `contracts/*.contract.yaml` (Pydantic-validated).

## §7. HITL — 5-Channel First-Responder-Wins (ADR-006)

```
Subagent decides HITL needed
        ↓
hitl_resolver.request(req_id, payload, timeout_seconds=600)
        ↓ atomic write
.workflow/hitl/pending/{req_id}.json
        ↓ fan-out (parallel)
   ┌──────────────┬──────────────┬──────────────┬──────────────┐
   ▼              ▼              ▼              ▼              ▼
Dashboard      Claude Code    Telegram bot   win11toast     SMTP P0
(0차)         permission     (mobile push) (desktop)      (fallback)
(1차)         (in-session)   (2차)          (3차)          (4차)
   │              │              │              │              │
   └──────────────┴──────────────┴──────────────┴──────────────┘
                         ↓ any responder
        hitl_resolver.resolve(req_id, approve=…, by=…)
        ↓ per-request SingleWriterLock + os.replace
.workflow/hitl/{approved,rejected}/{req_id}.json + .resolved.json sidecar
```

Hold per-request lock with a short timeout (2 s) so peers receive a
clean `ABSENT` result if they lose the race.

A timeout watchdog (`resolve_timeouts`) moves stale pending requests to
`.workflow/hitl/timed-out/`. BR-5 timeout = auto-cancel; BR-3 timeout =
escalate to BR-4 verification.

## §8. Safety Gates

| Gate | Trigger | Action |
|---|---|---|
| **Kill switch** | Daily PnL ≤ −2% \| ECE > 0.15 (4-week MA) \| κ < 0.4 \| 3 consecutive rejections \| all-broker circuit OPEN \| explicit `/killswitch` | Cancel all pending orders; trust_level → L0; P0 alert all channels |
| **Broker circuit breaker** | Consecutive failures ≥ 3 OR error_rate_5m > 30% | Block new orders to that broker; OPEN → HALF_OPEN after 30 min; CLOSED on probe success |
| **HITL three-absolutes** | New order, stop-loss change, size increase | Always V5 — no automatic dispatch even at L3 |
| **InFlightUnknown** | KIS dedup row exists, response NULL within 5 s window | Raise `InFlightUnknownError` — **never** auto-retry. HITL escalation only (Knight Capital 2012 avoidance, ADR-002) |
| **Retry budget** | 50 retries / run global cap; per-task max 3; BR-5/4 max 2 | Beyond budget → DLQ + escalate |

## §9. The `/start` Natural-Language Router

Implemented in `engine/router/`. `IntentRecognizer` is **rule-based +
deterministic**: NFC normalization → Korean particle stripping → verb
class × subject alias longest-match-first → no LLM call. This preserves
P1 hallucination prevention even at the router layer.

Critical design choice: `ProductMode` enum defines exactly 10 user-facing
modes. **`InfrastructureMode` is not defined anywhere in the package**.
A rebuild request (`재빌드`, `regenerate`, etc.) raises
`InfrastructureModeRequestedError`. The router has no code path that
could leak infrastructure exposure to the user.

## §10. Language Policy (ADR-004)

| Layer | Language |
|---|---|
| Internal code, agents, skills, hooks, scripts, ADRs, code-quality docs | **English** |
| User-facing dashboard strings, Telegram messages, win11toast titles, manuals | **Korean** |
| Glossary | `translations/glossary.yaml` (101 entries) — drives `@translator` |
| Mixed-language project docs (PRD, workflow, STATUS) | Korean primary by user decision (per 01-3 deviation acknowledged) |

`@translator` subagent reads the glossary and substitutes English glossary
terms in Korean drafts with their canonical Korean form (longest-match
first). `detect_untranslated_glossary_terms` reports drift.

## §11. Testing Discipline (ADR-010)

- 297 unit tests + 27 property tests (Hypothesis) + integration smoke = **383 total**.
- Coverage floor: 90% (current: 93.89%).
- Mutation kill rate target: 70% per module (mutmut).
- Property tests for: KIS dedup key invariants, journal concurrency atomicity,
  state-transition forbidden rules.
- E2E test strategy (proposed in 03-5): Playwright UI + pipeline integration
  + dry-run replay + hook integration.

## §12. Trade-offs and Known Gaps

These are documented gaps, not bugs:

| Gap | Reason | Remediation path |
|---|---|---|
| 17 of 26 workflow.md tasks are agent .md spec only (data fetchers, replay runner, DR drill, etc.) | Phase F+ runtime layer is out of 03-2 scope by design | Implement P1-P11 Python replacements in a dedicated phase |
| `contracts/*.contract.yaml` are stubs | Stubs sufficient for Pydantic loader testing | Fill in per-task rules during Phase F+ |
| broker MCP wrappers absent | Phase F deliverable | Implement KIS / Alpaca P0 next |
| F1/F2 Anthropic Max & API pricing | Partial verified (PRD §13) | Operator must check official anthropic.com/pricing |
| Streamlit UI not unit-tested | Browser required | Playwright E2E (proposed 03-5) |

## §13. How to Extend

### Add a new product mode

1. Add an enum value to `ProductMode` in `engine/router/product_modes.py`.
2. Add a `ProductModeSpec` entry to `PRODUCT_MODE_REGISTRY` with
   Korean label, description, trigger_skill, aliases, and
   `confirmation_required` flag.
3. Add a `step-registry.yaml` entry plus an `agent-dispatch-map.yaml`
   entry. The CI test `test_cli_real_project_files_are_consistent`
   enforces 28-to-28 mapping.
4. Add a `contracts/<task_id>.contract.yaml`.
5. Add a unit test for the intent recognizer (alias hit) and the router
   (dispatch path).

### Add a new agent

1. Create `.claude/agents/<name>.md` (English body + frontmatter).
2. Add to `agent-dispatch-map.yaml` if a task references it.
3. Add Skill (if any) under `.claude/skills/<name>/SKILL.md`.
4. Reference it in `workflow.md` Phase X.

### Add a new ADR

Append to `architectural-decision-records.md`. Reference research IDs.

## §14. References

- Parent: [README.md](README.md), [CLAUDE.md](CLAUDE.md), [AGENTS.md](AGENTS.md), [soul.md](soul.md)
- Child policies: [CLAUDE-KR-US-STOCK-AI.md](CLAUDE-KR-US-STOCK-AI.md)
- ADRs: [architectural-decision-records.md](architectural-decision-records.md)
- Style: [code-convention.md](code-convention.md), [code-quality-guide.md](code-quality-guide.md)
- PRD: [PRD.md](PRD.md)
- Workflow specs: [prompt/workflow.md](prompt/workflow.md), [prompt/workflow-coding.md](prompt/workflow-coding.md)
- Research: [prompt/prd-research/final-research.md](prompt/prd-research/final-research.md)

---

## 한국어 요약

본 문서는 자식 시스템 (kr-us-stock-ai) 의 아키텍처와 철학을 설명합니다. 30 분 안에 핵심을 잡고 싶다면 다음 순서로 읽으세요:

1. **§1 한 그림** — 5-Layer (L0 Dashboard → L1 Daemon → L2 Orchestrator → L3 Subagents → L4 Fork) 와 Persistence 계층.
2. **§2 3 절대 기준** — 품질 / 로컬 실행 / 승인 게이트. 시스템 모든 결정이 여기에 종속.
3. **§3 SOT + RLM** — 단일 writer 원칙 + 락 계층 + Recursive Language Model pointer chain. 다중 에이전트 동시 작동 시 데이터 불일치 0 의 근거.
4. **§7 HITL** — 5채널 first-responder-wins. 신규 주문 / 손절 / 사이즈 변경은 절대 자동 X.
5. **§8 안전 게이트** — Kill switch / Circuit breaker / InFlightUnknown (Knight Capital 회피).
6. **§9 `/start` router** — 자연어 명령 → 10 product mode 분기. Infrastructure rebuild 노출 절대 X (구조 분리).
7. **§12 알려진 갭** — 17 task agent .md spec only, broker MCP 부재, contracts 스텁. Phase F+ 의존.

확장 방법은 § 13 참조. ADR 14 건은 `architectural-decision-records.md`.
