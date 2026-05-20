---
id: R03-SH-A1-skill-catalog-strategy
round: 3
teammate: SH
axis_id: A1
axis_name: Skill 카탈로그 전략 (General 20 vs Specific 24)
canonical_axis: skill-catalog-strategy
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["Branch 3.1 §Skill 카탈로그 (general-purpose)", "Branch 3.2 §Skill 카탈로그 (stock-workflow-specific)"]
tradeoffs:
  - "Reusability (general 1.0) vs Trigger precision (specific 95%+)"
  - "Body 3.5K (adapter) vs 1.8K (no branching)"
  - "DNA 유전 자연 (general) vs 정밀도 우위 (specific)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  General 20 skill (재사용) vs Specific 24 skill (정밀도) — 본 PRD scope 에서
  어느 쪽이 default 이고 어떻게 hybrid 하나.
sources: []
linked: [R03-SH-full, R02-PI-A5-skill-system, R02-LM-A7-prompt-caching]
saas_flag: false
notes: |
  R02-PI-A5 listing budget 1% + body 5K cap 이 카탈로그 크기의 hard constraint.
---

# SH A1 — Skill Catalog Strategy

## Branch 3.1 General-Purpose (20개)

| # | Skill | 트리거 |
|---|---|---|
| G01 | sot-writer | "update SOT", "write state" |
| G02 | sot-reader | "read SOT", "current state" |
| G03 | retry-budget-manager | "retry failed step", "escalate" |
| G04 | journal-committer | "journal today", "commit journal" |
| G05 | slippage-model | "estimate slippage", "expected fill" |
| G06 | position-sizer | "position size", "how many shares" |
| G07 | time-series-loader | "load price data", "fetch OHLCV" |
| G08 | candle-chart-renderer | "draw chart", "candle PNG" |
| G09 | secret-scanner | "scan for secrets" |
| G10 | data-quality-checker | "verify data quality" |
| G11 | signal-postmortem | "postmortem this trade" |
| G12 | markdown-translator-prep | "prepare translation chunks" |
| G13 | backtest-runner | "run backtest" |
| G14 | local-llm-router | "classify locally", "cheap call" |
| G15 | watchdog-poker | "watchdog ping" |
| G16 | mcp-supervisor | "restart MCP" |
| G17 | cost-meter | "today's spend" |
| G18 | compaction-rescuer | (hook-driven) |
| G19 | notification-router | "notify user" |
| G20 | task-graph-runner | "run pipeline" |

## Branch 3.2 Workflow-Specific (24개)

| # | Skill | 트리거 (KR/US) | disable-model-invocation |
|---|---|---|---|
| S01 | kr-market-state | "시장 상태", "KRX status" | false |
| S02 | us-market-state | "premarket", "RTH" | false |
| S03 | kis-broker-quote | "KOSPI quote", "현재가" | false |
| S04 | alpaca-broker-quote | "AAPL quote" | false |
| S05 | kr-pad-screener | "공시 후 PAD" | false |
| S06 | us-vcp-screener | "VCP setups", "Minervini" | false |
| S07 | kr-disclosure-watcher | "DART 알람" | false |
| S08 | us-edgar-watcher | "8-K alert" | false |
| **S09** | **kr-order-router** | "코스피 주문" | **true** |
| **S10** | **us-order-router** | "Alpaca buy" | **true** |
| S11 | kr-risk-gate | "Korean risk check" | false |
| S12 | us-risk-gate | "PDT check" | false |
| S13 | morning-brief-kr | "장전 브리프" | false |
| S14 | morning-brief-us | "premarket brief" | false |
| S15 | kr-eod-journal | "Korean EOD journal" | false |
| S16 | us-eod-journal | "US EOD journal" | false |
| S17 | pair-kr-us | "ADR arbitrage" | false |
| S18 | cross-fx-hedge | "원화 환전" | false |
| S19 | tax-account-locator-kr | "양도세", "ISA" | false |
| S20 | tax-account-locator-us | "1099-DIV" | false |
| S21 | kr-volume-anomaly | "외인 매수" | false |
| S22 | us-options-flow | "options flow" | false |
| S23 | kr-currency-impact | "원화 강세" | false |
| S24 | us-fomc-watch | "FOMC" | false |

## 정량 비교

| 차원 | General | Specific |
|---|---|---|
| Body 크기 평균 | 3.5K tokens | 1.8K tokens |
| Description 평균 | 350 chars | 220 chars |
| Trigger precision | 75-85% | 95%+ |
| 재사용 (next workflow) | 1.0 (clean) | 0 (rebuild) |
| Per-bug-fix multiplier | n (all consumers) | 1 |
| Listing budget pressure | High | Medium |
| Initial build | ~120 hrs (20 × 6) | ~96 hrs (24 × 4) |

## 결정 매트릭스 (per skill)

| Skill 종류 | 권장 |
|---|---|
| SOT writer/reader / Journal / Secrets / Position-sizer / Slippage / Cost-meter / MCP-supervisor / Compaction-rescuer | **General** (1.0 reuse, math/structure 보편) |
| Market state / Order router / Risk gate / Disclosure / Screener / Morning brief / EOD journal | **Specific** (도메인 vocabulary, 정밀도 우위) |
| Tax locator / Volume anomaly / FX hedge / FOMC | **Specific** (도메인 한정) |

## 본 PRD 권장 (Phase 3 시나리오별)

| 시나리오 | L2 General | L3 Specific | 합 |
|---|---|---|---|
| Full-Defensive | 9 | 24 | 33 |
| **Balanced (권장)** | **9** | **~12** | **~21** |
| Rapid-Prototype | 4 | 2 | 6 |

상세 hybrid 4-Layer: [[R03-SH-A7-hybrid-4layer]].
