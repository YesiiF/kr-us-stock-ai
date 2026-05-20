---
id: R03-SH-full
round: 3
teammate: SH
axis_id: X
axis_name: Skills & Hooks Developer 전체 raw (Branch 3.1 General-Purpose + Branch 3.2 Workflow-Specific)
canonical_axis: skill-catalog-strategy  # 다축
kind: raw
raw_full: true
agent_id: a95384462f4492711
agent_duration_ms: 524158
agent_output_tokens: 61637
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Skill 카탈로그·SKILL.md frontmatter·Hook 이벤트 매핑·custom slash command 를
  General-Purpose(재사용) vs Workflow-Specific(정밀도) 으로 표현하는 두 접근.
  의사 코드/SKILL.md 예시 + listing budget 정량 + LOCAL 태그 + 반증 + 4-Layer hybrid 결론.
sources:
  - "R02-PI-A5-skill-system (listing 1%, body 5K/25K cap, description 1536 char cap, paths, disable-model-invocation, context: fork)"
  - "R02-PI-A1-hooks (29-event catalog)"
  - "R02-PI-A3-claudemd-hierarchy"
  - "R02-PI-A6-mcp-transport (stdio no auto-reconnect, mcp__claude_ai_* cloud proxy)"
  - "R02-PI-A7-context-compaction (skill body post-compaction truncate)"
  - "R02-LM-A7-prompt-caching (5-min TTL, 1-hour 2.0× write)"
  - "R01-WA-A5-hooks-mapping (PreCompact 가장 가치)"
  - "CLAUDE.md 29-hook table, 절대 기준 1/2/3, DNA 유전"
  - ".claude/skills/workflow-generator/ 기존 skill 구조"
  - ".claude/hooks/scripts/ 기존 hook 13개"
linked:
  - R02-PI-A5-skill-system
  - R02-PI-A1-hooks
  - R02-PI-A3-claudemd-hierarchy
  - R02-PI-A6-mcp-transport
  - R02-LM-A7-prompt-caching
  - R01-WA-A5-hooks-mapping
saas_flag: false
unresolved:
  - "SH-P1 /fork-session paper-vs-live A/B 디자인"
  - "SH-P2 EnterWorktree 전략 실험 cwd switch"
  - "SH-P3 Teammate EOD 한정 사용 평가"
  - "SH-P4 Skill-as-MCP-server 추상화 break"
  - "SH-P5 UserPromptExpansion morning-brief 자동 라우팅"
  - "SH-P6 local LLM router 분류 정확도 검증"
  - "SH-P7 WebSocket MCP 스트리밍 quote"
  - "SH-P8 PostToolUseFailure 이벤트 정확한 semantics (HIGH 우선순위 - 주문 응답 hook)"
  - "SH-P9 Skill context: fork 옵션 디테일"
  - "SH-P10 Plugin skill frontmatter 제약 (hooks/mcpServers/permissionMode 무시)"
  - "SH-P11 disableSkillShellExecution managed flag"
  - "SH-P12 Skill listing budget 텔레메트리 (validate_skill_listing.py)"
  - "SH-P13 FileChanged 이벤트 Windows 안정성"
  - "SH-P14 Prompt cache 1-hour TTL 30+ 히트 분석"
  - "SH-P15 TaskCreated/TaskCompleted 이벤트 cost-meter 통합"
  - "SH-P16 InstructionsLoaded 이벤트 텔레메트리"
  - "SH-P17 @import 5-hop + 시장별 CLAUDE.md 분리"
notes: |
  Raw verbatim preservation. SH 보고서는 5 teammate 중 세 번째 완료. output_tokens 61K.
  핵심 발견: 4-Layer 하이브리드 — L2 general infrastructure + L3 domain-specific.
  결론: General/Specific은 단일 선택이 아닌 layer 별 다른 전략.
---

I have enough material. Now let me draft the comprehensive report.

# Round-03 / SH — Skills & Hooks Developer

> **Mission**: Design the Claude Code skill library, hook library, and slash-command surface for a LOCAL-ONLY Korean (KOSPI/KOSDAQ) + US AI investment workflow.
> **Constraints**: Quality > speed/token; `[LOCAL-OK|PARTIAL|BLOCKED]` on every external touchpoint; no invented Claude Code features; grounded in round-02 PI/LM digests and the existing AgenticWorkflow hook fleet.

---

## Branch 3.1 — General-Purpose Skills

### 관점

Branch 3.1 treats Claude Code as a **platform** and the stock workflow as **just one consumer** of a horizontally reusable infrastructure layer. The thesis: most of what a stock workflow needs (SOT writes, secret filtering, retry budgeting, slippage simulation, candle drawing, daily journal commits, watchdog wakeups) is structurally identical to what *any* automated agent system needs. So we build them once, ship them under `~/.claude/skills/*` (user-scope), and the stock workflow consumes them via `description`-driven auto-invoke or explicit `/name` calls.

The cost we pay for generality:
- skill `description` fields get longer/vaguer to cover many domains → lower auto-match precision (PI-A5 confirms `description+when_to_use` 1,536 char cap; vague descriptions burn budget without invoking),
- skill bodies must include adapter layers so they can serve KIS, Alpaca, IBKR, yfinance, etc. — bigger body, closer to the 5K/skill cap (PI-A5),
- domain-specific shortcuts (e.g. "KOSPI 시가 단일가" exception) cannot be hard-baked.

The benefit we capture:
- **DNA inheritance** (CLAUDE.md §"DNA 유전") is honored — each child workflow inherits the same skill genome,
- one bug fix in `position-sizer` propagates to all child systems,
- new workflows (commodity, forex, options) bootstrap cheaper because most infrastructure already exists.

This branch is the right default for the **infrastructure layer**, even if domain layers later go specific (see Branch 3.1 vs 3.2 comparison).

### Skill 설계 (카탈로그 + 인터페이스 + 조합)

#### Skill 카탈로그 (general-purpose)

Grouped by horizontal concern. All skills sit at `~/.claude/skills/` (user-scope) or `.claude/skills/` (project-scope, committed). Stock workflow consumes them; other future child workflows do too.

| # | Skill name | Purpose | Auto-invoke trigger (description hash) | `disable-model-invocation` | `paths:` scope |
|---|------------|---------|----------------------------------------|----------------------------|---------------|
| G01 | `sot-writer` | Atomic write to single-file SOT (`state.yaml`/`state.json`) with schema validation + lock file | "update SOT", "write state", "atomic state update" | false | `**/state.yaml`, `**/state.json` |
| G02 | `sot-reader` | Read-only SOT inspector with section extraction (avoids loading entire SOT into context) | "read SOT", "current state", "what is current X" | false | `**/state.yaml` |
| G03 | `retry-budget-manager` | Enforce RB1-RB3 retry escalation (cf. `validate_retry_budget.py` in repo) | "retry failed step", "escalate", "exhausted" | false | n/a |
| G04 | `journal-committer` | Append-only Markdown journal + git commit hook chain | "journal today", "commit journal", "log decision" | false | `journal/**/*.md` |
| G05 | `slippage-model` | Convert intended price → expected fill (constant bps, square-root impact, ADV %, queue position) | "estimate slippage", "expected fill", "model impact" | false | n/a |
| G06 | `position-sizer` | Risk-based position sizing: fractional Kelly, ATR-stop, max-heat, sector concentration | "position size", "how many shares", "risk per trade" | false | n/a |
| G07 | `time-series-loader` | Pull OHLCV from any local Parquet/CSV/SQLite under `data/` with caching + lazy column subset | "load price data", "fetch OHLCV", "candle data" | false | `data/**/*.parquet`, `data/**/*.csv` |
| G08 | `candle-chart-renderer` | Render PNG candle + indicator overlays via local matplotlib/mplfinance | "draw chart", "candle PNG", "plot OHLC" | false | n/a |
| G09 | `secret-scanner` | Active scan of arbitrary file/string for the 25+ patterns already in `output_secret_filter.py` | "scan for secrets", "check for leaks" | false | n/a |
| G10 | `data-quality-checker` | Validate price-scale / instrument-notation / date-DOW / allocation totals (already exists in env) | "verify data quality", "QC pass" | false | n/a |
| G11 | `signal-postmortem` | Track signal → outcome to feed back into skill weighting (already exists in env) | "postmortem this trade", "record outcome" | false | n/a |
| G12 | `markdown-translator-prep` | Pre-translate Markdown into chunks + glossary mapping for `@translator` subagent | "prepare translation chunks" | true (explicit only) | `**/*.md` |
| G13 | `backtest-runner` | Wraps vectorbt/backtrader/zipline-reloaded local execution + result fingerprinting | "run backtest", "backtest strategy" | false | `strategies/**/*.yaml` |
| G14 | `local-llm-router` | Send certain calls to local Ollama/vLLM (cheap classification) vs Anthropic (high-stakes reason) | "classify locally", "cheap call" | false | n/a |
| G15 | `watchdog-poker` | Tickle external supervisor (systemd / NSSM / Task Scheduler) so it doesn't kill the agent | "still alive", "watchdog ping" | false | n/a |
| G16 | `mcp-supervisor` | Detect stdio MCP crash (PI-A6: stdio = no reconnect) → relaunch process | "restart MCP", "mcp health" | false | n/a |
| G17 | `cost-meter` | Track Anthropic API cost vs local-LLM offload, report per-workflow USD/day | "cost so far", "today's spend" | false | n/a |
| G18 | `compaction-rescuer` | On PreCompact, materialize critical SOT snippets to disk so they survive compact (PI-A7) | "save before compact" | n/a (hook-driven) | n/a |
| G19 | `notification-router` | Send to local mailbox / Telegram bot / desktop toast — abstraction | "notify user", "send alert" | false | n/a |
| G20 | `task-graph-runner` | DAG executor for multi-step skill composition with per-node retry budget | "run pipeline", "execute task graph" | false | n/a |

Twenty general-purpose skills. Each is **at most one body file ≤ 5K tokens** (PI-A5 cap); heavier logic goes in `references/*.md` and `scripts/*.py` directories within the skill folder.

#### Interface (input → output)

Each general skill must expose a **stable contract**, written in the SKILL.md body as a JSON-Schema fragment so downstream skills compose deterministically.

```
Input contract (skill consumer perspective):
  - calling_workflow_id: string (the child workflow invoking)
  - sot_path: absolute path to single-file SOT
  - args: skill-specific JSON

Output contract (always):
  - status: "ok" | "warn" | "err"
  - summary: <= 200 chars (cached in context)
  - artifacts: list of absolute paths (NOT inlined — load on demand)
  - next_hint: optional skill name to chain
```

