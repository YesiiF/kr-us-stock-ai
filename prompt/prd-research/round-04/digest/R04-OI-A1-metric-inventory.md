---
id: R04-OI-A1-metric-inventory
round: 4
teammate: OI
axis_id: A1
axis_name: 36 Metric inventory (LLM + Workflow + Trading + Infra)
canonical_axis: metric-inventory-trading
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§2 Metric inventory"]
choices_count: 36
created_at: 2026-05-19
status: final
confidence: high
source_question: "본 PRD 정량 측정 metric 36개 — LLM/workflow/trading/infra 4 카테고리."
sources: []
linked: [R04-OI-full, R02-AR-A6-observability, R03-VQ-A5-hitl-circuit-killswitch]
saas_flag: false
---

# OI A1 — Metric Inventory (36)

## LLM 메트릭 (10개, R02-AR-A6)

| Metric | Source | Threshold | Frequency |
|---|---|---|---|
| `gen_ai.cache.hit_ratio` | API header | <30% (cost regression) | per call |
| `gen_ai.tokens.input/output` | API | — (누적 일/주) | per call |
| `gen_ai.cost.usd` | Langfuse model pricing | daily >$20 | per call |
| `gen_ai.tool_call.success_rate` | hook log | <95% (5분 window) | 1m |
| `gen_ai.schema_validation.pass_rate` | validate_*.py | <95% (1주 EMA) → L1→L0 | 1m |
| `gen_ai.hallucination_flag.rate` | judge agent (R02-EM-A3) | >5% | 1h |
| `gen_ai.latency.p50/p95/p99` | API wall-clock | p95 >30s | 1m |
| `gen_ai.retry.count` | RB1-RB3 logger | >3/task | 1m |
| `gen_ai.refusal.rate` | response classifier | >1% | 1h |

## 워크플로우 메트릭 (8개)

| Metric | Threshold |
|---|---|
| `workflow.phase.duration_s` | phase >30분 = stall |
| `workflow.task.duration_s` | >5분/task (단순) |
| `workflow.pacs.min_FCL` | <0.6 (1주 평균) → HITL |
| `workflow.calibration.ece` | >0.15 (강등), >0.20 (HALTED) |
| `workflow.judge.disagreement_kappa` | <0.4 → HITL |
| `workflow.retry.escalation` | any → DLQ + HITL |
| `workflow.hitl.escalation_total` | >5/day = trust 의심 |
| `workflow.hitl.rejection_consecutive` | ≥3 → kill-switch |

## 트레이딩 도메인 메트릭 (10개, 실주문 안전)

| Metric | Threshold |
|---|---|
| `trade.daily_pnl_pct` | ≤-2% → kill-switch |
| `trade.drawdown_pct` | >5% → P0 |
| `trade.position.count` | >limit → block-new |
| `trade.broker.api.error_rate` | >30% (5m) → CB |
| `trade.broker.api.consecutive_failures` | ≥3 → CB |
| `trade.broker.disconnected_s` | >30분 → P0 |
| `trade.idempotency.dedup_hits` | >1/sec = duplicate storm |
| `trade.saga.compensation_failure` | any → HALTED |
| `trade.kill_switch.engaged` | bool → P0 |
| `trade.live_paper.divergence_pct` | >50% (1주) → L3→L2 |

## 인프라 메트릭 (8개, node-exporter)

| Metric | Threshold |
|---|---|
| `node.cpu.usage` | >90% (5m) |
| `node.memory.usage` | >85% (5m) |
| `node.disk.free_gb` | <10GB → P0 |
| `node.disk.iops` | sustained >1000 |
| `claude_code.session.active` | ==0 (장시간) |
| `claude_code.context.tokens_used` | >800k (over-compact 예측) |

## 분기 적용

- Branch 5.1 = 전부 (36개)
- Branch 5.2 = 핵심 18개만 SQLite
