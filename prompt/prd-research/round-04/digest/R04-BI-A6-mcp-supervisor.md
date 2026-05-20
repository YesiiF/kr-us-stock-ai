---
id: R04-BI-A6-mcp-supervisor
round: 4
teammate: BI
axis_id: A6
axis_name: stdio MCP 재연결 supervisor + 실패 모드 복구
canonical_axis: mcp-supervisor
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§2.3 Reconnection Supervisor", "§7 실패 모드 + 복구"]
tradeoffs: ["NSSM Service 외부 supervisor vs Hook 기반 재시작 vs in-script self-recovery"]
choices_count: 3
created_at: 2026-05-19
status: final
confidence: high
source_question: "R02-PI-A6 stdio no auto-reconnect 한계 보완 — 3 supervisor 옵션 + 실패 모드별 복구."
sources: []
linked: [R04-BI-full, R02-PI-A6-mcp-transport, R02-AR-A5-failure-recovery, R03-VQ-A5-hitl-circuit-killswitch]
saas_flag: false
---

# BI A6 — MCP Supervisor + 실패 복구

## stdio MCP 재연결 부재 (R02-PI-A6)

stdio MCP **자동 재연결 없음**. server 죽으면 Claude `[server] mcp__broker__*` 호출 시 fail. 3 외부 보호:

### Option (a) NSSM/Windows Service
```
nssm install kis-mcp "C:\Python311\python.exe"
nssm set kis-mcp AppParameters "D:\agw\brokers\kis-mcp.py"
nssm set kis-mcp AppRestartDelay 2000
nssm start kis-mcp
```
한계: Claude Code 가 stdio 로 직접 spawn → 외부 service 와 별개. 의미 약함.

### Option (b) Hook 기반 재시작 (권장)

```python
# .claude/hooks/scripts/mcp_supervisor.py — Stop hook
import subprocess, json, sys
event = json.load(sys.stdin)
out = subprocess.run(["claude", "mcp", "list"], capture_output=True, text=True).stdout
for line in out.splitlines():
    if "dead" in line.lower() or "failed" in line.lower():
        server = line.split()[0]
        if server in ("kis", "alpaca", "ibkr", "kiwoom-rest"):
            subprocess.run(["claude", "mcp", "restart", server], check=False)
```

### Option (c) In-script self-recovery
httpx connection pool retry + 재인증 (token 만료, 502) tenacity 로 재시도. **단 server process 자체 crash 는 self-recovery 불가**.

## 실패 모드 매트릭스 (R02-AR-A5)

| 실패 모드 | KIS | Alpaca | IBKR | 공통 복구 |
|---|---|---|---|---|
| Connection lost mid-order | dedup NULL → InFlightUnknown | client_order_id 재조회 | Watchdog 재연결 + open orders 재조회 | HITL escalation, same key retry → dedup 차단 |
| Partial fill + timeout | inquire-ccnl 잔량 확인 + cancel | order.filled_qty 폴링 | Trade.fills 자동 | Saga 부분 체결 + 잔량 cancel, 슬리피지 한계 |
| Broker server reject | msg_cd EGW00201 등 → CB | HTTP 422/403/429 → CB | errorCode 2100-2169 warning 필터 | CB open 시 order tool block (R03-VQ-A5) |
| Rate limit | 15 req/s token bucket | 200 req/min token bucket | TWS 50/sec pacing | tenacity exp backoff + full jitter (AWS) |
| Token 만료 | 24h auto refresh | N/A (장기 키) | N/A (TWS 로그인) | per-broker 별도 갱신 daemon |
| TWS daily restart | N/A | N/A | Watchdog 자동 + 일요일 수동 | IBC + 일요일 alert |
| stdio MCP crash | server process 죽음 | 동일 | 동일 + Watchdog 정지 | Hook (b) `claude mcp restart` |
| Kill-switch active | submit_order 직전 check → RuntimeError | 동일 | 동일 | R03-VQ-A5: 일 PnL ≤-2% / ECE >0.20 / distrust=3 |

## KIS msg_cd reject code

| 코드 | 의미 | 처리 |
|---|---|---|
| EGW00201 | 초당 거래건수 초과 | rate limit backoff |
| EGW00121 | 잘못된 access token | refresh + retry |
| EGW00123 | 토큰 만료 | refresh + retry |
| APBK0918 | 주문가능금액 부족 | HITL |
| APBK0945 | 호가 단위 오류 | client 검증 강화 |
| APBK0951 | 시장 휴장 | 시장 시간 게이트 |

## 권장 운영

1. **Hook (b) + In-script (c) 조합** — server 자체 crash + transient 모두 대응
2. **dedup.sqlite + circuit breaker + kill-switch** 3중 안전망
3. **stdio MCP 재시작 시 in-flight transaction 누적** (BI-P7 파킹) → 운영 정착 후 측정

## LOCAL 태그

모두 [LOCAL-OK]. NSSM (Windows) / launchd (macOS) / systemd (Linux) OS-native.