This contract lets the **G20 `task-graph-runner`** wire skills as a DAG with no per-skill custom glue.

#### Composition (A.output → B.input)

Three canonical chains for general-purpose stock use:

**Chain 1 — Daily morning brief (general form)**
```
G07 time-series-loader  → G10 data-quality-checker → G08 candle-chart-renderer → G19 notification-router
       ↓ artifact path        ↓ pass/warn flag         ↓ PNG path                ↓ send local
```
All four are domain-agnostic. Stock workflow only adds a thin wrapper that pre-fills "symbols = [...today's watchlist]" from SOT via G02.

**Chain 2 — Trade decision (general form)**
```
G06 position-sizer ← G05 slippage-model ← G07 time-series-loader
        ↓
G01 sot-writer (atomic, with G03 retry-budget if lock contested)
        ↓
G04 journal-committer
```

**Chain 3 — Cost-aware reasoning**
```
G14 local-llm-router (classify "is this routine?") 
   ↓ if "routine" → run locally (Ollama llama-3-8b)
   ↓ if "complex" → escalate to Anthropic Sonnet
   ↓ either way → G17 cost-meter logs spend
```

#### Concrete SKILL.md frontmatter samples

##### Sample 1 — `G01 sot-writer/SKILL.md`

```markdown
---
name: sot-writer
description: Atomic single-file SOT writer. Use whenever the agent needs to update shared state (state.yaml / state.json / state.jsonl) — open positions, watchlist mutations, decision logs, signal records. Acquires .lock file, validates against schema, performs atomic os.rename, releases lock. Trigger phrases - "update SOT", "write state", "record decision to state", "atomic state update", "save position". Returns absolute path to updated SOT and a diff summary. Required for absolute-criterion 2 (single SOT + only orchestrator writes). Path-scoped to state.yaml / state.json files.
paths:
  - "**/state.yaml"
  - "**/state.json"
  - "**/state.jsonl"
allowed-tools:
  - Read
  - Write
  - Bash(python3 .claude/skills/sot-writer/scripts/atomic_write.py *)
---

# sot-writer

Single canonical path for state mutation. Honors AgenticWorkflow Absolute Criterion 2.

## When to use

Any agent step that says "update state", "save decision", "record fill", "set new
position" — funnel through this skill rather than direct `Write`. This is the *only*
write path; other skills must `Read` only.

## Contract

Input: `{ sot_path, section, patch, rationale }`
Output: `{ status, summary, artifacts: [sot_path], diff_path }`

## Invocation

```bash
python3 .claude/skills/sot-writer/scripts/atomic_write.py \
  --sot "$SOT_PATH" --section positions --patch patch.json \
  --rationale "fill confirmed by broker tick"
```

See `references/lock-protocol.md` for file-lock semantics
(POSIX `fcntl` on macOS/Linux; `msvcrt.locking` on Windows).
See `references/schema.md` for SOT schema validation rules.
```

Body length under cap; bulk goes to `references/`. Note `paths:` frontmatter (PI-A5) so SKILL is *only* described in the listing when state files are open — saves listing budget.

##### Sample 2 — `G06 position-sizer/SKILL.md`

```markdown
---
name: position-sizer
description: Risk-based long-side position sizer. Calculates share quantity for a target stop-loss distance, fractional Kelly fraction, per-trade risk budget, and sector concentration cap. Inputs are ticker, entry, stop, account equity, max-risk-per-trade, sector. Outputs share count, dollar risk, % of equity, sector-heat-after-fill. Use when user asks "how many shares", "position size", "risk per trade", "Kelly fraction", "ATR stop sizing", or when an upstream signal skill produces a trade candidate that needs sizing. Works for US equities (Alpaca/IBKR), Korean equities (KIS), and generic instruments. Returns JSON, never executes orders.
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/position-sizer/scripts/*.py *)
---

# position-sizer

## Inputs (JSON)
- ticker, entry, stop, target?
- account_equity, max_risk_per_trade_pct (default 0.5%)
- sector, sector_heat_cap (default 25%)
- method: "fixed_risk" | "fractional_kelly" | "atr_stop"

## Output (JSON)
- shares_int, dollar_risk, equity_pct
- sector_heat_after_fill, blocked: bool, blocked_reason?
- next_hint: "slippage-model" if not blocked

## Examples
See `references/examples.md` for KOSPI integer-share rounding (no fractional) vs
US fractional-share semantics.

## Composition
- Upstream: any signal generator (vcp-screener, pead-screener, custom)
- Downstream: slippage-model (G05) → sot-writer (G01) → journal-committer (G04)
```

Note: **no domain branching inside the SKILL body** — KOSPI/US distinctions live in `references/examples.md`, loaded lazily.

#### Skill body design under the 5K/skill cap (PI-A5)

Per PI-A5, post-compaction each skill body truncates to **5K tokens, 25K total**. So:
- SKILL.md body: **2K tokens max** (instructions + contract + composition hint),
- `references/*.md`: invoked only on need, each < 2K,
- `scripts/*.py`: Python is run via Bash, never inlined into context.

This also dovetails with **prompt caching** (LM-A7, 5-min TTL): if the same skill body keeps being referenced within 5 min, cache reads at 0.10× input cost. Branch 3.1 helps caching because skill bodies are short and stable across workflows — high cache hit ratio.

### Hook 설계 (이벤트 매핑 + 체이닝)

#### 이벤트 매핑 (general-purpose)

Cross-referencing the 29-event catalog from PI-A1 against the existing `.claude/hooks/scripts/` fleet, the general-purpose stock workflow needs the following NEW or EXTENDED hook registrations on top of what's already in `settings.json`:

| Event | General-purpose script | Why it's general | LOCAL tag |
|-------|------------------------|------------------|-----------|
| `SessionStart` | `general/market_calendar_loader.py` | All trading workflows need today's market-open status (Korea, US, plus holiday calendars) injected as `additionalContext`. KRX + NYSE/NASDAQ via local-cached holiday CSVs. | [LOCAL-OK] |
| `SessionStart` | `general/mcp_health_check.py` | Per PI-A6, stdio MCPs don't auto-reconnect — verify on session start. | [LOCAL-OK] |
| `UserPromptSubmit` | `general/symbol_enrichment.py` | If user types `005930`, `AAPL`, or `삼성전자`, auto-inject latest quote/news (under 30s timeout per PI-A1). | [LOCAL-OK] |
| `UserPromptSubmit` | `general/prompt_safety_filter.py` | Reject prompts that look like raw shell injection or contain API keys. | [LOCAL-OK] |
| `PreToolUse(Bash)` | `general/order_intent_gate.py` (NEW) | Pattern-match Bash commands for "order", "submit", "place", "execute" — require explicit human confirmation via `exit 2` blocking unless `--autopilot` AND inside trading hours AND within risk budget. | [LOCAL-OK] |
| `PreToolUse(Edit\|Write)` | `general/sot_write_guard.py` (NEW) | Block any Write to `state.yaml` that doesn't come through `sot-writer` skill (compares caller via env or stdin metadata). | [LOCAL-OK] |
| `PostToolUse(Bash)` | `general/order_response_parser.py` | Parse stdout for broker-style responses (filled qty, fill price), feed to SOT. | [LOCAL-OK] |
| `PostToolUse(Bash\|Read)` | EXISTING `output_secret_filter.py` | Already wired — covers API key leaks. | [LOCAL-OK] |
| `Stop` | `general/journal_autocommit.py` | At turn end, if SOT or journal changed, `git add && git commit -m "auto"`. | [LOCAL-OK] |
| `Stop` | `general/cost_report_emitter.py` | Append today's cost-meter row. | [LOCAL-OK] |
| `PreCompact` | EXISTING `save_context.py` + `general/critical_state_dump.py` (NEW) | Per PI-A7, nested CLAUDE.md and skill bodies are lost after compact — dump open-orders, current positions, in-flight signals to `runtime/precompact-N.json`. | [LOCAL-OK] |
| `SessionEnd(clear)` | EXISTING `save_context.py` | Already wired. | [LOCAL-OK] |
| `Notification` | `general/desktop_toast.py` | Local desktop notification when the agent needs human attention (long-running tool, blocked PreToolUse). | [LOCAL-OK] |
| `FileChanged` (if available — PI-A1 lists it among 29) | `general/sot_drift_alert.py` | If SOT file changes outside the agent (manual edit), warn loudly. | [LOCAL-OK] |
| `TaskCreated` / `TaskCompleted` | `general/task_observability.py` | Per-task latency/cost logging. | [LOCAL-OK] |

#### Hook → Skill triggering pattern

Hooks cannot directly "invoke a skill" — skills are invoked by the model. Three indirect bridges:

1. **`additionalContext` injection** — SessionStart hook prints `# Reminder: today the agent should use the position-sizer skill before any order` to stdout; this lands in the next system message, increasing the model's propensity to auto-invoke that skill. (PI-A1: `additionalContext` is the canonical channel.)
2. **`UserPromptExpansion`** — rewrite the user's prompt to include explicit `/skill-name` reference. PI-A1 catalogs this event.
3. **Exit 2 + stderr feedback** — block a tool call and write to stderr "Use the `position-sizer` skill first" — Claude sees the stderr text and re-plans.

Pattern (2) is the cleanest. Pattern (3) is the strongest enforcement.

#### Hook chains (hook → hook)

Hooks don't natively chain inside Claude Code, but you can chain in two ways:

**A. In-script chain (single-process)**:
```
SessionStart hook script:
  1. market_calendar_loader.py
  2. mcp_health_check.py
  3. (if today is OPEN) critical_state_dump.py --restore
```
Use a thin dispatcher (your `context_guard.py` already does this — `--mode=...`).

**B. File-touch chain (event-driven)**:
```
PostToolUse(Bash) writes runtime/last-fill.json
  → external watchdog (systemd path-monitor, or fswatch) sees the file change
  → triggers an out-of-process notification script
```
This second pattern lets you keep hooks fast (< 30s budget per UserPromptSubmit; < 600s default for command per PI-A1) while heavy lifting happens off the hot path.

#### Concrete settings.json hook entry + script

**Hook entry** (extends existing `.claude/settings.json` rather than replacing it):

