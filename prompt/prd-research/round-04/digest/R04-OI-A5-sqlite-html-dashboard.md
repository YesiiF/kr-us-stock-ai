---
id: R04-OI-A5-sqlite-html-dashboard
round: 4
teammate: OI
axis_id: A5
axis_name: Branch 5.2 Minimal — File log + SQLite + HTML dashboard
canonical_axis: sqlite-html-dashboard
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§4 Branch 5.2 — Minimal stack"]
tradeoffs: ["RAM <100MB + 0 컨테이너 vs LLM trace 깊이 부족"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "1인 16-32GB PC 적합 minimal stack — JSONL + SQLite + win11toast + jinja2 HTML."
sources: []
linked: [R04-OI-full, R04-OI-A9-stack-comparison]
saas_flag: false
---

# OI A5 — Branch 5.2 Minimal Stack

## 구조

```
.workflow/
├── state.yaml                          # SOT
├── journal.jsonl                       # append-only
├── autopilot-logs/decisions-YYYY-MM-DD.jsonl
├── hitl/{pending,approved,rejected}/
└── metrics.sqlite                      # ingester
```

## Python logging (JSON, redact)

```python
class JsonFormatter(logging.Formatter):
    REDACT_KEYS = {"api_key","token","password","secret","Authorization"}
    def format(self, record):
        d = {"ts": ..., "level": ..., "logger": ...}
        for k in ("run_id","task_id","agent","phase","type"):
            if hasattr(record, k): d[k] = getattr(record, k)
        if hasattr(record, "extra"): d["extra"] = self._redact(record.extra)
        return json.dumps(d, ensure_ascii=False)
    def _redact(self, obj):
        if isinstance(obj, dict):
            return {k: ("***REDACTED***" if k in self.REDACT_KEYS else self._redact(v)) for k,v in obj.items()}
        return obj
```

## SQLite schema (5 테이블)

`metric_runs / metric_tasks / metric_llm_calls / metric_trade_events / metric_alerts`. WAL mode. Idx on `run_id`, `ended_at`, `ts`, `fingerprint`.

## sqlite_ingester.py (daemon)

Tail `journal.jsonl` → INSERT. Cursor file `.sqlite_ingester_cursor`. Background process (Windows Task Scheduler 자동 시작).

```python
def ingest_one(conn, ev):
    t = ev.get("type")
    if t == "task_complete":
        conn.execute("INSERT INTO metric_tasks (...) VALUES (...)", (...))
    elif t == "trade_pnl":
        conn.execute("INSERT INTO metric_trade_events (...) VALUES (...)", (...))
    elif t == "kill_switch":
        # ...
    elif t == "llm_call":
        # task_uid lookup + INSERT
```

## HTML dashboard (`dashboard.py`)

jinja2 + matplotlib → 단일 HTML (base64 PNG). 5 KPI + 3 chart:
- KPI: cost_7d / fail_rate / schema_pass / pacs_avg / kill_engaged_7d
- Chart: pACS trend 30d / daily cost 30d / PnL+DD 30d

nightly Task Scheduler 07:00 생성. NAS mirror 가능 모바일 열람.

## 쿼리 예 (ad-hoc)

```sql
-- 일별 cost
SELECT DATE(ts) day, SUM(cost_usd) FROM metric_llm_calls
GROUP BY day ORDER BY day DESC LIMIT 30;

-- pACS min 추세
SELECT DATE(ended_at) day, AVG(pacs_min), MIN(pacs_min), COUNT(*)
FROM metric_tasks WHERE ended_at >= datetime('now','-7 days') GROUP BY day;

-- agent별 실패율
SELECT agent, SUM(CASE WHEN status='failed' THEN 1 ELSE 0 END)*1.0/COUNT(*)
FROM metric_tasks WHERE ended_at >= datetime('now','-7 days') GROUP BY agent;
```

## 5 강점

1. 0 운영 부담 / RAM <100MB / 디스크 200-500MB 1년
2. portable (USB/NAS/OneDrive 옮겨도 동작)
3. raw text grep / TaskScheduler 친화
4. 의존성 4개 (sqlite3, win11toast, jinja2, matplotlib)
5. 메모리·디스크 트레이딩 PC 무리 X

## 5 한계

1. LLM trace 깊이 부족 (수동 로깅)
2. 시각화 빈약 (정적 PNG, drill-down X)
3. 검색 빈약 (jq + sqlite-utils 수동)
4. multi-process race (WAL 보호 but 100+ 동시 위험)
5. alert routing 빈약 (dedup 만)
