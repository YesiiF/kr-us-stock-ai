---
id: R03-SH-A4-hook-event-mapping
round: 3
teammate: SH
axis_id: A4
axis_name: Hook event mapping + script sketches (17개 domain hook)
canonical_axis: hook-event-mapping-domain
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§Hook 설계 (이벤트 매핑) 양 branch", "§Concrete settings.json hook entry + script"]
tradeoffs:
  - "General hook 재사용 vs Specific hook 정밀도"
  - "Inline domain logic vs adapter switch"
choices_count: 17  # 17 hook 매핑
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Trading 도메인의 17 hook 매핑이 어떻게 분배되나 — general 4 + specific 13.
sources: []
linked: [R03-SH-full, R03-SH-A5-hook-chain, R02-PI-A1-hooks]
saas_flag: false
notes: |
  R02-PI-A1 29-event catalog 중 trading 도메인 매핑. exit 2 = blocking,
  exit 1 = silent ignore trap.
---

# SH A4 — Hook Event Mapping

## General hooks (Branch 3.1 — 6개)

| Event | Script | 목적 |
|---|---|---|
| SessionStart | `general/market_calendar_loader.py` | KRX + NYSE/NASDAQ holiday CSV → additionalContext |
| SessionStart | `general/mcp_health_check.py` | stdio MCP 재연결 없음 (R02-PI-A6) — health verify |
| UserPromptSubmit | `general/symbol_enrichment.py` | 6자리/3-5자 ticker 자동 quote inject |
| PreToolUse(Bash) | `general/order_intent_gate.py` | 주문 verb 패턴 차단 (AUTOPILOT + 시간 + risk budget) |
| Stop | `general/journal_autocommit.py` | SOT/journal 변경 시 git commit |
| PreCompact | `general/critical_state_dump.py` | 미체결 주문 + position dump (R02-PI-A7) |

## Specific hooks (Branch 3.2 — 11개)

| Event | Script | 인라인 도메인 로직 |
|---|---|---|
| SessionStart | `stock/inject_korean_market_state.py` | KRX 휴장일 CSV, KIS token freshness, KOSPI VI flag table |
| SessionStart | `stock/inject_us_market_state.py` | NYSE/NASDAQ holidays, half-day, FOMC dates |
| SessionStart | `stock/load_open_orders_kr.py` | KIS 미체결 주문 복구 |
| SessionStart | `stock/load_open_orders_us.py` | Alpaca 미체결 주문 복구 |
| UserPromptSubmit | `stock/symbol_enrichment_kr.py` | 005930 또는 "삼성전자" → KIS quote + 외인비율 + DART 최신 |
| UserPromptSubmit | `stock/symbol_enrichment_us.py` | $AAPL → Alpaca quote + last 8-K |
| PreToolUse(Bash) | `stock/kr_order_gate.py` | KIS order pattern + 휴장일 + VI 차단 + 외국인 한도 |
| PreToolUse(Bash) | `stock/us_order_gate.py` | Alpaca/IBKR + PDT + SSR + half-day |
| PreToolUse(Edit\|Write) | `stock/sot_kr_write_guard.py` | kr/state.yaml 쓰기는 kr-order-router 또는 sot-writer 만 |
| PostToolUse(Bash) | `stock/parse_kis_order_response.py` | KIS JSON 응답 → SOT patch |
| PostToolUse(Bash) | `stock/parse_alpaca_order_response.py` | Alpaca JSON 파싱 |
| Stop | `stock/kr_eod_journal_check.py` | 16:30 KST 후 journal 미작성 시 invoke `kr-eod-journal` |
| Stop | `stock/us_eod_journal_check.py` | 16:05 ET 후 journal 미작성 시 invoke `us-eod-journal` |
| PreCompact | `stock/dump_open_positions.py` | 도메인 dump — positions + open orders + risk-budget consumption |
| FileChanged | `stock/dart_feed_change.py` | DART feed 갱신 시 watcher 재실행 |

## settings.json 예시

```jsonc
{
  "hooks": {
    "SessionStart": [{
      "matcher": "startup|resume|clear|compact",
      "hooks": [
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/general/market_calendar_loader.py", "timeout": 20},
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/stock/inject_korean_market_state.py", "timeout": 15},
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/stock/inject_us_market_state.py", "timeout": 15}
      ]
    }],
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/general/order_intent_gate.py", "timeout": 10},
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/stock/kr_order_gate.py", "timeout": 10},
        {"type": "command", "command": "python3 ${CLAUDE_PROJECT_DIR}/.claude/hooks/scripts/stock/us_order_gate.py", "timeout": 10}
      ]
    }]
  }
}
```

## 핵심 hook script 예시 — `stock/kr_order_gate.py`

```python
#!/usr/bin/env python3
"""PreToolUse(Bash) gate for KIS orders ONLY. Inline KR knowledge."""
import json, os, sys, datetime, re, pathlib, zoneinfo

KIS_ORDER_PATTERNS = [r"mcp__kis__order", r"place_kr_order", r"kis_openapi.*order"]
VI_TABLE_PATH = "runtime/kr/vi_active.json"
HOLIDAYS_PATH = "data/kr/krx_holidays_2026.csv"
FOREIGNER_LIMIT_PATH = "data/kr/foreigner_limit_full.txt"

def main():
    payload = json.load(sys.stdin)
    cmd = payload.get("tool_input", {}).get("command", "")
    if not any(re.search(p, cmd, re.I) for p in KIS_ORDER_PATTERNS):
        sys.exit(0)  # not our concern

    now_kst = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Seoul"))
    project = pathlib.Path(os.environ["CLAUDE_PROJECT_DIR"])

    # 1. KRX 휴장일
    if now_kst.strftime("%Y-%m-%d") in (project / HOLIDAYS_PATH).read_text().splitlines():
        print(f"KRX 휴장일. 주문 차단.", file=sys.stderr); sys.exit(2)
    # 2. 정규장/시간외 단일가 시간대
    hm = now_kst.hour * 100 + now_kst.minute
    allowed = [(840,900),(900,1530),(1540,1600),(1600,1800)]
    if not any(s <= hm < e for s,e in allowed):
        print(f"KRX 거래시간 외 ({hm}). 차단.", file=sys.stderr); sys.exit(2)
    # 3. VI 활성 종목
    if (project / VI_TABLE_PATH).exists():
        vi_set = set(json.loads((project / VI_TABLE_PATH).read_text()).get("active", []))
        m = re.search(r"\b(\d{6})\b", cmd)
        if m and m.group(1) in vi_set:
            print(f"종목 {m.group(1)} VI 발동. 차단.", file=sys.stderr); sys.exit(2)
    # 4. 외국인 한도 (buy only)
    if " --side buy" in cmd or '"side":"buy"' in cmd:
        m = re.search(r"\b(\d{6})\b", cmd)
        fl_set = set((project / FOREIGNER_LIMIT_PATH).read_text().splitlines())
        if m and m.group(1) in fl_set:
            print(f"종목 {m.group(1)} 외국인 한도. 매수 차단.", file=sys.stderr); sys.exit(2)

    sys.exit(0)

if __name__ == "__main__": main()
```

→ **40% 짧다** (general dispatch 대비). 도메인 인라인 = 정밀도 + 디버그 용이.

## 3 hook 운영 원칙

1. **exit 2 만 사용** (R02-PI-A1: exit 1 = silent ignore trap).
2. **Inline domain knowledge** (KIS 응답 schema, VI table, DART feed).
3. **Timeout 보수**: UserPromptSubmit ≤30s, command default 600s.
