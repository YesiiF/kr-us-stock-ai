---
id: R03-WS-A4-orchestrator-claudemd-split
round: 3
teammate: WS
axis_id: A4
axis_name: Orchestrator 역할 + CLAUDE.md / workflow.md split rule
canonical_axis: claudemd-hierarchy  # 다축
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 §Orchestrator agent 역할 + Split rule"
  - "Branch 1.2 §Orchestrator agent 역할 + Split rule"
tradeoffs:
  - "Orchestrator 자율성 (1.1) vs runner 단순성 (1.2)"
  - "CLAUDE.md 비대 (1.1 policy SOT) vs CLAUDE.md 슬림 (1.2 정책 분리)"
  - "Replanning 권한 (1.1) vs 인간 escalation 의무 (1.2)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Orchestrator agent 가 무엇을 책임지고 무엇을 위임하는가. CLAUDE.md 와
  workflow.md 사이의 정책 split 은 어떻게 결정되는가.
sources: []
linked:
  - R03-WS-full
  - R03-OC-A1-orchestration-pattern
  - R02-PI-A3-claudemd-hierarchy
  - R02-PI-A7-context-compaction
saas_flag: false
notes: |
  R02-PI-A3 200-line adherence 절벽 + R02-PI-A7 PreCompact nested CLAUDE.md
  손실이 본 axis 의 핵심 제약.
---

# WS A4 — Orchestrator Role + Split Rule

## Autonomy bounds 비교

### Branch 1.1 (orchestrator = planning agent)

| Decision | Authority |
|---|---|
| Task ordering | Orchestrator |
| Subagent choice | Orchestrator (within capabilities) |
| Parallel fork | Orchestrator |
| Retry count | Orchestrator within `budget.max_retries` |
| Schema | Workflow (orchestrator MUST honor) |
| `forbidden` actions | Workflow (orchestrator MUST refuse) |
| `human_attested` gate | User |
| Saga compensation | Workflow policy (when defined) |

### Branch 1.2 (orchestrator = runner)

| Decision | Authority |
|---|---|
| Step ordering | Workflow (orchestrator MUST follow) |
| Subagent choice | Workflow (exact `@name`) |
| Parallel fork | Workflow (explicit `parallel_group`) |
| Retry count | Workflow (`on_failure.retry`) |
| Saga compensation | Workflow (`on_failure.compensate`) |
| Replanning | **Forbidden** without human escalation |
| `(human)` gate | User |

## CLAUDE.md / workflow.md split rule

### 1.1 (CLAUDE.md = policy SOT, workflow.md = goals)

| In CLAUDE.md (or @import) | In workflow.md |
|---|---|
| Risk policy (max per-trade, max heat) | Per-task `intent` + `exit_criteria` |
| Broker adapter inventory + permissions | Per-task `forbidden` |
| Subagent registry pointers | Per-task `capabilities` |
| Schema registry pointer | Per-task `outputs.schema` |
| Global forbidden | Workflow-level `Forbidden globally` |
| SessionStart restore policy | (orchestrator handles) |
| Context compaction policy | (orchestrator handles PreCompact dump) |
| Lesson decay + regime tag policy | (orchestrator handles) |

### 1.2 (workflow.md = both)

| In CLAUDE.md (or @import) | In workflow.md |
|---|---|
| Global policies (risk caps, forbidden) | Per-step inputs, agent, task, output, verification |
| Subagent prompt body (system prompt) | Reference to `@subagent-name` only |
| Skill registry | (skill auto-load by `paths:`) |
| Schema registry directory | Per-step `schema:` field |
| Project-wide hooks | (nothing) |
| MCP server registry | Per-step adapter usage |

**핵심 차이**: 1.2 의 CLAUDE.md 는 **slim** (정책만), workflow.md 는 verbose
(실행 logic). 1.1 의 CLAUDE.md 는 verbose (정책 + 글로벌 컨텍스트), workflow.md
는 slim (의도만).

## R02-PI-A3 200-line adherence 절벽 적용

| 시나리오 | 1.1 | 1.2 |
|---|---|---|
| 단순 워크플로우 (3-5 step) | CLAUDE.md ~80 lines, workflow.md ~40 lines | CLAUDE.md ~50 lines, workflow.md ~200 lines |
| 복잡 워크플로우 (10-15 step) | CLAUDE.md ~200 lines (절벽 직전), workflow.md ~80 lines | CLAUDE.md ~80 lines, workflow.md ~700 lines |
| 200 lines 절벽 위험 | **1.1 위험** (정책이 CLAUDE.md 에 누적) | 1.2 안전 (workflow.md 비대화 — 그러나 사람 인지 부담) |

→ 1.1 는 `@docs/policies/risk.md`, `@docs/adapters/kis.md` 등 `@import` 분할 필수.

## R02-PI-A7 PreCompact nested CLAUDE.md 손실

R02-PI-A7: "nested CLAUDE.md compaction 후 lost until next read."

→ critical run-time 규칙은 **main CLAUDE.md body** 에 — `@import` 만 해서는 안 됨.
1.1 의 risk policy 가 nested 에 있으면 compact 후 손실 위험.

→ **Mitigation**: critical 정책 (kill-switch trigger, HITL 3대 절대) 은 main
CLAUDE.md inline, 상세 매핑은 import.

## 권장 (PRD §5/§6 입력)

- 본 PRD scope: **1.2 default split** (CLAUDE.md slim, workflow.md explicit).
- 1.1 declarative pocket 의 경우 pocket 내부 CLAUDE.md import 별도 정의 — pocket 경계가 split 경계.
- Critical 정책 (HITL 3대 + kill-switch trigger) 은 main CLAUDE.md inline 의무.
- `@import` 깊이 5-hop 한도 준수 (R02-PI-A3).
- Skill registry 는 자동 `paths:` 로 운영 (R02-PI-A5), CLAUDE.md 에 명시적 카탈로그 불요.