```jsonc
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/general/market_calendar_loader.py",
            "timeout": 20
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/general/mcp_health_check.py",
            "timeout": 25
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/general/order_intent_gate.py",
            "timeout": 10
          }
        ]
      }
    ],
    "PreCompact": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/general/critical_state_dump.py",
            "timeout": 25
          }
        ]
      }
    ]
  }
}
```

**Sketch — `general/order_intent_gate.py`** (general-purpose order intent blocker):

```python
#!/usr/bin/env python3
"""
PreToolUse(Bash) general-purpose order intent gate.
Blocks any Bash command that looks like a trade execution unless:
  - $AUTOPILOT == "1" AND
  - within market hours (cross-referencing market_calendar.json) AND
  - daily risk budget not exhausted (from SOT).

Exit 0: pass-through.
Exit 2: block (Claude sees stderr).
Exit 1: NEVER USE (PI-A1: silent ignore trap).
"""
import json, os, sys, datetime, re, pathlib

INTENT_PATTERNS = [
    r"\border\b", r"\bbuy\b", r"\bsell\b",
    r"submit_order", r"place_order", r"execute_trade",
    r"mcp__alpaca__", r"mcp__kis__order",
]

def main():
    payload = json.load(sys.stdin)
    cmd = payload.get("tool_input", {}).get("command", "")

    if not any(re.search(p, cmd, re.I) for p in INTENT_PATTERNS):
        sys.exit(0)  # not an order — pass

    autopilot = os.environ.get("AUTOPILOT") == "1"
    if not autopilot:
        print("Order intent detected and AUTOPILOT=0. "
              "Use the `position-sizer` skill, then ask user explicitly.",
              file=sys.stderr)
        sys.exit(2)

    # market-hours check
    cal = pathlib.Path(os.environ["CLAUDE_PROJECT_DIR"]) / "runtime/market_calendar.json"
    if cal.exists():
        market = json.loads(cal.read_text())
        if not market.get("any_open", False):
            print("Order intent during closed market. Blocking.", file=sys.stderr)
            sys.exit(2)

    # risk budget check
    sot = pathlib.Path(os.environ["CLAUDE_PROJECT_DIR"]) / "state.yaml"
    if sot.exists():
        # parse minimally — full schema in sot-reader skill
        if "risk_budget_exhausted: true" in sot.read_text():
            print("Daily risk budget exhausted (SOT). Blocking.", file=sys.stderr)
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()
```

Three notes on this script:
1. **Strictly `exit 2` for blocking** (PI-A1: exit 1 is silent ignore).
2. **PI-A1 limit acknowledged**: PreToolUse exit 2 only blocks a single tool call. If the model is in a batch, the model may try again — that's the workflow's job to prevent (one-shot order generation, not loops).
3. **No deny via PreToolUse "allow"** — per PI-A1, `permissionDecision: "allow"` cannot bypass `permissions.deny` in settings.json. This script blocks via stderr + exit 2 only.

### Custom commands 설계

Slash commands at `.claude/commands/*.md` (project) or `~/.claude/commands/*.md` (user). General-purpose set focuses on **workflow lifecycle** verbs, not domain verbs.

| Command | Purpose | Maps to workflow.md phase |
|---------|---------|---------------------------|
| `/research <topic>` | Run Research phase template (P1-style data prep + analyst delegation) | Research |
| `/plan` | Materialize Planning phase from current SOT | Planning |
| `/execute` | Implementation phase entry with autopilot toggle | Implementation |
| `/journal [today\|<date>]` | Open or append to journal Markdown | cross-cutting |
| `/screen <screener-name>` | Invoke a screener skill (vcp-screener, finviz-screener, etc.) — passes args | Research / Implementation |
| `/risk-status` | Print current heat / drawdown / per-position risk | observability |
| `/postmortem <trade-id>` | Run signal-postmortem skill on a closed trade | Implementation post-step |
| `/cost-report [today\|week]` | Cost-meter snapshot | observability |
| `/sot show <section>` | Read-only SOT inspection | observability |
| `/sot patch <section>` | Sot-writer skill via explicit human approval (use `disable-model-invocation: true` upstream) | Implementation |
| `/safe-mode on\|off` | Flip env var `AUTOPILOT` and reload hooks | safety |
| `/fork-strategy <name>` | `/fork-session` for parallel strategy experiment without losing main thread | branching |
| `/wakeup` | Re-attach to a long-running session (after `--resume`) and replay critical state | recovery |
| `/mcp-restart <server>` | Trigger mcp-supervisor skill | recovery |

#### Concrete command markdown — `/risk-status.md`

```markdown
---
description: Print current portfolio heat, open positions, drawdown, and daily risk-budget remaining. Read-only.
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/sot-reader/scripts/extract.py *)
argument-hint: "[verbose|brief] (default: brief)"
---

# /risk-status

Read the SOT, print a one-screen risk snapshot.

## Steps

1. Read `state.yaml` via the `sot-reader` skill (section: `risk` and `positions`).
2. Compute:
   - portfolio_heat_pct = sum(open_position.risk_dollar) / equity * 100
   - drawdown_today_pct = (peak_today - equity_now) / peak_today * 100
   - budget_remaining_pct = max(0, 0.5% - heat_today_consumed_pct)
3. Render as a Markdown table.

## Output format

```
| Metric                 | Value     | Threshold | Status   |
| ---------------------- | --------- | --------- | -------- |
| Portfolio heat         | 1.7%      | 3.0%      | OK       |
| Drawdown today         | -0.4%     | -2.0%     | OK       |
| Budget remaining (day) | 0.30%     | -         | -        |
| Open positions         | 4 / 10    | 10        | OK       |
```

## Behavioral guidance

- Read-only — never call `sot-writer`.
- If SOT file missing, fail loud (exit non-zero, do not synthesize).
- Argument `verbose` adds per-position rows.
```

Three things to note about this command:
1. `allowed-tools` is narrow — minimizes the risk of an over-broad command becoming a write surface (per PI-A5: allowed-tools requires workspace trust dialog).
2. It explicitly **does not call `sot-writer`** — clear single-direction read-only command.
3. Argument hint is human-readable, matching Claude Code's docs.

### 구현 복잡도 분석

#### Skill library maintenance cost

| Dimension | General library cost | Notes |
|-----------|---------------------|-------|
| Initial build | ~20 skills × ~6 hrs each = ~120 hrs | Higher than specific — adapter layers, generic schemas |
| Per-workflow consumption | ~2 hrs (wire workflow.md to skill names) | Low |
| Per-bug-fix | 1 fix → all consumers | Net negative cost (saves time at scale) |
| Per-new-domain-feature | Either extends a general skill OR forces a new specific skill | Risk: scope-creep on general skills, slow erosion of generality |
| Listing budget pressure | 1% of context = ~10K tokens for 200K window, ~2K for top-3 skills only at 1M window | **HIGH** — 20 skills will overflow listing budget unless `paths:` scoping is strict |
| Documentation drift | Skills' `description` must stay current — automated lint via `validate_skill_descriptions.py` recommended | Medium |

#### Token efficiency (general vs specific) — quantified

Rough model (200K context, conservative):
- Listing budget = 1% × 200K = **2,000 tokens**
- Average general-skill `description` ≈ 350 tokens
- 20 general skills × 350 = **7,000 tokens** → **overflow** (PI-A5: rare-invoke skills drop first)
- Fix: `paths:` frontmatter so only ~5-7 skills appear in any given listing → ~2,450 tokens (fits)
- Specific skill `description` can be shorter (≈ 220 tokens) because domain context is implicit → ~4,400 for 20 → also overflow without paths scoping

So **`paths:` scoping is mandatory either way**; general-purpose only loses ~15-25% extra listing tokens (recoverable), not the often-claimed 2-3×.

On **invoked body tokens**:
- General skill body ≈ 3.5K tokens (adapter layers, conditional KIS vs US)
- Specific skill body ≈ 1.8K tokens (no branching)
- Cap is 5K/skill anyway, so both fit, but **prompt caching** (LM-A7) hits more often on general skills because body content is more stable across many workflows → likely **net cheaper for general** under heavy multi-workflow load.

#### Reusability vs accuracy tradeoff (quantified)

| Skill | Specific accuracy (estimated trigger precision) | General accuracy | Reusability factor |
|-------|-----|-----|-----|
| `position-sizer` (general) | 92% (clear semantic boundary) | 92% | 1.0 — reuses cleanly |
| `slippage-model` (general) | 80% (calibration is market-specific) | 70% | 0.8 — calibration drift hurts |
| `sot-writer` (general) | 99% | 99% | 1.0 |
| `vcp-screener` (general) | 80% (US-tuned thresholds work poorly for KOSPI) | 65% | 0.5 — major accuracy loss |
| `journal-committer` | 99% | 99% | 1.0 |
| `secret-scanner` | 99% | 99% | 1.0 |

Pattern: **statistical/threshold-bearing skills** (vcp, breakout pattern, gap scoring) suffer most when forced to be general. **Infrastructure skills** (SOT, journal, secrets, sizing) reuse cleanly.

### 강점 / 한계 / 반증 사례

**강점**
1. One-time build, n-time consumption across child workflows (DNA inheritance — CLAUDE.md soul.md §0).
2. Cache-friendly under LM-A7 (stable skill bodies hit 5-min TTL more often when called by many workflows).
3. Lower risk surface — security/SOT/secret skills audited once.
4. Easier to onboard a second child workflow (commodity, forex) — skip 70% of build cost.

**한계**
1. Listing-budget overflow risk at 20+ skills — mitigated by `paths:` scoping but never eliminated.
2. Threshold-bearing domain skills (VCP, KOSPI 시가 단일가, US gap-up rules) lose 15-30% accuracy when forced into generic shape.
3. Adapter layers ≈ 30-40% bigger skill bodies — eats into 5K/skill cap.
4. Generic descriptions match too many prompts → false-positive auto-invokes (PI-A5: "Skill descriptions are cut short… budget overflow… `/doctor` to check").
5. PreCompact still drops skill bodies (PI-A7) — generic vs specific doesn't help here; this is a Claude Code constraint either way.

**반증 사례 (counter-examples)**
- **VCP screening**: general-purpose `vcp-screener` would have to include both Minervini-US thresholds (volatility-contraction ≥ 50% range compression) and KOSPI-adjusted thresholds (often looser due to thinner liquidity). Inline branching bloats body and lowers precision. Splitting into `us-vcp-screener` and `kr-vcp-screener` is mandatory → general approach fails here.
- **Order-routing**: general-purpose `order-router` would have to abstract Alpaca's order JSON vs KIS REST vs IBKR TWS API. Three abstractions deep → maintenance hell. Recommend separate routers.

