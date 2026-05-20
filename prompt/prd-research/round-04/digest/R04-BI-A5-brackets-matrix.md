---
id: R04-BI-A5-brackets-matrix
round: 4
teammate: BI
axis_id: A5
axis_name: Brackets / OCO / Stop-loss 매트릭스 + KIS 클라이언트 시뮬
canonical_axis: broker-brackets-oco-matrix
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§Brackets / OCO / stop-loss 매트릭스", "§KIS 클라이언트 bracket 시뮬레이션"]
tradeoffs:
  - "Native 지원 (Alpaca/IBKR) vs 클라이언트 시뮬 (KR 3종)"
  - "WebSocket 체결 푸시 vs REST polling"
choices_count: 0  # 매트릭스
created_at: 2026-05-19
status: final
confidence: high
source_question: "6 broker × native bracket/OCO/stop-loss 지원 매트릭스 + KR broker 클라이언트 시뮬 패턴."
sources: []
linked: [R04-BI-full, R03-SR-A6-saga-compensation, R02-AT-A6-determinism]
saas_flag: false
notes: |
  KR 3종 모두 native bracket 미지원 — 클라이언트 시뮬 의무. Saga + Resume + Watchdog 필수.
---

# BI A5 — Brackets / OCO / Stop-loss 매트릭스

## Broker × Native 매트릭스

| Broker | Bracket | OCO | Stop-loss attached | Trailing | 시뮬 |
|---|---|---|---|---|---|
| **KIS** | ❌ | ❌ | ❌ | ❌ | **3단계 클라이언트 패턴** (필수) |
| **Alpaca** | ✅ `OrderClass.BRACKET` | ✅ `OrderClass.OCO` | ✅ (bracket 내장) | ✅ TrailingStopOrderRequest | 시뮬 불필요 |
| **IBKR** | ✅ `ib.bracketOrder()` | ✅ `ocaGroup` + `ocaType` | ✅ | ✅ TRAIL order type | 시뮬 불필요 |
| **키움 REST** | 미문서화 | 미문서화 | 미문서화 | 미문서화 | KIS 동등 시뮬 |
| **키움 OpenAPI+** | ❌ | ❌ | ❌ | ❌ | KIS 시뮬 + COM 이벤트 매칭 |
| **LS 증권** | 미문서화 | 미문서화 | 미문서화 | 미문서화 | KIS 시뮬 |

## KIS 클라이언트 bracket 시뮬레이션 (3단계 패턴)

R03-SR-A6 Saga + R02-AR-A5 compensation. **부분 복구 수용** — 슬리피지로 완전 복구 불가.

```python
async def kis_simulated_bracket(symbol, qty, entry_price, tp_price, sl_price):
    """KR broker 공통 패턴. 부분 복구 R02-AR-A5 한계 명시."""
    # 1. Entry order
    entry = await kis_submit(symbol, "buy", qty, entry_price, ord_dvsn="00")
    entry_odno = entry["output"]["ODNO"]

    # 2. Poll fill via WebSocket H0STCNI0 OR REST inquire-ccnl
    filled = await wait_for_fill(entry_odno, timeout=300)
    if not filled:
        await kis_cancel(entry_odno)  # compensate
        raise EntryTimeout

    fill_qty = filled["qty"]

    # 3. Submit TP + SL simultaneously
    tp = await kis_submit(symbol, "sell", fill_qty, tp_price, ord_dvsn="00")
    sl = await kis_submit(symbol, "sell", fill_qty, sl_price, ord_dvsn="02")  # 조건부

    # 4. Monitor — first fill cancels the other
    while True:
        tp_status = await kis_query_order(tp["ODNO"])
        sl_status = await kis_query_order(sl["ODNO"])
        if tp_status == "filled":
            await kis_cancel(sl["ODNO"])
            return {"closed_by": "tp"}
        if sl_status == "filled":
            await kis_cancel(tp["ODNO"])
            return {"closed_by": "sl"}
        await asyncio.sleep(1)
```

## 시뮬 위험 시나리오 + 방어

**위험**: monitor process 죽으면 → TP/SL 잔존 + 모니터 없음 → **양쪽 다 체결 가능 (over-fill)**.

**방어**:
1. SOT 에 bracket state 저장 (`outputs.brackets[id].state = "monitoring"`)
2. Resume 시 (R03-SR-A5) state.yaml 읽어 monitor 재개
3. Watchdog: monitor process 정지 감지 시 즉시 양쪽 cancel + HITL escalation
4. WebSocket `H0STCNI0` 체결 푸시 활용 → polling 회피 + 즉시 반응 (round-04b 정확 protocol)

## ORD_DVSN 별 권장 사용 (KIS)

| ORD_DVSN | 용도 | 권장 |
|---|---|---|
| 00 (지정가) | TP exit | ✅ default |
| 01 (시장가) | 긴급 entry/exit, price=0 | △ HITL 게이트 |
| 02 (조건부 지정가) | SL exit (종가 시장가 전환) | ✅ |
| 05 (장전 시간외) | Pre-market | use case |
| 07 (시간외 단일가) | After-hours single | 정책 결정 (round-04 파킹) |

## Alpaca Native bracket 활용

```python
from alpaca.trading.requests import LimitOrderRequest, TakeProfitRequest, StopLossRequest
from alpaca.trading.enums import OrderClass

req = LimitOrderRequest(
    symbol="AAPL", qty=10, side=OrderSide.BUY,
    time_in_force=TimeInForce.DAY, limit_price=180.0,
    client_order_id=_dedup_key(workflow_id, task_id, attempt, "alpaca"),
    order_class=OrderClass.BRACKET,
    take_profit=TakeProfitRequest(limit_price=200.0),
    stop_loss=StopLossRequest(stop_price=170.0),
)
client.submit_order(req)
```

**Net**: 코드 1줄로 entry+TP+SL 동시 발주 + broker side OCA 관리.

## IBKR Native bracket

```python
contract = Stock("AAPL", "SMART", "USD")
await ib.qualifyContractsAsync(contract)
bracket = ib.bracketOrder("BUY", quantity=10, limitPrice=180.0,
                          takeProfitPrice=200.0, stopLossPrice=170.0)
for o in bracket:  # parent + tp + sl
    ib.placeOrder(contract, o)
```

## 통합 정책 권장

| Broker | 권장 |
|---|---|
| Alpaca / IBKR | **Native bracket 100% 활용** — Saga 부담 0 |
| KR 3종 (KIS / 키움 / LS) | **클라이언트 시뮬 + Saga + Resume + Watchdog 의무** |

## LOCAL 태그

[LOCAL-OK] (모든 시뮬 로직 + WebSocket client 로컬).

## 파킹 로트 (round-04b)

- KIS WebSocket H0STCNI0 정확 protocol (BI-P1)
- 키움 REST native bracket 정확 사양 (BI-P3)
- LS native bracket 정확 사양 (BI-P4 일부)
