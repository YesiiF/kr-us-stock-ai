---
id: R03-SH-A7-hybrid-4layer
round: 3
teammate: SH
axis_id: A7
axis_name: Skills & Hooks 4-Layer 하이브리드 (L0 primitives → L4 commands)
canonical_axis: hybrid-layered-architecture
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§혼합 가능 여부 및 패턴 — Layered Hybrid", "§Routing rules"]
tradeoffs:
  - "L2 general 재사용 (DNA 유전) vs L3 specific 정밀 (도메인 vocabulary)"
  - "Hook general 우선 vs hook specific 도메인"
choices_count: 5  # 5 layers
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  General 3.1 + Specific 3.2 어떻게 5-layer 로 결합되나. DNA 유전 어디서 보존되나.
sources: []
linked: [R03-SH-full, R03-WS-A7-hybrid-pattern, R03-OC-A7-hybrid-4layer, R03-VQ-A8-risk-proportional-hybrid, R03-SR-A8-hybrid-control-data]
saas_flag: false
notes: |
  Hybrid 권장: 9 general L2 + 12-24 specific L3 + 14 commands + 17 hooks +
  Claude Code L0 primitives.
---

# SH A7 — 4-Layer Hybrid Architecture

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

## Routing Rules (Hybrid 안에서)

1. **Domain skill calls infrastructure skill, never reverse**.
   `kr-order-router` (L3) → `sot-writer` (L2). 반대 X.
2. **Hooks: infrastructure first, then domain**.
   `output_secret_filter.py` (general) 먼저 → `parse_kis_order_response.py` (specific) 다음.
3. **Slash commands always specific** when referencing market domain.
   `/cost-report`, `/journal` 은 general 수평 verb.
4. **`paths:` scoping** = L2 vs L3 discriminator in listing budget.
   L2 wide paths (or none); L3 narrow `kr/**` or `us/**`.

## DNA 유전 (CLAUDE.md soul.md §0)

부모 genome 이 L2 + L1 general 에 거주.
자식 specialization 이 L3 + L4 + L1 specific 에 표현.

| 부모 자산 | L2 inheritance |
|---|---|
| `_context_lib.py` SOT_FILENAMES + atomic_write | sot-writer (G01), sot-reader (G02) |
| `restore_context.py` | compaction-rescuer (G18) |
| `update_work_log.py` | task-graph-runner (G20) |
| `output_secret_filter.py` | secret-scanner (G09) |
| `validate_retry_budget.py` RB1-RB3 | retry-budget-manager (G03) |
| reviewer.md / fact-checker.md / translator.md | (Subagent layer 그대로 재사용) |

→ **General L2 = 부모 DNA 유전 자연 표면**. Specific L3 = 자식 specialization.

## 비율 권장 (Phase 3 시나리오별)

| 시나리오 | L0 | L1 hooks | L2 general | L3 specific | L4 commands |
|---|---|---|---|---|---|
| Full-Defensive | (fixed) | 18 (4 gen + 14 spec) | 9 | 24 | 14 (4 gen + 10 spec) |
| **Balanced** | (fixed) | **12 (4 gen + 8 spec)** | **9** | **~12** | **10 (4 gen + 6 spec)** |
| Rapid-Prototype | (fixed) | 6 | 4 | 2 | 5 |

## 비율 정량 — Balanced 권장

총 ~47 컴포넌트. 의존성 모두 [LOCAL-OK] (Anthropic API 제외).
Listing budget (200K context, paths: scoping):
- L2 9 × 350 chars = ~790 tokens
- L3 visible (KR or US working) 12 × 220 chars = ~660 tokens
- Total = ~1,450 tokens (안전 margin 27%)

## 5 영역 hybrid 결합

본 SH 4-Layer + 다른 영역:
- WS Pattern H-1 → L3 specific 의 workflow.md style (Procedural + Declarative pocket)
- OC 4-Layer → L1 daemon + L2 Centralized + L3 Subagents + L4 fork
- VQ Risk-proportional → L2 검증 게이트 + L3 BR 별 차등
- SR Control+Data → L2 FSM transitions + L1-L3 file-based

→ R02-AT-A7 §5 "검증된 인프라 (L2 general + L1 general) 위에 modern agentic (L3 + L4) 얹기" 의 SH 도메인 구현.

세부 통합: [[R03-X-phase234-synthesis]] §Phase 4.