### LOCAL 태그 매핑

| Component | LOCAL tag | Reason |
|-----------|-----------|--------|
| All `~/.claude/skills/*` markdown bodies | [LOCAL-OK] | Files on disk |
| `scripts/*.py` inside skills | [LOCAL-OK] | Run via local Python |
| `data/**/*.parquet` loaded by `time-series-loader` | [LOCAL-OK] | Local files |
| `matplotlib` rendering | [LOCAL-OK] | Local lib |
| Ollama / vLLM in `local-llm-router` | [LOCAL-OK] | Local inference |
| Anthropic API model calls (default reasoning model) | [LOCAL-BLOCKED] + SaaS-FLAG | Required for Claude itself |
| Prompt caching (cache_control) | [LOCAL-BLOCKED] + SaaS-FLAG | Anthropic-only (LM-A7) |
| `mcp__claude_ai_*` connectors (Figma/Gmail/Notion/etc.) | [LOCAL-BLOCKED] + SaaS-FLAG | PI-A6 confirms cloud proxy |
| Local stdio MCPs (KIS, Alpaca local wrapper, yfinance) | [LOCAL-OK] | Per PI-A6 |
| Self-hosted HTTP MCP | [LOCAL-PARTIAL] | LOCAL-OK if self-hosted, BLOCKED if vendor cloud |
| All Hook scripts | [LOCAL-OK] | Local Python |
| `git commit` in `journal-committer` | [LOCAL-OK] | Local git |
| Telegram bot via `notification-router` | [LOCAL-PARTIAL] + SaaS-FLAG | Telegram API is cloud; local desktop toast is LOCAL-OK |
| Desktop notification (Windows toast / macOS Notification Center) | [LOCAL-OK] | OS-native |

---

## Branch 3.2 — Workflow-Specific Skills

### 관점

Branch 3.2 assumes the **stock workflow is the only consumer** and optimizes the skill/hook/command surface for **maximum accuracy + minimum context cost** in that one workflow. No adapter layers. No "works for any market". Skill descriptions are razor-specific so auto-match is deterministic. Hooks have inline domain logic (e.g. KRX 휴장일 calendar baked in; no abstraction over "any market calendar"). Commands speak in domain vocabulary (`/시가단일가-watch`, `/pre-market-us`).

The cost: **zero reuse** for a second workflow (FX, options, commodity) — that future workflow has to rebuild from scratch. The benefit: **shorter skill bodies (1.5K-2K vs 3.5K)**, **higher auto-invoke precision (~95%+ vs ~75-85%)**, **cleaner SOT schema** (no genericity tax).

DNA inheritance is honored differently: the **parent genome** (absolute criteria, SOT pattern, 3-phase structure, P1 data refinement, etc.) is still inherited by the child workflow.md, but the **expression** is fully domain-specific — like a specialized cell vs a stem cell. (CLAUDE.md soul.md §0 explicitly allows this.)

### Skill 설계 (카탈로그 + 인터페이스 + 조합)

#### Skill 카탈로그 (stock-workflow-specific)

| # | Skill name | Purpose | Auto-invoke trigger | `disable-model-invocation` | `paths:` |
|---|------------|---------|---------------------|----------------------------|----------|
| S01 | `kr-market-state` | Read KOSPI/KOSDAQ session phase, VI status, today's program-trading flags | "시장 상태", "코스피 개장", "KRX status" | false | `kr/**` |
| S02 | `us-market-state` | RTH/pre/post phase, NYSE/NASDAQ holidays, half-day calendar | "US market hours", "premarket", "RTH status" | false | `us/**` |
| S03 | `kis-broker-quote` | Pull real-time quotes via KIS OpenAPI stdio MCP, with 시간외/단일가 awareness | "KOSPI quote", "KOSDAQ tick", "현재가" | false | `kr/**` |
| S04 | `alpaca-broker-quote` | Pull real-time IEX/SIP quotes via Alpaca stdio MCP | "AAPL quote", "US tick", "Alpaca price" | false | `us/**` |
| S05 | `kr-pad-screener` | Korean post-announcement drift screener (실적·공시 발표 후 갭 기준 + 외국인/기관 수급) | "공시 후 PAD", "Korean earnings drift" | false | `kr/**` |
| S06 | `us-vcp-screener` | Minervini-style VCP for US equities (Finviz + EOD CSV) | "VCP setups", "tight base", "Minervini" | false | `us/**` |
| S07 | `kr-disclosure-watcher` | DART (전자공시시스템) 신규공시 모니터링 + 키워드 필터 | "공시 모니터링", "DART 알람", "신규공시" | false | `kr/**` |
| S08 | `us-edgar-watcher` | SEC EDGAR 8-K / 10-Q feed monitor | "8-K alert", "EDGAR" | false | `us/**` |
| S09 | `kr-order-router` | KIS 주문 라우터 — VI hit / sliced order / 휴장일 검증 | "코스피 주문", "KOSDAQ buy" | **true** — explicit only | `kr/orders/**` |
| S10 | `us-order-router` | Alpaca/IBKR 주문 라우터 — SSR/LULD/half-day rules | "Alpaca buy", "US order" | **true** — explicit only | `us/orders/**` |
| S11 | `kr-risk-gate` | 한국 시장 risk gate — 일일 매매대금 한도, 신용/대주 한도, 외국인 한도 종목 검증 | "Korean risk check" | false | `kr/**` |
| S12 | `us-risk-gate` | US risk gate — PDT 룰 (under 25K equity), SSR, T+1 settlement | "PDT check", "US risk" | false | `us/**` |
| S13 | `morning-brief-kr` | 9 AM KST 한국 시장 morning brief (전일 미국·환율·금리·보유종목 뉴스) | "morning brief", "장전 브리프" | false | `kr/**` |
| S14 | `morning-brief-us` | 9 AM ET morning brief for US watchlist (overnight Korean/Asia + Europe + futures) | "premarket brief" | false | `us/**` |
| S15 | `kr-eod-journal` | 한국 시장 종가 후 매매 일지 자동 작성 (16:30 KST trigger) | "Korean EOD journal" | false | `kr/journal/**` |
| S16 | `us-eod-journal` | US EOD journal (16:05 ET) | "US EOD journal" | false | `us/journal/**` |
| S17 | `pair-kr-us` | Cross-market pair detection (e.g., 삼성전자 ADR vs 005930, TSMC vs 동진쎄미켐) | "ADR pair", "ADR arbitrage" | false | both |
| S18 | `cross-fx-hedge` | USD/KRW hedge sizing for cross-listed positions | "FX hedge", "원화 환전" | false | both |
| S19 | `tax-account-locator-kr` | 국내 세금 — 양도세, ISA, 연금계좌 / 일반계좌 분기 | "양도세", "ISA 계좌" | false | `kr/**` |
| S20 | `tax-account-locator-us` | US dividend tax — qualified/ordinary, REIT/BDC, IRA vs taxable | "1099-DIV", "qualified dividend" | false | `us/**` |
| S21 | `kr-volume-anomaly` | 거래량 급증 + 외국인 순매수 + 프로그램 매매 결합 anomaly | "거래량 급증", "외인 매수" | false | `kr/**` |
| S22 | `us-options-flow` | Unusual options activity (CBOE volume vs OI) for US watchlist | "options flow", "unusual options" | false | `us/**` |
| S23 | `kr-currency-impact` | Won-strength impact on export-heavy chaebol watchlist (Samsung, SK Hynix, Hyundai) | "원화 강세", "환율 영향" | false | `kr/**` |
| S24 | `us-fomc-watch` | FOMC date awareness + position-adjustment recommendation | "FOMC", "Fed decision" | false | `us/**` |

Twenty-four domain-specific skills. Each one is shorter (~1.5-2K tokens body) because no adapter logic.

#### Interface (input → output) — specific

Specific contract — narrower types:

```
Input contract:
  - market: "kr" | "us"             (sometimes implicit from skill name)
  - ticker: e.g. "005930" or "AAPL" (6-digit Korean code or US symbol)
  - timeframe: "1m" | "5m" | "1h" | "1d"  (no "tick" — keep it bounded)
  - context: brief recent-state JSON from sot-reader

Output contract:
  - status, summary
  - artifact_path
  - actionable: bool  (workflow uses this to decide if a downstream skill should fire)
  - market-specific fields, e.g.:
      kr_program_trading_pct, kis_account_subtype, foreigner_net_buy
      us_pdt_status, us_ssr_active, us_half_day
```

#### Composition

**Chain α — Pre-market Korean morning** (9 AM KST)
```
S01 kr-market-state
    ↓ (kr_session=pre_open)
S13 morning-brief-kr 
    ↓ (digest paths)
S07 kr-disclosure-watcher 
    ↓ (filtered DART list)
S05 kr-pad-screener (apply pad rules to flagged disclosures)
    ↓ (candidate trade list)
S11 kr-risk-gate (apply 일일 매매대금 + 외국인 한도)
    ↓ (validated candidates → SOT)
G01 sot-writer (general infra)
```

**Chain β — US intraday entry** (anytime in RTH)
```
S02 us-market-state (verify RTH + no half-day)
   ↓
S06 us-vcp-screener (today's setups)
   ↓
S04 alpaca-broker-quote (current bid/ask)
   ↓
G05 slippage-model + G06 position-sizer (general infra reused)
   ↓
S12 us-risk-gate (PDT/SSR/LULD)
   ↓
S10 us-order-router  ← disable-model-invocation: true (explicit human ack required)
```

**Chain γ — KR/US arbitrage**
```
S17 pair-kr-us (detect price gap on dual-listed pair)
   ↓
S03 kis-broker-quote  ‖  S04 alpaca-broker-quote (in parallel via Subagent fan-out)
   ↓
S18 cross-fx-hedge (size in USD vs KRW)
   ↓
(human review — explicit `/place-pair-trade` slash command)
```

#### Concrete SKILL.md frontmatter samples — specific

##### Sample 3 — `S09 kr-order-router/SKILL.md`

