---
id: R03-VQ-A5-hitl-circuit-killswitch
round: 3
teammate: VQ
axis_id: A5
axis_name: HITL 3대 절대 + circuit breaker + kill-switch 통합 (Real-money safety)
canonical_axis: safety-alignment-theory  # 다축
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["§Real-money safety couplings (양 branch)", "§L0~L3 신뢰 ramp 캘리브레이션"]
tradeoffs:
  - "자율성 (L3) vs 안전 (HITL 3대 절대 불변)"
  - "False alarm pager fatigue vs kill-switch 누락 risk"
choices_count: 0  # 안전 규칙
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  HITL escalation / circuit breaker / kill-switch 의 통합 운영. Knight Capital
  2012 사례 회피.
sources: []
linked: [R03-VQ-full, R03-VQ-A2-blast-radius, R02-AT-A8-safety-alignment, R02-AR-A5-failure-recovery, R02-EM-A8-user-trust-metrics]
saas_flag: false
notes: |
  양 branch 공통 불변. BR-5 는 selective 에서도 strict 와 동등 — 자율성↔안전
  trade-off 에서 안전 우선이 검증 강도와 직교.
---

# VQ A5 — Real-money Safety Couplings

## HITL 3대 절대 (R02-AT-A8 §PRD)

L 레벨 무관 양보 불가:
1. **신규 주문 발행**
2. **손절선 변경**
3. **포지션 사이즈 증액**

= BR-5 IRREVERSIBLE 의 정의 그대로.

## 통합 운영 — `couple_verification_to_safety`

```python
def couple_verification_to_safety(task_result, state):
    # 1. HITL 강제 escalation 조건
    must_hitl = any([
        task_result.contract["blast_radius"] in {"BR-4", "BR-5"} and task_result.state != "PASSED",
        task_result.attempts >= 2 and task_result.contract.get("hitl_gate"),
        task_result.history and task_result.history[-1].get("escalate_hitl"),
        state.calibration_drift_ece > 0.15,    # R02-EM-A8 L2 강등
        state.recent_judge_disagreement_kappa < 0.4,
    ])
    if must_hitl:
        escalate_hitl(task_result, channels=["claude_code_permission", "telegram"])

    # 2. Circuit breaker (R02-AR-A5)
    cb = state.circuit_breakers["broker_api"]
    if cb.consecutive_failures >= 3 or cb.error_rate_5m > 0.3:
        cb.open()  # half-open 30초 후 1건 시범
        block_all_order_tasks(state)

    # 3. Kill-switch
    if state.daily_pnl_pct <= -0.02:           # -2% drawdown
        engage_kill_switch(reason="daily_loss_limit")
    if state.consecutive_hitl_rejected >= 3:    # 사용자 3건 연속 거부
        engage_kill_switch(reason="user_distrust_signal")
    if state.calibration_drift_ece > 0.20:      # L1→L2 gate 위반
        downgrade_trust_level(from_="L2", to_="L1")
```

## L0~L3 신뢰 ramp (R02-EM-A8)

| trust level | strict 동작 | 자동 강등 트리거 |
|---|---|---|
| **L0** (수동) | V0~V3 자동, V4 사람 검토 후 진행 | n/a |
| **L1** (반자동) | V0~V4 자동, BR-4/5 HITL gate | schema rate <95% (1주), 결정성 test 실패 |
| **L2** (승인후 자동) | BR-3 이하 fully auto, BR-4/5 HITL | ECE >0.15 (4주), DD limit 80% 도달 |
| **L3** (완전 자동) | BR-5 도 사후 통지만 | live-paper divergence >50%, pACS평균 <0.6 (1주) |

R02-AT-A8 §HITL 절대 원칙: L3 에서도 HITL 3대 양보 불가.

## Kill-switch trigger 표

| Trigger | 임계 | 동작 |
|---|---|---|
| 일일 PnL | ≤ -2% | kill_switch_active = true → HALTED |
| Calibration drift (ECE) | > 0.20 (4주) | L2→L1 강등 |
| Multi-judge disagreement (κ) | < 0.4 | HITL escalation |
| 사용자 연속 거부 | ≥ 3건 | distrust signal → HALTED |
| Schema validation rate | < 95% (1주) | L1→L0 강등 |
| Live-paper divergence | > 50% | L3→L2 강등 |
| Circuit breaker error rate | > 30% (5분) | broker_api block |
| Saga compensation failure | 임의 | HALTED + notify_human_critical |

## Knight Capital 2012 사례 (R02-AT-A8 / R02-AR-A5)

45분 만에 $440M 손실 — kill-switch 부재 사례.

→ 본 PRD: kill-switch 매 iteration 시작 시 확인 + file-existence 패턴 (`.control/KILL`).

```python
def check_kill_switch(sot):
    if Path(".control/KILL").exists(): return True
    if sot["portfolio"]["risk_budget"]["kill_switch_active"]: return True
    return False
```

## HITL channel 우선순위

1. **Claude Code permission prompt** — 내장, 1차 채널 (R02-AT-A8) [LOCAL-OK]
2. **Telegram bot** — 2차, fault domain 분리 [LOCAL-PARTIAL + SaaS-FLAG]
3. **Desktop notification** (Win toast / macOS NC) — 3차 [LOCAL-OK]
4. **외부 dead-man receiver** — [LOCAL-BLOCKED] (anchor ② 위반)

→ HITL channel 다중화 = single fault domain 회피.

## 권장 (PRD §11/§12 입력)

- HITL 3대 절대 명문화 (L3 양보 불가).
- Kill-switch 6 trigger 정량 임계 명시.
- Circuit breaker 매 외부 API 의무 (R02-AR-A5).
- L0→L3 ramp + 자동 강등 트리거 4건 (schema rate, ECE, divergence, distrust).
- HITL channel 다중화 (permission prompt primary + Telegram secondary).
