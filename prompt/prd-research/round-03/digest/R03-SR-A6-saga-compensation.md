---
id: R03-SR-A6-saga-compensation
round: 3
teammate: SR
axis_id: A6
axis_name: Saga compensation (트레이딩 부분 복구 + HITL escalation)
canonical_axis: saga-compensation-trading
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§Saga compensation (R02-AT-A6 / R02-AR-A5)"]
tradeoffs:
  - "보상 명시 (장점) vs 슬리피지로 완전 복구 불가 (한계)"
  - "자동 보상 vs HITL 보고 (보상 실패 시)"
choices_count: 0  # 패턴 + 한계
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Saga compensation 트레이딩 적용 한계와 부분 복구 패턴.
sources: []
linked: [R03-SR-full, R03-SR-A7-kis-dedup, R02-AT-A6-determinism, R02-AR-A5-failure-recovery, R02-AT-A8-safety-alignment]
saas_flag: false
notes: |
  R02-AT-A6: "주문 체결 후 보상 = 반대 주문 → 슬리피지로 완전 복구 불가."
  → 보수적 설계: 부분 손실 수용 + 인간 보고.
---

# SR A6 — Saga Compensation (Trading)

## R02-AT-A6 / R02-AR-A5 한계 (정직 인식)

> **"주문 체결 후 보상 = 반대 주문이지만 슬리피지로 완전 복구 불가."**

트레이딩 Saga 는 **부분 복구만 가능**. PRD 명시 필수 + 사용자 노출.

## submit_orders_with_saga 패턴

```python
def submit_orders_with_saga(orders: list, sot: dict) -> None:
    """Each order has its own compensating action.
    On failure, walk backwards through completed orders."""
    completed = []
    try:
        for order in orders:
            # "in_flight" log BEFORE broker call (R02-AT-A6 idempotency)
            log_order_event("submit_start", order)
            ack = submit_order_with_dedup(order)
            completed.append((order, ack))
            log_order_event("submit_ack", order, ack)
    except OrderRejected as e:
        log_order_event("submit_fail", order, error=str(e))
        # Compensate: cancel each completed-but-not-yet-filled
        for ord_done, ack in reversed(completed):
            try:
                cancel = submit_cancel(ord_done, broker_id=ack["broker_id"])
                log_order_event("compensate_cancel", ord_done, cancel)
            except Exception as cancel_err:
                # Compensation 실패 → 인간 필수 (R02-AR-A5)
                log_order_event("compensate_fail", ord_done, error=str(cancel_err))
                fsm.attempt("kill_switch", {"reason": "compensation_failure"})
                notify_human_critical(
                    f"Saga compensation failed for {ord_done}: {cancel_err}")
                raise
        # Transition HALTED via COMPENSATING
        fsm.attempt("cancel_orders", {})
        fsm.attempt("compensation_complete", {})
```

## transitions.yaml compensation 명시

```yaml
compensations:
  ORDERED:
    compensating_action: "submit_cancel_for_each_pending"
    note: "Slippage may prevent full reversal — book residual P&L."
  RISK_CHECKED:
    compensating_action: "noop"  # nothing irreversible yet
  SIGNAL_GENERATED:
    compensating_action: "noop"
```

→ **명시화 = author 가 한계 인지 강제**. Declarative workflow 가 숨기는 위험을
procedural / FSM 이 노출.

## Rollback strategies (3 종)

### 1. Pre-transition rollback (cheap)
- Action 시작 전이면 state 유지.
- → 외부 부작용 없음, 비용 0.

### 2. Saga compensation (expensive)
- Action 이 외부 부작용 (주문) 발생시켰을 때.
- **완전 복구 보장 X** (R02-AR-A5).
- Compensate fail 시 HITL escalation 의무.

### 3. State restore from checkpoint (last resort)
- Checkpoint 파일 → state.yaml 복사 + transition_log truncate.
- 마지막 phase transition 직후 checkpoint 우선 사용.
- 외부 부작용 (주문) 은 별도 보상 필요 — checkpoint 만으로 충분 X.

## 부분 fill 처리 (R02-AR-A5 시사)

문제: KIS 응답 timeout + 부분 체결 시 SOT 재구성:
- Order qty = 10, broker 응답 = "filled 7, pending 3, timeout".
- 즉시 보상 시 7 매도 + pending 3 취소 → 가능.
- 슬리피지 = 매도 가격 < 매수 가격 → 부분 손실 책정.

→ SR §파킹 잔존 리스크 3: "부분 fill 주문의 saga 복구" round-04 명세 필요.

## 보상 라이브러리 권장

```python
# scripts/saga_rollback_<step>.py 표준 라이브러리
# - SOT field revert (read previous checkpoint, write back)
# - Cache file delete (rm cache/eod/*.parquet)
# - Broker reversal (submit opposite order with dedup key)
```

`on_failure.compensate:` 라인이 referenced. 각 step author 가 매번 재발명
안 하게 표준 라이브러리 의무.

## HITL escalation 조건

| 시나리오 | 동작 |
|---|---|
| Compensation 자동 실행 성공 | log + 다음 워크플로우 진행 |
| Compensation 일부 실패 | HALTED + 인간 검토 |
| Compensation 전체 실패 | kill_switch + notify_human_critical |
| KIS 응답 timeout 부분 체결 | 자동 cancel pending + HITL 보고 |
| Saga 실행 중 compaction | PreCompact dump (in_flight 표시) + 다음 세션 force_compensating |

## L3 자율에서도 양보 불가

R02-AT-A8 HITL 3대 절대:
1. 신규 주문 발행
2. 손절선 변경
3. **포지션 사이즈 증액** ← Compensation 이 cancel + 반대 주문일 때 종종 적용

→ Compensation 자체가 BR-5 액션 → HITL 게이트 통과 의무.

## LOCAL 매핑

| 컴포넌트 | LOCAL |
|---|---|
| Saga compensation library (Python) | [LOCAL-OK] |
| submit_cancel (KIS/Alpaca) | [LOCAL-PARTIAL] (네트워크 endpoint) |
| HITL channel (Claude Code permission prompt) | [LOCAL-OK] |
| notify_human_critical (desktop + Telegram) | [LOCAL-PARTIAL] |
| 외부 dead-man receiver | **[LOCAL-BLOCKED]** (anchor ② 위반) |

## 권장 (PRD §9/§11 입력)

- Saga compensation library 표준화 (`saga_rollback_*.py` 명명).
- 모든 ORDERED state 전이는 `compensating_action` 명시 의무.
- 슬리피지 한계 PRD §11 명문화 — 부분 손실 수용.
- Compensation fail → kill_switch + HITL critical 자동.
- 부분 fill 처리 명세 round-04.