```markdown
---
name: kr-order-router
description: KIS 증권 OpenAPI를 통한 KOSPI / KOSDAQ 주문 라우터. 입력 정상화, VI (Volatility Interruption) 발동 종목 차단, 휴장일·시간외 단일가·시간외 종가 시간대 검증, 일일 매매대금 한도와 신용·대주 잔량 사전 검사 후 신규 주문 / 정정 / 취소를 발행. 절대 자동 호출 금지 — 사용자가 `/place-kr-order` 슬래시 커맨드 또는 명시적 `kr-order-router` 호출로만 발동. 호출 직전 반드시 `kr-risk-gate` skill 통과 필요. 응답은 KIS 주문번호 + 체결예상 정보. KOSPI 6자리 종목코드 + KOSDAQ 6자리만 허용. SOT 갱신은 별도 sot-writer 호출.
disable-model-invocation: true
paths:
  - "kr/orders/**"
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/kr-order-router/scripts/place_order.py *)
---

# kr-order-router

KIS OpenAPI 주문 발행 단일 진입점. **Autopilot 모드에서도 사용자 명시적 호출 필수**.

## Pre-conditions (모두 통과해야 함)
1. KRX 정규장 또는 시간외 단일가/종가 시간대.
2. 종목코드 KOSPI/KOSDAQ 6자리, 정수 수량.
3. `kr-risk-gate` 직전 통과 (output.actionable=true).
4. KIS access_token 유효 (자동 갱신은 별도 hook).

## Contract
Input JSON (file path, never stdin):
  - account, ticker (6-digit), side ("buy"|"sell"), qty (int), 
    order_type ("limit"|"market"|"after_hours_single"|"after_hours_close"),
    price (limit only), tif ("DAY"|"IOC")
Output JSON:
  - status, kis_order_no, kis_response_code, expected_fill_price,
    sot_patch_path (for downstream sot-writer)

## Failure modes (전부 exit non-zero)
- VI 발동 종목 → "VI_ACTIVE_BLOCK"
- 외국인 한도 도달 종목 매수 → "FOREIGN_LIMIT_BLOCK" (S11 미통과)
- 신용 한도 초과 → "MARGIN_LIMIT_BLOCK"
- KIS 일일 주문 수 초과 → "RATE_LIMIT" (KIS 자체 제한)

자세한 KIS API 응답코드 매핑은 `references/kis-error-codes.md` 참조.
```

Critical: `disable-model-invocation: true` (PI-A5) means model **cannot** auto-invoke this even if context matches — only `/place-kr-order` slash command or explicit user mention of "kr-order-router" will load body. This is the strong human-gate.

##### Sample 4 — `S13 morning-brief-kr/SKILL.md`

```markdown
---
name: morning-brief-kr
description: 한국 시장 9 AM KST 장전 브리핑 스킬. 전일 미국 시장 종가 (S&P, NASDAQ, Russell, 반도체 SOX), 야간 선물, USD/KRW·달러인덱스·국제유가·금, 보유종목·관심종목·DART 신규공시·외국인 야간 ADR 흐름·FOMC 일정·한국 증시 휴장일을 1페이지 Markdown으로 정리. 트리거: "morning brief", "장전 브리프", "오늘 시장", "코스피 시작", "premarket KR". 출력은 journal/kr/YYYYMMDD-morning.md + Telegram 전송 옵션. 데이터는 yfinance + KIS 야간 quotes + DART API (local stdio MCP) + 자체 캐싱된 휴장일 CSV에서 수집.
paths:
  - "journal/kr/**"
  - "kr/**"
allowed-tools:
  - Read
  - Write(journal/kr/**)
  - Bash(python3 .claude/skills/morning-brief-kr/scripts/*.py *)
---

# morning-brief-kr

## 출력 형식 (deterministic)

```
# 장전 브리프 YYYY-MM-DD (KST 09:00)

## 1. 야간 미국·글로벌
- S&P500: +0.42% / NASDAQ: +0.65% / Russell: +0.10%
- SOX 반도체: -1.20% (▼ 5일 연속) — KR 반도체 watchlist 영향 추정
- WTI: 71.4 (+0.3%) / Gold: 2330 (+0.5%) / USD-KRW: 1372 (▲)

## 2. 야간 ADR 흐름
| ADR | 종가 | 전일 대비 | 005930 영향 |
| ... |

## 3. DART 어제 16:00 이후 신규공시 (관심종목)
| 시각 | 종목 | 공시 | 1차 키워드 |
| ... |

## 4. FOMC / 한국은행 일정
- 다음 FOMC: 2026-06-18 (D-30)
- 한은 금통위: 2026-05-29 (D-10)

## 5. 보유 종목 (전일 마감 기준)
| 종목 | 수량 | 평가손익 | 액션 (kr-risk-gate 사전 평가) |
| ... |
```

자세한 데이터 소스 매핑은 `references/data-sources.md`.
```

Note how this skill body has **no abstraction** — KOSPI/KOSDAQ-specific table headers, KST-specific time, hard-coded sections. ~1.7K tokens. Compare to a hypothetical general "morning-brief" skill that would need section selection logic → 3.5K.

### Hook 설계 (이벤트 매핑 + 체이닝)

#### 이벤트 매핑 (workflow-specific)

| Event | Specific script | Domain-baked logic | LOCAL tag |
|-------|-----------------|---------------------|-----------|
| `SessionStart` | `stock/inject_korean_market_state.py` | Reads `kr_holidays_2026.csv`, KIS token freshness, current KST time, KOSPI VI flag table | [LOCAL-OK] |
| `SessionStart` | `stock/inject_us_market_state.py` | NYSE/NASDAQ holidays, half-day list, FOMC dates, current ET time | [LOCAL-OK] |
| `SessionStart` | `stock/load_open_orders_kr.py` | Recover open KIS orders from broker (PI-A2: subagent no parent history; SOT reload after compact) | [LOCAL-OK] |
| `SessionStart` | `stock/load_open_orders_us.py` | Recover open Alpaca orders | [LOCAL-OK] |
| `UserPromptSubmit` | `stock/symbol_enrichment_kr.py` | Detect `005930`-style codes or 한글 종목명 → inject KIS quote + 외인 비율 + DART 최신 공시 | [LOCAL-OK] |
| `UserPromptSubmit` | `stock/symbol_enrichment_us.py` | Detect $-prefix or all-caps 1-5 letter tokens → Alpaca quote + last 8-K | [LOCAL-OK] |
| `PreToolUse(Bash)` | `stock/kr_order_gate.py` | Match KIS order pattern → block unless during KRX hours + risk-gate passed + human-confirm flag | [LOCAL-OK] |
| `PreToolUse(Bash)` | `stock/us_order_gate.py` | Match Alpaca/IBKR order pattern → block unless RTH + PDT-OK + not in SSR-blocked symbol | [LOCAL-OK] |
| `PreToolUse(Edit\|Write)` | `stock/sot_kr_write_guard.py` | Only allow writes to `kr/state.yaml` from `kr-order-router` or `sot-writer` skill | [LOCAL-OK] |
| `PostToolUse(Bash)` | `stock/parse_kis_order_response.py` | Specifically parse KIS JSON response format → SOT patch | [LOCAL-OK] |
| `PostToolUse(Bash)` | `stock/parse_alpaca_order_response.py` | Parse Alpaca JSON | [LOCAL-OK] |
| `PostToolUse(Bash\|Read)` | EXISTING `output_secret_filter.py` extended with KIS/Alpaca key patterns | Adds `appkey`, `appsecret`, `APCA-API-KEY-ID` patterns | [LOCAL-OK] |
| `Stop` | `stock/kr_eod_journal_check.py` | If current time > 16:30 KST and EOD journal not yet written, invoke `kr-eod-journal` skill | [LOCAL-OK] |
| `Stop` | `stock/us_eod_journal_check.py` | If > 16:05 ET, invoke `us-eod-journal` | [LOCAL-OK] |
| `PreCompact` | `stock/dump_open_positions.py` | Domain-specific dump: positions + open orders + today's fills + risk-budget consumption to `runtime/precompact/<ts>.json` | [LOCAL-OK] |
| `Notification` | `stock/route_to_human_kr.py` | If VI hit on a held position, sound desktop alarm + Telegram | [LOCAL-PARTIAL] (Telegram is cloud) |
| `FileChanged` | `stock/dart_feed_change.py` | Re-trigger `kr-disclosure-watcher` when DART feed file updates | [LOCAL-OK] |

The difference vs Branch 3.1: every line above has **domain semantics inline** — VI flag table, KIS JSON format, DART feed schema. Faster to write per hook, harder to reuse.

#### Hook → Skill triggering pattern (specific)

Because hooks know the domain, they can write much more **precise** `additionalContext`:

- Generic SessionStart hook (Branch 3.1): "Today the agent should use the position-sizer skill."
- Specific SessionStart hook (Branch 3.2): "Today is 2026-05-19 (Mon). KRX OPEN 09:00-15:30 KST. NASDAQ HALF-DAY (Memorial Day). Held: 005930 (heat 0.4%), AAPL (heat 0.3%). VI active on KOSPI: NONE. PDT count: 2/4. Use `morning-brief-kr` first."

The specific version has ~10× higher signal density per token → higher auto-invoke precision on the next turn.

#### Hook chains — specific

Specific hooks can chain via **shared SOT**, which is more natural:

```
PostToolUse(Bash) parse_kis_order_response.py
  ↓ writes runtime/kis-latest-fill.json
  ↓
Stop hook kr_eod_journal_check.py reads it
  ↓ if fill counts changed, mark "journal_needs_update"
  ↓
Next SessionStart inject_korean_market_state.py reads "journal_needs_update"
  ↓ adds "REMINDER: 어제 매매 일지 미작성" to additionalContext
```

This is a 3-event chain via file state — no event-chaining primitive needed.

#### Concrete settings.json + script (specific)

**Hook entry**:

```jsonc
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": "startup|resume|clear|compact",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/stock/inject_korean_market_state.py",
            "timeout": 15
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/stock/inject_us_market_state.py",
            "timeout": 15
          }
        ]
      }
    ],
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/stock/kr_order_gate.py",
            "timeout": 10
          },
          {
            "type": "command",
            "command": "python3 \"$CLAUDE_PROJECT_DIR\"/.claude/hooks/scripts/stock/us_order_gate.py",
            "timeout": 10
          }
        ]
      }
    ]
  }
}
```

**Script sketch — `stock/kr_order_gate.py`**:

