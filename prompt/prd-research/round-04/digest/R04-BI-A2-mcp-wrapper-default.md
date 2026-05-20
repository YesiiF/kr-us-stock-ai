---
id: R04-BI-A2-mcp-wrapper-default
round: 4
teammate: BI
axis_id: A2
axis_name: Branch 1.1 stdio MCP wrapper default (KIS sketch + 6 broker 표준 ABI)
canonical_axis: broker-mcp-vs-vendor-lib
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§Branch 1.1 — Self-built stdio MCP servers"]
tradeoffs:
  - "표준화 (5 ABI 통일) vs 6 process 운영 부담"
  - "MCP transcript observability vs Bash stdout text"
choices_count: 1  # 1.1 default
created_at: 2026-05-19
status: final
confidence: high
source_question: "6 broker × stdio MCP wrapper 가 default 인 이유 + KIS MCP server 구현 sketch + 표준 ABI."
sources: []
linked: [R04-BI-full, R03-OC-A1-orchestration-pattern, R03-SR-A7-kis-dedup, R02-PI-A6-mcp-transport]
saas_flag: false
notes: |
  본 PRD 6 broker 통합 = 1.1 default. 1.2 (script direct) 는 prototype/단일 broker 한정.
---

# BI A2 — Branch 1.1 stdio MCP wrapper (default)

## 핵심 가설

6 broker 를 stdio MCP server 로 wrap → Claude Code 가 표준 `mcp__<broker>__<tool>` 호출.
도구 호출 = JSON-RPC over stdin/stdout. workflow.md / kr-order-router skill / slash command 모두 동일 ABI.

## 5 강점

1. **표준화** — `mcp__kis__submit_order(...)` / `mcp__alpaca__submit_order(...)` 동질. LLM 도구 학습 비용 최소
2. **Observability** — tool call/result 가 Claude Code transcript + `PostToolUse: mcp__*` hook 자동 진입
3. **Permission scoping** — `disable-model-invocation: true` 가 per-MCP tool 적용. Slash command 만 호출 허용 등
4. **의존성 격리** — pykiwoom 32-bit ↔ alpaca-py 64-bit 충돌 회피 (별도 subprocess)
5. **Output size cap** — 25K MCP output (R02-PI-A6) 안전망

## KIS MCP server sketch (kis-mcp.py)

