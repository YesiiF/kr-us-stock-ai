---
id: R04-BI-A3-vendor-lib-direct
round: 4
teammate: BI
axis_id: A3
axis_name: Branch 1.2 Vendor library direct import (prototype 한정)
canonical_axis: broker-mcp-vs-vendor-lib  # 다축
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§Branch 1.2 — Vendor library direct import"]
tradeoffs:
  - "단순성 (~100 line) vs MCP 표준화 부재"
  - "Latency (MCP RPC 50ms 제거) vs Hook 매핑 분기 어려움"
choices_count: 1  # 1.2 보조
created_at: 2026-05-19
status: final
confidence: high
source_question: "Branch 1.2 vendor library direct import 의 강점·약점·적합 시나리오."
sources: []
linked: [R04-BI-full, R04-BI-A2-mcp-wrapper-default]
saas_flag: false
notes: |
  Branch 1.2 는 1 broker prototype/학습 시나리오 한정. 6 broker 운영 시 1.1 권장.
---

# BI A3 — Branch 1.2 Vendor library direct import

## 핵심 가설

MCP layer 제거. `kr-order-router` skill 의 bash 호출 스크립트 (`run_kr_order.py`) 에 vendor SDK 직접 import. Claude Code Bash tool → script → 직접 broker API.

호출: `python run_kr_order.py --broker kis --side buy --symbol 005930 --qty 10 --price 50000`

## 4 강점

1. **단순성** — MCP wrapper 코드 (~200 line/broker) × 6 = ~1200 line 제거
2. **Latency** — MCP JSON-RPC 왕복 (~50ms) 제거. 직접 SDK 호출
3. **디버깅** — 단일 process. stack trace 가 broker SDK 까지 도달
4. **버전 관리** — `pip install alpaca-py==0.31.0` 명확. MCP server 외부 의존 spec 불요

## Per-broker library import 패턴

| Broker | Library | 권장 |
|---|---|---|
| KIS | httpx + pydantic (또는 python-kis) | 가능 |
| Alpaca | alpaca-py | 가능, native bracket 활용 |
| **IBKR** | ib_async | **약점** — long-lived 자연, script per call = TWS clientId 충돌 |
| 키움 REST | kiwoom-restful | 가능 |
| **키움 OpenAPI+** | pykiwoom (32-bit) | **약점** — subprocess spawn 무거움 |
| LS REST | xingapi or 자체 | 가능 |

## Alpaca script 예 (`run_us_order_alpaca.py`)

```python
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import LimitOrderRequest, TakeProfitRequest, StopLossRequest
from alpaca.trading.enums import OrderSide, TimeInForce, OrderClass

client = TradingClient(os.environ["ALPACA_API_KEY"], os.environ["ALPACA_SECRET_KEY"], paper=True)
req = LimitOrderRequest(
    symbol=args.symbol, qty=args.qty, side=OrderSide(args.side),
    time_in_force=TimeInForce.DAY, limit_price=args.price,
    client_order_id=_dedup_key(args.workflow_id, args.task_id, args.attempt, "alpaca"),
    order_class=OrderClass.BRACKET if (args.tp and args.sl) else OrderClass.SIMPLE,
    take_profit=TakeProfitRequest(limit_price=args.tp) if args.tp else None,
    stop_loss=StopLossRequest(stop_price=args.sl) if args.sl else None,
)
print(client.submit_order(req).json())
```

Exit codes: 0 성공 / 2 broker reject / 3 dedup InFlightUnknown.

## IBKR + 키움 약점

**IBKR**: ib_async `IB` instance + Watchdog long-lived 자연. script per call 시 connect/disconnect ~수초 + clientId 재사용 거부 + TWS 한도 ~10 동시.
→ **우회 옵션 (a) script per call 다른 clientId** = 연결 풀 누적, (b) 별도 daemon + IPC = 사실상 MCP 와 동등 구조.
→ **결론: IBKR 만큼은 Branch 1.1 MCP 가 자연**.

**키움 OpenAPI+**: 매 호출 32-bit subprocess spawn 무거움. Branch 1.2 도 약점 — Branch 1.1 long-lived worker 가 자연.

## 의존성 관리

`requirements.txt` (64-bit):
```
httpx==0.27.0
pydantic==2.8.0
alpaca-py==0.31.0
ib_async==2.1.0
kiwoom-restful==0.4.0
mcp==1.9.0   # MCP 도 병존 시
```

`requirements-kw32.txt` (32-bit separate): pykiwoom==0.3.5, PyQt5==5.15.10.

CCP: broker SDK 업데이트 = BR-4 (잠재 의도 변경). PR 시 paper trading 회귀 테스트 강제 (R03-VQ-A7).

## 한계

1. Skill 마다 별도 script (kr-order-router/, us-order-router/) broker 분기 코드 — 추상화 부재
2. Observability — Bash tool stdout 만 transcript 진입. PostToolUse `Bash` matcher 만 catch, broker 별 구분 어려움
3. Permission — `disable-model-invocation` 가 Bash 전체에 걸림. broker 별 fine-grained 제어 불가
4. Long-lived broker (IBKR, kiwoom legacy) 부자연
5. 단일 process — KIS httpx SSL + ib_async asyncio 공존 시 디버깅 어려움

## 적합 시나리오

| 상황 | Branch 1.2 권장 여부 |
|---|---|
| 6 broker 통합 production | ❌ (1.1 권장) |
| 단일 broker 빠른 prototype | ✅ (script 1개로 충분) |
| Paper trading 학습 | ✅ |
| Slash command level 추상화 가능 시 | △ (1.1 의 ABI 이점 슬래시에서 흡수) |

## LOCAL 태그

[LOCAL-OK] (단일 process, broker 만 외부).