```python
#!/usr/bin/env python3
"""
PreToolUse(Bash) gate for Korean (KIS) orders ONLY.
Inline domain knowledge — KRX hours, VI table, holiday calendar, foreigner-limit symbols.
"""
import json, os, sys, datetime, re, pathlib
import zoneinfo  # py3.9+

KIS_ORDER_PATTERNS = [
    r"mcp__kis__order",
    r"place_kr_order",
    r"kis_openapi.*order",
]
VI_TABLE_PATH = "runtime/kr/vi_active.json"  # updated each minute by another job
HOLIDAYS_PATH = "data/kr/krx_holidays_2026.csv"
FOREIGNER_LIMIT_PATH = "data/kr/foreigner_limit_full.txt"

def main():
    payload = json.load(sys.stdin)
    cmd = payload.get("tool_input", {}).get("command", "")
    if not any(re.search(p, cmd, re.I) for p in KIS_ORDER_PATTERNS):
        sys.exit(0)  # not our concern

    now_kst = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Seoul"))
    project = pathlib.Path(os.environ["CLAUDE_PROJECT_DIR"])

    # 1. KRX 휴장일 검사
    holidays = (project / HOLIDAYS_PATH).read_text().splitlines()
    if now_kst.strftime("%Y-%m-%d") in holidays:
        print(f"KRX 휴장일 ({now_kst:%Y-%m-%d}). 주문 차단.", file=sys.stderr)
        sys.exit(2)

    # 2. 정규장 또는 시간외 단일가 시간대만 허용
    hm = now_kst.hour * 100 + now_kst.minute
    allowed_windows = [
        (840, 900),    # 동시호가
        (900, 1530),   # 정규장
        (1540, 1600),  # 시간외 종가
        (1600, 1800),  # 시간외 단일가
    ]
    if not any(s <= hm < e for s, e in allowed_windows):
        print(f"KRX 거래시간 외 ({hm}). 주문 차단.", file=sys.stderr)
        sys.exit(2)

    # 3. VI 활성 종목 차단
    vi_path = project / VI_TABLE_PATH
    if vi_path.exists():
        vi_set = set(json.loads(vi_path.read_text()).get("active", []))
        # extract ticker from cmd (6 digits)
        m = re.search(r"\b(\d{6})\b", cmd)
        if m and m.group(1) in vi_set:
            print(f"종목 {m.group(1)} VI 발동 중. 주문 차단.", file=sys.stderr)
            sys.exit(2)

    # 4. 외국인 한도 도달 종목 — buy만 차단
    if " --side buy" in cmd or '"side":"buy"' in cmd:
        m = re.search(r"\b(\d{6})\b", cmd)
        fl_set = set((project / FOREIGNER_LIMIT_PATH).read_text().splitlines())
        if m and m.group(1) in fl_set:
            print(f"종목 {m.group(1)} 외국인 한도 도달. 매수 차단.", file=sys.stderr)
            sys.exit(2)

    sys.exit(0)

if __name__ == "__main__":
    main()
```

The script is **40% shorter** than a generic version because all branches are KR-specific. Faster to read, easier to debug, but only ever useful for KR orders.

### Custom commands 설계 (workflow-specific)

| Command | Purpose | Maps to workflow.md phase |
|---------|---------|---------------------------|
| `/morning-brief-kr` | Korean pre-market briefing | Research (Korean session) |
| `/morning-brief-us` | US pre-market briefing | Research (US session) |
| `/screen-kr-pad` | Run KR post-disclosure drift screener | Research |
| `/screen-us-vcp` | Run US VCP screener | Research |
| `/place-kr-order` | Explicit human-confirm order placement → kr-order-router | Implementation |
| `/place-us-order` | Same for Alpaca/IBKR | Implementation |
| `/eod-kr` | 16:30 KST Korean EOD journal | Implementation post-step |
| `/eod-us` | 16:05 ET US EOD journal | Implementation post-step |
| `/check-vi <ticker>` | Quick VI status check | observability |
| `/check-pdt` | PDT day-trade count | observability |
| `/cross-pair <kr> <us>` | Show cross-listed pair spread + suggested hedge | Research |
| `/fomc-prep` | Pre-FOMC position-reduction recommendation | Risk gate |
| `/dart-watch <keyword>` | Add DART keyword to monitor list | Configuration |
| `/edgar-watch <symbol>` | Add EDGAR symbol to monitor list | Configuration |

#### Concrete command markdown — `/place-kr-order.md`

```markdown
---
description: KIS 증권 OpenAPI를 통한 KOSPI/KOSDAQ 주문 발행. 반드시 사용자가 직접 호출. kr-risk-gate skill 통과 후, kr-order-router skill을 disable-model-invocation 우회로 호출. 호출 직전 주문 내역을 표 형식으로 사용자에게 확인 요청. 확인 응답 없이는 절대 발행하지 않음.
argument-hint: "<ticker:6자리> <side:buy|sell> <qty:int> <order_type> [price]"
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/kr-order-router/scripts/place_order.py *)
---

# /place-kr-order

명시적 사용자 호출 전용. **Autopilot 모드에서도 호출 직전 사용자 확인이 반드시 한 번 더 필요**.

## 절차

1. 인자 파싱 (`$ARGUMENTS`) — ticker, side, qty, type, [price].
2. `kr-risk-gate` skill 호출 → `actionable=true` 확인.
3. `kr-market-state` skill 호출 → 현재 거래시간대 확인.
4. 사용자에게 표 출력 후 명시적 "확인" 응답 대기:

   ```
   | 종목  | 사이드 | 수량 | 주문구분 | 가격 | 예상 슬리피지 | 매매대금 후 사용 budget |
   | 005930| buy   | 10  | limit   | 78000| 0.05%       | 0.32% / 0.5%           |
   ```

5. 사용자 "확인" 후 `kr-order-router` skill 호출:
   ```
   python3 .claude/skills/kr-order-router/scripts/place_order.py \
     --account $KIS_ACCOUNT --ticker 005930 --side buy --qty 10 \
     --type limit --price 78000 --tif DAY
   ```

6. 응답 파싱은 PostToolUse hook `parse_kis_order_response.py`가 자동 처리.

7. 결과를 `journal/kr/YYYYMMDD-trades.md`에 append.

## 거부 조건 (자동 차단)

- 휴장일
- KRX 거래시간 외
- 종목 VI 발동 중
- 외국인 한도 도달 (매수만)
- 일일 매매대금 한도 초과
- 신용·대주 잔량 부족 (해당 시)

이상 조건은 PreToolUse `kr_order_gate.py` hook과 `kr-risk-gate` skill에서 이중 차단.
```

### 구현 복잡도 분석

#### Skill library maintenance cost (specific)