```python
from mcp.server.fastmcp import FastMCP
import httpx, sqlite3, hashlib, json, time, os
from pathlib import Path

mcp = FastMCP("kis")

# Token cache 24h
async def _get_token() -> str:
    now = time.time()
    if TOKEN_CACHE.exists():
        cached = json.loads(TOKEN_CACHE.read_text())
        if cached["expires_at"] - now > 600: return cached["access_token"]
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.post(f"{KIS_BASE_URL}/oauth2/tokenP",
            json={"grant_type":"client_credentials","appkey":KIS_APP_KEY,"appsecret":KIS_APP_SECRET})
        r.raise_for_status()
        data = r.json()
        TOKEN_CACHE.write_text(json.dumps({"access_token": data["access_token"],
            "expires_at": now + int(data.get("expires_in", 86400))}))
        return data["access_token"]

# Kill switch + dedup (R03-SR-A7)
def _check_kill_switch():
    if KILL_SWITCH.exists(): raise RuntimeError(f"KILL_SWITCH active")

def _dedup_key(workflow_id, task_id, attempt):
    return hashlib.sha256(f"{workflow_id}|{task_id}|{attempt}".encode()).hexdigest()[:16]

@mcp.tool()
async def submit_order(workflow_id, task_id, attempt, symbol, side, quantity, price, ord_dvsn="00"):
    """BR-5. HITL gate upstream. Idempotency: client dedup via (workflow_id, task_id, attempt)."""
    _check_kill_switch()
    key = _dedup_key(workflow_id, task_id, attempt)
    conn = sqlite3.connect(DEDUP_DB)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("""CREATE TABLE IF NOT EXISTS order_dedup(
        key TEXT PRIMARY KEY, broker TEXT, submitted_at REAL, response_json TEXT)""")
    # Check 5초 윈도우
    row = conn.execute("""SELECT response_json FROM order_dedup WHERE key=? AND
        (julianday('now') - julianday(datetime(submitted_at, 'unixepoch'))) < (5.0/86400.0)""", (key,)).fetchone()
    if row:
        if row[0] is None:
            raise RuntimeError(f"InFlightUnknown: dedup_key={key}. Check broker UI.")
        return json.loads(row[0])
    conn.execute("INSERT INTO order_dedup VALUES (?, 'kis', ?, NULL)", (key, time.time()))
    conn.commit()
    # Broker call (KIS REST + hashkey)
    tok = await _get_token()
    body = {"CANO": KIS_ACCOUNT, "ACNT_PRDT_CD": KIS_ACCOUNT_PRD, "PDNO": symbol,
            "ORD_DVSN": ord_dvsn, "ORD_QTY": str(quantity),
            "ORD_UNPR": "0" if ord_dvsn == "01" else str(int(price)),
            "EXCG_ID_DVSN_CD": "KRX"}
    hk = await _hashkey(body)
    tr_id = TRID["order_buy"] if side == "buy" else TRID["order_sell"]
    async with httpx.AsyncClient(timeout=10) as c:
        r = await c.post(f"{KIS_BASE_URL}/uapi/domestic-stock/v1/trading/order-cash",
            headers={"authorization": f"Bearer {tok}", "appkey": KIS_APP_KEY,
                     "appsecret": KIS_APP_SECRET, "tr_id": tr_id, "hashkey": hk,
                     "content-type": "application/json"}, json=body)
        payload = r.json()
        if payload.get("rt_cd") != "0":
            conn.execute("UPDATE order_dedup SET response_json=? WHERE key=?",
                         (json.dumps({"reject": payload}), key))
            conn.commit()
            raise RuntimeError(f"KIS reject msg_cd={payload.get('msg_cd')} msg={payload.get('msg1')}")
        conn.execute("UPDATE order_dedup SET response_json=? WHERE key=?",
                     (json.dumps(payload), key))
        conn.commit()
        return payload

if __name__ == "__main__": mcp.run()
```

5 tools: health / get_quote / submit_order (BR-5) / cancel_order / query_positions.

Registration: `claude mcp add kis --command "python D:/agw/brokers/kis-mcp.py" --env KIS_BASE_URL=... --env KIS_APP_KEY=...`.

## Per-broker MCP wrapper 패턴

| Broker | 특이점 |
|---|---|
| KIS | 위 sketch + hashkey + TR_ID 매트릭스 + msg_cd reject parsing |
| Alpaca | alpaca-py + native bracket (`OrderClass.BRACKET`, TakeProfit + StopLoss request) + `client_order_id` |
| IBKR | ib_async + Watchdog + IBC + long-lived `IB` instance (stdio MCP process 자체 long-lived 자연 fit) |
| 키움 REST | KIS sketch 와 거의 동일 (헤더·prefix 차이) |
| 키움 OpenAPI+ legacy | **32-bit worker subprocess** 격리 — 64-bit MCP server front + IPC 위임 |
| LS REST | KIS sketch 와 거의 동일 |

## 한계

1. 6 broker × stdio MCP = 6 process. RAM (~50-100MB 각) + token 갱신 daemon × 6
2. stdio 재연결 없음 (R02-PI-A6) → supervisor 필수 (A6)
3. MCP_TIMEOUT (~10s) 초과 시 호출 fail — KIS hashkey + token + broker 합산 시 근접
4. MAX_MCP_OUTPUT_TOKENS=25K → 잔고 대용량 disk persist + file ref 패턴
5. Long-lived IBKR ib_async + stdio asyncio loop 충돌 (FastMCP async 정확히 따라야)
6. MCP tool schema listing budget (R03-SH-A3 1%/200K cap) — 6 broker × 5 tool = 30 tool description 압박

## LOCAL 태그

stdio MCP wrapper = [LOCAL-OK] (자식 process). 모든 broker REST = [LOCAL-OK]. dedup.sqlite = [LOCAL-OK].
