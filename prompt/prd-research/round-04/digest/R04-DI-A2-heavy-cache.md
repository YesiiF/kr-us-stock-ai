---
id: R04-DI-A2-heavy-cache
round: 4
teammate: DI
axis_id: A2
axis_name: Branch 2.1 Heavy local cache (Parquet + SQLite WAL)
canonical_axis: data-caching-strategy
kind: digest
extracted_from: R04-DI-full
extracts_sections: ["§Branch 2.1 — Heavy local cache"]
tradeoffs: ["디스크 80-150GB 초기 vs 0 latency + ban 회피 + replay 가능"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "Branch 2.1 — 모든 안정적 데이터 (filings/EOD/fundamentals/macro) 로컬 cache."
sources: []
linked: [R04-DI-full, R04-DI-A3-on-demand, R03-SR-A2-3-media-separation]
saas_flag: false
---

# DI A2 — Branch 2.1 Heavy Local Cache (권장 default)

## 관점

Pre-fetch + 영속 (SQLite WAL + Parquet). R03-SR-A2-3 3-매체 분리. SOT 가벼움 / heavy tick 외부 / fundamentals SQLite / filings raw blob. Agent decision time 은 local read only.

## Cache schema 5 예

1. **SEC EDGAR**: `filings/sec/<CIK>/<accession-no>/full-submission.txt` + `submissions.sqlite(cik, accession, form, filed_date, primary_doc)`. Refresh: daily cron, `index.json` delta.

2. **DART**: `filings/dart/<corp_code>/<rcept_no>/` (XBRL + attachments) + `dart_corp.sqlite(corp_code, stock_code, corp_name)`. Refresh: hourly during KR market.

3. **KRX EOD**: `bars/krx/<symbol>/<YYYY>.parquet` partitioned by year, columns `[date, open, high, low, close, volume, value, mcap]`. Refresh: 16:30 KST cron.

4. **FRED macro**: `macro/fred/<series_id>.parquet` columns `[date, value, vintage_date]` for ALFRED PIT. Refresh: daily 18:00 ET (after FRED release).

5. **FMP fundamentals**: `fundamentals.sqlite (symbol, period_end, fiscal_period, statement_type, item, value, currency, retrieved_at)`. Refresh: quarterly + event-driven on new filing.

## 5 강점

1. Decision-time latency 0 (LLM Read tool <100ms)
2. Hard rate limit sources (SEC 10/s, FRED 2/s, AV 25/day) 비활성 — ban 위험 없음
3. **Reproducibility — 4 시나리오 replay 가능** (cache committed)
4. Provider outage 시 fallback (분석/스크리닝 가능)
5. R03-VQ-A6 V4 judge layer 가 stable input 가정 (cache hit)

## 5 한계

1. 디스크 footprint 큼 — SEC EDGAR XBRL subset ~50-200GB, US minute bars 5y ~150GB
2. Staleness 관리 — restatements (10-K/A), FRED revisions → upsert + vintage audit
3. 초기 bulk-cache job (24-72h wallclock)
4. Live data 부적합 (live quote 는 2.2)
5. Cache schema migration 부담 (vendor schema 변경 시)

## Cron schedule (권장)

| 시간 | 작업 |
|---|---|
| 06:00 KST | DART hourly poll 시작 |
| 16:30 KST | KRX EOD cron |
| 17:30 KST | KIS daily snapshot |
| 18:00 ET | FRED + SEC EDGAR delta |
| 22:00 ET | FMP quarterly fundamentals (event-driven) |

## Setup_init.py 검증 (필수 추가)

- Cache path 가 local disk (not OneDrive/iCloud) — R02-AR-A4
- API keys 존재 (DART/FMP/Finnhub/FRED)
- Smoke test 1 req each

## LOCAL 태그

Cache storage (Parquet/SQLite WAL) = [LOCAL-OK]. Endpoint = [LOCAL-PARTIAL].