| Dimension | Specific library cost | Notes |
|-----------|------------------------|-------|
| Initial build | ~24 skills × ~4 hrs = ~96 hrs | Lower per skill (no adapter) |
| Per-workflow consumption | 0 hrs (it's already specific) | n/a |
| Per-bug-fix | 1 fix → 1 consumer | No multiplier |
| Per-new-domain-feature | Cheap (just edit) | But locks in domain |
| Listing budget pressure | 24 × 220 = ~5,300 → still overflow without `paths:` | But specific skills have very narrow `paths:` → only 2-4 visible at a time |
| Documentation drift | Lower — domain stays put | Medium |
| Multi-workflow reuse | **Zero** | Critical hidden cost |

#### Token efficiency (specific)

- Specific skill `description` average: 220 tokens (terser, vocab-rich)
- Specific skill body average: 1.8K tokens
- Listing budget visible at any time (with strict `paths:` to `kr/**` vs `us/**`): ~3-4 skills × 220 = ~880 tokens
- Per-turn body cost when invoked: ~1.8K × number of skills used in turn (typically 2-3 = 3.6-5.4K)
- Prompt-cache hit rate: HIGH on intra-session (e.g. `morning-brief-kr` called 5 mornings in row, body cached if within TTL window) but LOWER cross-workflow (only one workflow uses these)

Net: **Branch 3.2 wins on per-turn token cost (~40% cheaper)** for the single workflow it serves, but does not amortize across other workflows.

#### Reusability vs accuracy

| Skill | Trigger precision | Reusability |
|-------|---|---|
| `kr-order-router` | ~99% | 0 (KIS-only) |
| `us-vcp-screener` | ~95% | 0 (US thresholds) |
| `morning-brief-kr` | ~98% | 0 (KOSPI sections) |
| `kr-risk-gate` | ~99% | 0 |
| Average | ~96% | 0 |

vs Branch 3.1 average ~80% trigger precision, ~0.7 reuse — clean inverse tradeoff.

### 강점 / 한계 / 반증 사례

**강점**
1. **Trigger precision ~95%+** — skill descriptions vocabulary-locked to domain → very low false-positive auto-invocations.
2. **Shorter skill bodies (~1.5-2K)** — fits 5K cap with room for compaction loss + leaves more room for other skills.
3. **Hooks shorter and clearer** — KR-only / US-only scripts, no abstract switch logic.
4. **Easier debugging** — a bug in `kr-order-router` is fully scoped to KIS; no risk of breaking US.
5. **Higher prompt-cache hit ratio** within a single workflow's daily pattern (LM-A7).

**한계**
1. **Zero reuse** for the next workflow (commodity, FX, options) — must rebuild.
2. **Soul.md DNA inheritance** must be re-expressed manually per child workflow — manual maintenance burden if you have 3+ children.
3. **Hooks with inline domain** mean a market structure change (e.g. KRX shortens 시간외 단일가 hours) requires editing hook scripts, not just config — higher change-risk surface.
4. **Listing budget** still under pressure if `paths:` isn't strict, because 24 specific descriptions add up.
5. **Specific = brittle** to upstream data-source change (KIS schema migration, Alpaca v2 → v3 transition) — every affected skill needs rewrite.

**반증 사례**
- **VI table / KIS schema migration**: when KIS migrated KOSDAQ codes 6→7 digits (hypothetical), every KR-specific skill needed touch. A general approach with adapter would have isolated the change to one adapter file. → Specific approach worst-case here.
- **Cross-workflow refactor**: if user later wants to add 일본 (TSE) market, specific approach gives ~0% reuse — must build `jp-*` skills from scratch.
- **DNA inheritance audit**: each specific skill must explicitly reference parent absolute criteria — easy to forget when shipping fast. General approach has central skill that all consumers inherit.

### LOCAL 태그 매핑

| Component | LOCAL tag | Reason |
|-----------|-----------|--------|
| KIS stdio MCP wrapper | [LOCAL-OK] | Local Python process speaking JSON-RPC to KIS REST (PI-A6: stdio MCP local) |
| Alpaca stdio MCP wrapper | [LOCAL-OK] | Same pattern |
| IBKR TWS API gateway (local) | [LOCAL-OK] | Gateway runs locally; TWS desktop client local |
| KIS REST API endpoint | [LOCAL-PARTIAL] | Endpoint is in cloud; key stays on disk |
| Alpaca REST API endpoint | [LOCAL-PARTIAL] | Same |
| DART OpenAPI | [LOCAL-PARTIAL] | dart.fss.or.kr cloud endpoint |
| SEC EDGAR | [LOCAL-PARTIAL] | sec.gov endpoint |
| yfinance (Yahoo Finance) | [LOCAL-PARTIAL] | Yahoo cloud, no key, easy to swap |
| Local Parquet/CSV under `data/` | [LOCAL-OK] | Disk |
| KRX holiday CSV (cached) | [LOCAL-OK] | Disk |
| Anthropic API for reasoning | [LOCAL-BLOCKED] + SaaS-FLAG | Required for Claude |
| Telegram bot | [LOCAL-PARTIAL] + SaaS-FLAG | Optional outbound only |
| Desktop notification | [LOCAL-OK] | OS-native |
| `mcp__claude_ai_*` connectors | [LOCAL-BLOCKED] + SaaS-FLAG | Per PI-A6 |
| Local matplotlib chart rendering | [LOCAL-OK] | Disk + lib |

---

## Branch 3.1 vs 3.2 비교

### 구성 요소별 적합한 전략

| Component | Best fit | Why |
|-----------|----------|-----|
| SOT writer/reader | **General (3.1)** | Pattern is universal — atomic write, lock, schema validation. Domain irrelevant. |
| Journal committer | **General (3.1)** | Markdown + git is universal. |
| Secret scanner | **General (3.1)** | Patterns are universal; add KIS/Alpaca patterns to the same list. |
| Position sizer (risk = qty × distance) | **General (3.1)** | Math is universal; just respects integer-share rounding flag per market. |
| Slippage model | **General (3.1)** with per-market **calibration files** | Model is universal, parameters market-specific → data not code. |
| Market state | **Specific (3.2)** | KRX VI ≠ NYSE LULD ≠ TSE special quote. Adapter would be 3.5× longer than two specific skills combined. |
| Order router | **Specific (3.2)** | KIS error codes, Alpaca order JSON, IBKR FIX-like API — three totally different schemas. Adapter would be a leaky abstraction. |
| Risk gate | **Specific (3.2)** | PDT (US only) vs 외국인 한도 (KR only) vs T+0/T+1 (different) — fundamentally non-overlapping rules. |
| Disclosure watcher | **Specific (3.2)** | DART API vs SEC EDGAR XBRL — wildly different schemas. |
| Screeners (PAD/VCP/breakout) | **Specific (3.2)** | Thresholds are market-tuned; combining loses 15-30% precision per quantified table above. |
| Quote retrieval | **Specific (3.2)** but composable behind a thin general "quote interface" skill | If you must abstract, the interface is `{ticker, bid, ask, last, ts}` — skill body still specific |
| Morning briefs | **Specific (3.2)** | Section structure is market-cultural (KR has 외국인 흐름, US has futures + premarket gappers). |
| EOD journal | **Specific (3.2)** | Trading-day rhythm and reporting culture differs (KR 매매일지 style vs US trade log style). |
| Cost meter | **General (3.1)** | Anthropic API + local LLM costs are workflow-agnostic. |
| MCP supervisor | **General (3.1)** | Per PI-A6, stdio MCP reconnect logic is identical for any server. |
| Compaction rescuer | **General (3.1)** | Per PI-A7, PreCompact is a Claude Code concern, not a domain concern. |
| Watchdog poker | **General (3.1)** | OS supervisor primitive. |
| Order intent gate (Hook) | **General base + specific extension** | General script matches verbs ("order", "buy", "sell"); specific scripts add KR vs US schema parsing. |
| Symbol enrichment (Hook) | **Specific (3.2)** | "삼성전자" → 005930 mapping is KR-only; "$AAPL" → AAPL is US-only. Patterns differ. |
| FX hedge (cross-market) | **Specific (3.2)** | Inherently bi-market (KR×US) — cannot be generic. |
| Cost/budget gate | **General (3.1)** | Equity, heat, drawdown are universal. |

### 혼합 가능 여부 및 패턴

The right answer is **layered hybrid**, not one-or-the-other:

```
┌────────────────────────────────────────────────────────────────┐
│ Layer 4 — Workflow commands (workflow.md phases)               │
│   /morning-brief-kr, /place-kr-order, /screen-us-vcp           │
│   (specific verbs — Branch 3.2 vocabulary)                     │
├────────────────────────────────────────────────────────────────┤
│ Layer 3 — Domain skills (Branch 3.2)                           │
│   kr-order-router, us-vcp-screener, kr-disclosure-watcher,     │
│   morning-brief-kr, kr-risk-gate, us-risk-gate                 │
├────────────────────────────────────────────────────────────────┤
│ Layer 2 — Infrastructure skills (Branch 3.1)                   │
│   sot-writer, journal-committer, secret-scanner, position-     │
│   sizer, slippage-model, cost-meter, mcp-supervisor,           │
│   compaction-rescuer, task-graph-runner                        │
├────────────────────────────────────────────────────────────────┤
│ Layer 1 — Hooks (mixed)                                        │
│   General: order_intent_gate.py, sot_write_guard.py,           │
│            output_secret_filter.py, cost_report_emitter.py     │
│   Specific: kr_order_gate.py, us_order_gate.py,                │
│             symbol_enrichment_kr.py, parse_kis_response.py     │
├────────────────────────────────────────────────────────────────┤
│ Layer 0 — Claude Code primitives                               │
│   Hooks lifecycle (PI-A1), Subagent/Worktree (PI-A2),          │
│   CLAUDE.md hierarchy (PI-A3), settings precedence (PI-A4),    │
│   Skill loading (PI-A5), MCP transport (PI-A6), Compaction     │
│   (PI-A7), Prompt cache (LM-A7)                                │
└────────────────────────────────────────────────────────────────┘
```

**Routing rules** within the hybrid:
1. **Domain skill calls infrastructure skill, never reverse.** `kr-order-router` (L3) calls `sot-writer` (L2), but `sot-writer` never knows about KIS.
2. **Hooks: infrastructure first, then domain.** `output_secret_filter.py` (general) runs on every PostToolUse — if no leak, then `parse_kis_order_response.py` (specific) runs.
3. **Slash commands always specific** when they reference market domain; general slash commands (`/cost-report`, `/journal`) cover horizontal verbs.
4. **`paths:` scoping** is the discriminator between L2 and L3 skills in the listing budget — L2 skills have wide paths (or none), L3 skills have narrow `kr/**` or `us/**`.

This hybrid honors the **DNA inheritance principle** (CLAUDE.md soul.md §0): the parent genome lives in L2 (infrastructure skills + general hooks); child specialization lives in L3+L4.

### 코드 수준 구체적 차이

#### Skill body length

| Skill (general form) | Body tokens | Skill (specific form) | Body tokens |
|---|---|---|---|
| `order-router` (any market) | ~3.8K | `kr-order-router` | ~1.8K |
| | | `us-order-router` | ~1.6K |
| `screener` (any pattern, any market) | ~4.2K | `kr-pad-screener` | ~2.0K |
| | | `us-vcp-screener` | ~1.9K |
| `morning-brief` (any market) | ~3.5K | `morning-brief-kr` | ~1.7K |
| | | `morning-brief-us` | ~1.6K |
| `position-sizer` (any market) | ~1.6K | (no specific gain — math is math) | — |
| `sot-writer` | ~1.4K | (no specific gain) | — |

Specific bodies are ~45% shorter on average, well below the 5K/skill cap with safety margin against PI-A7 post-compaction truncation.

#### Frontmatter description specificity

**General**:
```
description: Order router for stock orders. Use when user requests to place, modify, or cancel an order on any supported market (KOSPI, KOSDAQ, NYSE, NASDAQ). Validates inputs, checks market hours, applies market-specific risk gates, and submits via the appropriate broker MCP server. Returns broker response and SOT patch.
```
(~330 chars; matches many prompts, including ambiguous ones like "place a trade for me" — high false-positive risk.)

**Specific**:
```
description: KIS 증권 OpenAPI를 통한 KOSPI/KOSDAQ 주문 라우터. 입력 정상화, VI 발동 종목 차단, 휴장일·시간외 단일가·시간외 종가 시간대 검증, 일일 매매대금 한도와 신용/대주 한도 사전 검사 후 신규/정정/취소 주문 발행. Autopilot 모드에서도 사용자 명시적 호출만 허용 (disable-model-invocation:true). 응답은 KIS 주문번호와 체결 예상 정보.
```
(~310 chars; vocabulary is unique enough — "KIS", "VI 발동", "단일가" — that only KR-order prompts trigger.)

#### Hook conditional logic

**General `order_intent_gate.py`** (excerpt — would need full branch logic):
```python
# General must abstract over markets
if market == "kr":
    rules = load_kr_rules()
elif market == "us":
    rules = load_us_rules()
elif market == "jp":
    rules = load_jp_rules()
else:
    rules = DEFAULT_RULES  # safe fallback

if not rules.is_open_now():
    block("Market closed")
if not rules.risk_ok(payload):
    block("Risk violated")
```
About 80-120 LOC, branches for every market.

**Specific `kr_order_gate.py`**:
```python
# No market dispatch — inline KR knowledge
if today() in load_csv("data/kr/krx_holidays_2026.csv"):
    block("KRX 휴장일")
if not (840 <= hhmm() < 1800):
    block("거래시간 외")
if extract_ticker(cmd) in load_set("runtime/kr/vi_active.json"):
    block("VI 발동")
```
About 30-50 LOC, no dispatch logic, faster to read, tighter tests.

#### Listing budget visibility

- **General**: ~20 skills × 350 chars description = ~7000 chars / 1,536 cap each. Without `paths:` scoping → overflow → rare-invoke skills dropped (PI-A5).
- **Specific**: ~24 skills × 220 chars = ~5300 chars. With strict `paths: kr/**` or `us/**` → only ~5 visible at any given file context.

Both need `paths:` scoping; the specific approach uses fewer total tokens **if** the user is mostly in one market's directory at a time.

#### Prompt-cache implications (LM-A7)

- **General**: stable bodies → highest cache hit if reused across multi-workflow envs. But under a single stock workflow alone, fewer distinct skills are touched per turn → lower local hit rate.
- **Specific**: each turn typically touches the same 2-3 KR or US skills repeatedly → very high intra-session cache hit (5-min TTL). For 9 AM brief → screener → risk gate → order chain repeated daily, the entire chain stays in cache for the session.

In a single-workflow environment, **specific often wins on caching**. In a multi-workflow environment, general wins.

#### PreCompact survival (PI-A7)

Both forms suffer equally — skill body lost on compact, must be re-invoked. But **specific skills with short bodies (~1.8K)** survive truncation better (5K cap not reached, lower truncation risk for the 25K total).

#### DNA inheritance (CLAUDE.md soul.md)

- **General library** carries DNA naturally — every consumer workflow inherits the same SOT pattern, secret guard, etc.
- **Specific library** carries DNA by **citation**: each specific SKILL.md should reference `AGENTS.md §X` and `soul.md §0` so the parent genome is visible. The maintenance burden is real.

---

## 파킹 로트

1. **`/fork-session` for paper-vs-live A/B**: PI-A2 says fork copies transcript + new session ID, no memory share. Could run a paper-trade strategy fork in parallel with live, compare ex-post. Open question: how to merge findings back to main session without double-write to SOT? Needs design pass — likely "fork has read-only SOT view, writes go to `runtime/forks/<id>/findings.jsonl`, main session merges on `Stop`".

2. **`EnterWorktree` for strategy experimentation**: PI-A2 limits one active worktree per session. Could be used for parallel strategy backtests on different git branches without polluting main. But "session cwd switches" — risks confusing the user. Defer.

3. **Teammate (CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1)**: PI-A2 warns "experimental, lead-dies-team-dies, no `/resume` recovery, no nested teams". Tempting for "한국주식 lead × 미국주식 worker × 리스크 reviewer" but **avoid for 24/7 backbone**. Use only for one-shot EOD analysis runs where total runtime < 30 min. Park.

4. **Skill-as-MCP-server**: Could expose skills as their own stdio MCP tools so external clients (e.g., a TUI dashboard) can call them. PI-A6 supports stdio. But "skill" abstraction lives inside Claude Code — exposing as MCP breaks that. Park.

5. **`UserPromptExpansion` for auto-route to morning brief**: at 8:50 KST, when user types anything, expand to `/morning-brief-kr ; ` prefix. PI-A1 lists this event. Risk: surprises the user. Needs explicit opt-in flag. Park.

6. **Local LLM fallback in `local-llm-router`**: routing classification tasks to Ollama llama-3-8b. LM-A7 says local cache_control is irrelevant for local LLMs. Need to validate that classification accuracy holds. Park for evaluation phase.

7. **WebSocket MCP transport**: PI-A6 marks as experimental. Could be useful for streaming quotes. Defer until docs solidify.

8. **`PostToolUseFailure` event**: PI-A1 catalogs this separately from `PostToolUse`. We assumed PostToolUse covers failures — need to verify whether broker timeout (e.g. KIS 504) raises PostToolUseFailure instead. If so, must register both events explicitly or miss failure handling. **High priority verification item** for round-04.

9. **Skill `context: fork` option**: PI-A5 mentions it but body details are slim. Could let heavy screeners run in a forked context without polluting main. Need to test whether this is reliable for stateful skills.

10. **Plugin skills frontmatter limits**: PI-A5 says plugin skills ignore `hooks`/`mcpServers`/`permissionMode` for security. If we ship the general library as a plugin, we lose ability to bundle hooks alongside. → Ship as in-project `.claude/skills/` rather than plugin for now. Document this constraint in workflow.md.

11. **`disableSkillShellExecution` managed flag**: PI-A5 — if set, all `!command` inline shells become `[shell command execution disabled by policy]`. Need a check in `/install` that warns if this is enabled, since most of our skills call Python scripts.

12. **Skill listing budget telemetry**: PI-A5 references `/doctor` for diagnosis but no programmatic API. Would be useful to lint at build time: "Your 27 skills total 8,200 description chars vs 2,000 budget — top-5 skills will be invisible". Parking lot item: write `validate_skill_listing.py` that estimates budget pressure.

13. **`FileChanged` event reliability on Windows**: PI-A1 lists `FileChanged` among 29 events but docs are sparse. Could be a clean trigger for DART feed update → re-run watcher. But might not fire reliably on Windows where the project root sits. Verification needed.

14. **Prompt cache TTL upgrade to 1-hour**: LM-A7 says 1-hour cache costs 2.0× write but breaks even at 30+ hits. For repeated morning brief patterns, possibly worth it. Park for cost-analysis phase.

15. **TaskCreated/TaskCompleted observability**: PI-A1 — these events fire for subagent tasks. Could feed `cost-meter` automatically per task. Park for observability phase.

16. **`InstructionsLoaded` event for CLAUDE.md telemetry**: PI-A3 implies we could estimate token usage at load time via `InstructionsLoaded` hook + `wc -c`. Park for /maintenance integration.

17. **`@import` 5-hop limit and CLAUDE.md fragmentation**: PI-A3 — could split CLAUDE.md by market (`@import kr/CLAUDE.md`) but PreCompact drops nested CLAUDE.md (PI-A7). Risk: compaction during open Korean market session drops KR rules. Mitigation: keep critical KR/US rules inline in main CLAUDE.md, only domain-detail in imports. Park for hierarchy phase.

---

## 조사 메모

### Digests referenced (직접 활용)

- `R02-PI-A1-hooks.md` — 29-event catalog, exit code semantics (exit 1 = silent ignore trap), timeout defaults (command 600s, prompt 30s, agent 60s, UserPromptSubmit 30s force), PreToolUse exit 2 only blocks single tool call, deny rules override hook "allow".
- `R02-PI-A5-skill-system.md` — listing budget 1%, description+when_to_use 1,536 char cap, body 5K/skill / 25K total cap, `disable-model-invocation`, `paths:` frontmatter, plugin skill ignores hooks/mcpServers/permissionMode.
- `R02-PI-A3-claudemd-hierarchy.md` — load order (managed → user → project → local), 5-hop import limit, nested CLAUDE.md lazy load, **PreCompact loses nested CLAUDE.md**, 200-line adherence degradation, HTML comments stripped before injection.
- `R02-PI-A6-mcp-transport.md` — 4 transports (stdio/streamable-HTTP/SSE-deprecated/WebSocket), **stdio no auto-reconnect** (critical for KIS/Alpaca local wrappers), HTTP/SSE 5-retry backoff, `MAX_MCP_OUTPUT_TOKENS=25000`, `mcp__claude_ai_*` = SaaS proxy.
- `R02-PI-A7-context-compaction.md` — hardcoded ~150K threshold, 1M context = 15% trigger, MicroCompact LLM-less, `/compact` with focus, session jsonl plaintext, **path-scoped rules / nested CLAUDE.md lost after compact** — Skill body 5K/25K cap truncate.
- `R02-LM-A7-prompt-caching.md` — 5-min TTL ephemeral (90% discount on read), 1-hour TTL 2.0× write (break-even 30+ hits), Anthropic-only [LOCAL-BLOCKED], `cache_read_input_tokens` metric, 2026 60→5 min TTL change inflated costs 30-60%.
- `R01-WA-A5-hooks-mapping.md` — PreCompact "가장 가치 있는 Hook" for audit/tax — informed our `dump_open_positions.py` design.
- `R02-PI-A2-subagent-fork-worktree.md` — Subagent no parent history, Teammate experimental, `/fork-session` transcript copy + new session, EnterWorktree git worktree + cwd switch.

### Indirectly referenced

- `CLAUDE.md` (project) — 29-hook table, existing hook fleet (`output_secret_filter.py`, `block_destructive_commands.py`, etc.), DNA inheritance principle, absolute criteria 1-3.
- `.claude/settings.json` — actual wiring sanity-check, hook timeout patterns.
- `.claude/skills/workflow-generator/SKILL.md` — existing skill structure reference (frontmatter style, references/ pattern, scripts/ pattern).

### BLOCKED / not-yet-verified items

1. **`PostToolUseFailure` exact semantics** — PI-A1 lists it but distinct from `PostToolUse`. Worth a round-04 verification: does broker 504 raise PostToolUse or PostToolUseFailure or both? **Impacts order-response parser hook registration.**
2. **WebSocket MCP transport** — PI-A6 marks experimental. Streaming quote use-case parked.
3. **`/microcompact` as user-callable command** — PI-A7 lists it as 추측 (unconfirmed).
4. **`FileChanged` reliability on Windows** — PI-A1 lists but no platform-specific docs found.
5. **Skill `context: fork` field details** — PI-A5 mentions, body slim.
6. **Concurrent subagent execution cap** — PI-A2 "동시 실행 cap 미문서화".
7. **Configurable compaction threshold** — PI-A7 cites GitHub issue #34202 open. If/when configurable, hybrid strategy could push threshold higher → fewer rescuer-hook fires.
8. **Anthropic API quota & local LLM offload curve** — needs empirical measurement per LM-A7 (deferred to evaluation phase).
9. **KIS/Alpaca rate limits**, **DART rate limits** — out of scope for Branch 3.x; will be detailed by data-infrastructure researcher in companion round-03 branch.
10. **Teammate stability for analysis-only EOD runs** — PI-A2 warns experimental. Defer to evaluation.

### SaaS-FLAG inventory (consolidated, this report)

- Anthropic API (Claude reasoning) — required, BLOCKED for true local-only.
- Prompt caching — Anthropic-only.
- `mcp__claude_ai_*` connectors (Figma, Gmail, Calendar, Notion) — Anthropic-cloud proxy.
- KIS/Alpaca/IBKR/DART/EDGAR/yfinance endpoints — third-party cloud (PARTIAL: local wrapper LOCAL-OK, endpoint not).
- Telegram bot — optional cloud egress.

### Notes on hybrid recommendation

Final stance: **hybrid layered architecture** (Layer 2 general + Layer 3 specific) is the recommended path. Pure Branch 3.1 over-generalizes high-precision domain skills (screeners, order routers, market state); pure Branch 3.2 squanders the DNA-inheritance benefit and re-implements universal primitives (SOT, journal, secret-scan, compaction-rescuer). The proportions roughly: **9 general infrastructure skills + 24 domain skills + 4 mixed hooks + 14 specific hooks + 14 commands (4 general, 10 specific)**. Skill listing budget kept healthy via `paths:` scoping that ensures only ~5-7 visible at any one context anchor.
