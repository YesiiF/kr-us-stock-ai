---
id: R04-DI-full
round: 4
teammate: DI
axis_id: X
axis_name: Data Integration Specialist 전체 raw (Branch 2.1 Heavy cache + Branch 2.2 On-demand)
canonical_axis: data-source-survey  # 다축
kind: raw
raw_full: true
agent_id: a833238a0103d4d0c
agent_duration_ms: 191494
agent_output_tokens: 57199
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  시장 데이터 30+ source (KR DART/KRX/PyKRX/ECOS + US SEC/FMP/Polygon/Finnhub/AV/yfinance/Tiingo + Cross/Macro FRED 등)
  × 2 캐싱 분기 (Heavy local Parquet vs On-demand) 매트릭스 + LOCAL 태그 + rate limit + 비용 + 4 시나리오 replay sourcing.
sources:
  - "OPENDART OpenAPI Guide (Korean FSS)"
  - "SEC EDGAR Fair Access Policy (10 req/s)"
  - "FMP / Polygon / Finnhub / Tiingo / Alpha Vantage Pricing"
  - "FRED API Terms of Use"
  - "한국은행 ECOS Open API"
  - "PyKRX GitHub + KRX Data Marketplace"
linked:
  - R03-VQ-A7-workflow-regression
  - R03-SR-A2-3-media-separation
  - R02-AR-A4-file-locking
  - R01-SE-A3-data-infrastructure
saas_flag: false
unresolved:
  - "DI-PL-1 KIS exact idempotency window (BI scope)"
  - "DI-PL-2 Polygon Advanced vs Finnhub WS minute-bar 가치 trade-off"
  - "DI-PL-3 BOK ECOS 정확 rate limit (support ticket)"
  - "DI-PL-4 KRX 직접 CSV OTP 세션 lifetime 정확 측정"
  - "DI-PL-5 yfinance deprecation 마이그레이션 절차"
  - "DI-PL-6 FMP vs Polygon redundancy 비용 모델"
  - "DI-PL-7 DART XBRL parser (dart-fss) schema 안정성"
notes: |
  Compressed retry (first attempt 600s timeout). Max 800 lines, WebSearch 8 calls.
  본 raw 는 agent 회신 verbatim — 압축 retry 결과이므로 원본 그대로 보존.
---

I have enough data now (8 WebSearch calls used). Let me compile the report.

# Round-04 / DI — Data Integration (compressed)

Scope: Branch 2.1 (Heavy local cache) vs Branch 2.2 (On-demand fetch) for KR + US + cross/macro sources. Compressed retry after Round-04 stream timeout.

---

## Source matrix

LOCAL tag legend: **[LOCAL-OK]** = fully cacheable offline; **[LOCAL-DEGRADED]** = works locally but freshness depends on cache age; **[LOCAL-BLOCKED]** = real-time/streaming, no offline equivalent; **[LOCAL-LICENSE]** = redistribution license blocks free local caching.

### Korean sources

| Source | Endpoint | Auth | Rate limit | LOCAL tag | Monthly cost | Branch fit |
|---|---|---|---|---|---|---|
| DART OpenAPI (filings list) | `opendart.fss.or.kr/api/list.json` | API key (free, no quota cap) | ~1,000 req/min soft cap (FSS notice) | [LOCAL-OK] — filings immutable once posted | ₩0 | **2.1 cache** — append-only |
| DART OpenAPI (XBRL fin statements) | `opendart.fss.or.kr/api/fnlttSinglAcntAll.json` | API key | same | [LOCAL-OK] | ₩0 | **2.1 cache** |
| DART (raw .xml + attached docs) | `opendart.fss.or.kr/api/document.xml` | API key | same | [LOCAL-OK] — heavy media → R03-SR-A2-3 separation | ₩0 | **2.1 cache (Parquet/blob)** |
| KRX direct (data.krx.co.kr CSV download) | `data.krx.co.kr/contents/MDC/MDI/.../search.do` (POST OTP→CSV) | Browser session OTP | unofficial; ~5-10 req/min safe | [LOCAL-OK] — EOD CSV stable | ₩0 | **2.1 cache** (nightly cron) |
| KRX Open API (krxd) | `openapi.krx.co.kr/svc/...` | API key | 10,000/day per key (typical KRX terms) | [LOCAL-OK] | ₩0 | **2.1 cache** for EOD; **2.2** for intraday |
| PyKRX (lib over KRX+Naver scraping) | `github.com/sharebook-kr/pykrx` | none | self-throttled ~1 req/s (library default) | [LOCAL-OK] for backfill; [LOCAL-BLOCKED] for live | ₩0 | **2.1 backfill**, 2.2 risky (scraping ToS) |
| 한국은행 ECOS | `ecos.bok.or.kr/api/...` | API key (free) | undocumented; advisory "no burst" | [LOCAL-OK] — macro series monthly/daily, immutable | ₩0 | **2.1 cache** (Parquet) |
| KIS OpenAPI (시세) | `openapi.koreainvestment.com:9443/...` | OAuth (24h token) | 20 req/sec REST; WS 41 simult | [LOCAL-BLOCKED] for live; [LOCAL-DEGRADED] for daily | ₩0 (account holder) | **2.2 on-demand** for live, 2.1 for EOD snapshot |

### US sources

| Source | Endpoint | Auth | Rate limit | LOCAL tag | Monthly cost | Branch fit |
|---|---|---|---|---|---|---|
| SEC EDGAR (submissions JSON) | `data.sec.gov/submissions/CIK.json` | User-Agent header (free) | 10 req/sec/IP hard cap (403/10min ban) | [LOCAL-OK] — filings immutable | $0 | **2.1 cache** (mandatory — avoid ban) |
| SEC EDGAR (companyfacts XBRL) | `data.sec.gov/api/xbrl/companyfacts/CIK.json` | User-Agent | 10 req/sec | [LOCAL-OK] | $0 | **2.1 cache** |
| SEC EDGAR (full filing index) | `sec.gov/Archives/edgar/full-index/` | User-Agent | 10 req/sec | [LOCAL-OK] | $0 | **2.1 cache** (bulk DL) |
| FMP Free | `financialmodelingprep.com/api/v3/...` | API key | 250 req/day | [LOCAL-OK] for fundamentals | $0 | **2.1** (small sample only) |
| FMP Starter | same | API key | 300 req/min + 20GB BW/30d | [LOCAL-OK] for fundamentals/ratios | ~$22/mo (annual) | **2.1 cache** ratios + EOD |
| FMP Premium | same | API key | higher RPM + 50GB BW | [LOCAL-OK] | ~$50/mo | **2.1** for full universe |
| Polygon Basic (free) | `api.polygon.io/v2/...` | API key | 5 req/min, EOD only | [LOCAL-DEGRADED] | $0 | **2.1** EOD bootstrap only |
| Polygon Stocks Starter | same | API key | unlimited REST, 15-min delayed, 5y history | [LOCAL-DEGRADED] live, [LOCAL-OK] hist | $29/mo | **2.2** for delayed quotes; 2.1 for hist |
| Polygon Stocks Developer | same | API key | unlimited + minute aggregates | [LOCAL-DEGRADED] | $79/mo | **2.2** + WS streaming |
| Polygon Advanced | same | API key | unlimited + tick + WebSocket real-time | [LOCAL-BLOCKED] live tick | $199-399/mo | **2.2 only** — too expensive vs Finnhub |
| Finnhub Free | `finnhub.io/api/v1/...` | API key | 60 req/min, US only, WS 50 symbols | [LOCAL-DEGRADED] | $0 | **2.2** primary live; 2.1 fundamentals |
| Finnhub Premium | same | API key | higher RPM + intl + full WS | [LOCAL-DEGRADED] | $11.99-99.99/mo | **2.2** primary live data feed |
| Alpha Vantage Free | `alphavantage.co/query?...` | API key | 25 req/day, 5 req/min | [LOCAL-OK] for series | $0 | **2.1** only (quota too tight for 2.2) |
| Alpha Vantage Premium | same | API key | 75-1,200 RPM, no daily cap | [LOCAL-OK] | $50-150/mo | redundant if FMP held; skip |
| yfinance (unofficial Yahoo) | `query1.finance.yahoo.com/...` | none | unofficial; recent rate clamps (~2k req/hr) | [LOCAL-DEGRADED] — ToS gray | $0 | **2.1 backfill only** — fragility flag |
| Tiingo Free | `api.tiingo.com/...` | API key | 50 symbols/hr, 1k req/hr | [LOCAL-OK] EOD | $0 | **2.1 cache** EOD (free) |
| Tiingo Starter/Power | same | API key | 5k/10k+ req/hr | [LOCAL-OK] | $10-50/mo | **2.1 cache** — best free EOD redundancy |
| Stooq (CSV) | `stooq.com/q/d/l/?...` | none | unofficial ~1-2 req/s safe | [LOCAL-OK] | $0 | **2.1 backfill** for yfinance redundancy |

### Cross / Macro

| Source | Endpoint | Auth | Rate limit | LOCAL tag | Monthly cost | Branch fit |
|---|---|---|---|---|---|---|
| FRED (St. Louis Fed) | `api.stlouisfed.org/fred/series/...` | API key (free) | 120 req/min (~2 req/sec) → 429 | [LOCAL-OK] — series immutable revisions | $0 | **2.1 cache** (Parquet) |
| FRED Bulk (ALFRED) | `alfred.stlouisfed.org/...` | API key | same | [LOCAL-OK] — vintage-aware | $0 | **2.1 cache** for PIT-correct backtest |
| USD/KRW — BOK ECOS | `ecos.bok.or.kr/api/...` | API key | undocumented soft cap | [LOCAL-OK] official daily fix | ₩0 | **2.1 cache** — preferred (official) |
| USD/KRW — Yahoo (`KRW=X`) | `query1.finance.yahoo.com/...` | none | yfinance unofficial | [LOCAL-DEGRADED] intraday | $0 | **2.2** for intraday only, **2.1** EOD backup |
| Brent/WTI oil | FRED `DCOILBRENTEU` / `DCOILWTICO` | API key | 120 req/min | [LOCAL-OK] | $0 | **2.1 cache** via FRED |
| Gold (LBMA AM/PM fix) | FRED `GOLDAMGBD228NLBM` | API key | 120 req/min | [LOCAL-OK] | $0 | **2.1 cache** |
| VIX | FRED `VIXCLS` (delayed daily) | API key | 120 req/min | [LOCAL-OK] EOD | $0 | **2.1** EOD; **2.2** intraday via FMP/Finnhub |
| DXY | FRED `DTWEXBGS` (alt: yfinance `DX-Y.NYB`) | API key | 120 req/min | [LOCAL-OK] | $0 | **2.1 cache** |
| UST 10y | FRED `DGS10` | API key | 120 req/min | [LOCAL-OK] | $0 | **2.1 cache** |

---

## Branch 2.1 — Heavy local cache

**관점**: Pre-fetch and persist all reasonably-stable data (filings, EOD bars, fundamentals, macro series) into local SQLite WAL + Parquet, derived from R03-SR-A2-3 3-매체 분리. SOT (state.yaml) stays light; heavy tick/bar data lives in `tick-cache/<symbol>-YYYY-MM-DD.parquet`, fundamentals in `fundamentals.sqlite` (WAL), filings raw in `filings/<CIK>/<accession>/`. The agent at decision time reads only from local store; network access is reserved for: (a) live quote refresh, (b) order placement, (c) scheduled cron backfill. This branch directly amortizes SEC EDGAR's 10 req/sec ceiling and avoids FMP/Finnhub bandwidth burn during reasoning loops.

**Cache schema (5 source examples)**

1. **SEC EDGAR** — `filings/sec/<CIK>/<accession-no>/full-submission.txt` + `submissions.sqlite(cik, accession, form, filed_date, primary_doc)`. Refresh: daily cron, delta by `index.json` last-modified.
2. **DART** — `filings/dart/<corp_code>/<rcept_no>/` (XBRL + attachments) + `dart_corp.sqlite(corp_code, stock_code, corp_name)`. Refresh: hourly during KR market hours.
3. **KRX EOD** — `bars/krx/<symbol>/<YYYY>.parquet` partitioned by year, columns `[date, open, high, low, close, volume, value, mcap]`. Refresh: 16:30 KST cron post-close.
4. **FRED macro** — `macro/fred/<series_id>.parquet` columns `[date, value, vintage_date]` for ALFRED PIT correctness. Refresh: daily 18:00 ET (after FRED release window).
5. **FMP fundamentals** — `fundamentals.sqlite` schema `(symbol, period_end, fiscal_period, statement_type, item, value, currency, retrieved_at)`. Refresh: quarterly post-earnings + on-demand on new filing event.

**강점/한계 (5 bullets)**

- (+) Decision-time latency near-zero; LLM Read tool stays sub-100ms per fetch.
- (+) Hard-rate-limit sources (SEC 10/s, FRED 2/s, Alpha Vantage 25/day free) become non-issues — no risk of ban during agent reasoning.
- (+) Reproducibility: time-machine replay (GFC/COVID/2022/2024-08) works deterministically because cache is committed.
- (-) Disk footprint: full SEC EDGAR XBRL subset ~50-200GB; full US minute bars 5y ~150GB; needs local SSD provisioning early.
- (-) Staleness & corrections: restatements/vintage updates (10-K/A, FRED revisions) require careful upsert + audit trail; cache invalidation is the harder problem.

---

## Branch 2.2 — On-demand fetch

**관점**: Cache nothing aggressively; the agent queries APIs at decision time, relying on per-vendor TTL and pagination. Suitable for live-quote-dominated workflows where staleness >1 minute is unacceptable, or for ultra-narrow universes (5-20 tickers) where pre-fetch is wasteful. Trades disk for bandwidth + provider cost. Compatible only when (a) rate budget covers worst-case query rate, (b) network is reliable, (c) provider redundancy exists for failover. For KRX/DART this branch is borderline-illegal (scraping ToS) when called from agent reasoning loops at high rate.

**Rate limit budget table** (assumed agent makes 100 decisions/day, 5 symbols each, 4 data items per symbol = 2,000 fetches/day)

| Source | Limit | Daily ceiling at limit | 2,000-fetch/day fit? |
|---|---|---|---|
| SEC EDGAR | 10 req/s | 864,000/day | OK in theory, but ban risk if bursty |
| FRED | 2 req/s | 172,800/day | OK |
| FMP Starter | 300 req/min | 432,000/day | OK |
| Finnhub Free | 60 req/min | 86,400/day | OK |
| Alpha Vantage Free | 25 req/day | 25/day | **FAIL** — incompatible with 2.2 |
| Alpha Vantage Premium ($50) | 75 RPM | 108,000/day | OK |
| Polygon Starter | unlimited REST | unlimited | OK (delayed only) |
| Tiingo Free | 1,000 req/hr | 24,000/day | OK |
| yfinance | ~2k req/hr (unofficial) | ~48,000/day | OK but fragility risk |
| KIS OpenAPI | 20 req/s | 1,728,000/day | OK |
| BOK ECOS | undocumented | ~unknown | risky for 2.2 |
| DART | ~1,000 req/min | 1,440,000/day | OK but cache anyway (immutable) |
| KRX direct | informal | ~7,200/day safe | borderline |

**강점/한계 (5 bullets)**

- (+) Zero stale data risk; always live snapshot.
- (+) Storage cost ~zero; no cache invalidation logic.
- (-) Decision latency dominated by network RTT (200-2000ms per fetch); LLM reasoning loop with 10 fetches → 2-20s wallclock added.
- (-) Replay impossible: GFC/COVID time-machine backtest requires cache; 2.2 cannot retroactively fetch intraday from 2008.
- (-) Vendor outage = trading outage; without local cache the agent has no fallback for screening/scoring.

---

## 비교 + 권장 (Per-source recommendation)

| Source | 권장 branch | 근거 |
|---|---|---|
| DART filings | **2.1** | Immutable once posted; ban-risk from scraping reasoning loops; XBRL parsing cost amortized |
| SEC EDGAR | **2.1 (mandatory)** | 10 req/s ban → cannot afford burst from LLM tool calls |
| KRX EOD (data.krx + Open API) | **2.1** | EOD stable; CSV download cron is more reliable than session-OTP at decision-time |
| KRX intraday (KIS) | **2.2** | 20 req/s headroom; latency-sensitive |
| PyKRX | **2.1 backfill only** | Scraping ToS gray; never call from reasoning loop |
| BOK ECOS | **2.1** | Macro daily series; immutable enough; ECOS undocumented limit = caution |
| FMP fundamentals | **2.1** | Quarterly cadence; pre-fetch on earnings event |
| FMP ratios/screener | **2.2** | Volatile, recompute-friendly |
| Polygon (any tier) | **2.2** | Pay-for-live model; cache would waste the subscription |
| Finnhub | **2.2 primary** | Best free real-time WS; the live source-of-record |
| Alpha Vantage Free | **2.1** | 25/day quota = unusable for 2.2; cache historic series via Premium-of-friend or skip |
| yfinance | **2.1 backfill, deprecate live** | Fragility (rate clamps, ToS); flag for replacement |
| Tiingo Free | **2.1** | 50 sym/hr free EOD → redundancy layer for FMP/yfinance |
| Stooq | **2.1** | Static CSV; pure redundancy |
| FRED / ALFRED | **2.1** | 2 req/s ceiling + vintage-aware PIT requirements |
| USD/KRW (ECOS) | **2.1** | Official daily fix; macro series |
| USD/KRW (Yahoo intraday) | **2.2** | Only if intraday FX needed by strategy |
| Oil/Gold/UST10y/DXY | **2.1 via FRED** | Daily series; trivial to cache |
| VIX | **2.1 EOD + 2.2 intraday** | EOD via FRED; intraday only if vol-targeting strategy |
| KIS OpenAPI 시세 | **2.2 + 2.1 EOD snapshot** | Live = 2.2; daily close snapshot persisted for replay |

**Net architecture**: Hybrid biased toward 2.1. Default to cache; whitelist 2.2 for (i) Finnhub WS live US quotes, (ii) KIS live KR quotes, (iii) FMP screener/ratios. Everything else → 2.1.

---

## 4 시나리오 replay 데이터셋 sourcing

For backtest reality-check on GFC (2008-09 ~ 2009-03), COVID (2020-02 ~ 2020-04), 2022 bear (2022-01 ~ 2022-10), 2024-08 vol spike (Aug 5 카르카쇼). Replay requires **2.1 cache mandatory** — none of these can be reconstructed via 2.2 at the required granularity.

| 시나리오 | KR source | US source |
|---|---|---|
| **GFC 2008-09** | PyKRX EOD (KOSPI back to 1980s) + KRX direct CSV; DART filings from 2001; ECOS macro (KOSPI, base rate, FX) | Tiingo EOD (30y); FMP fundamentals 10-K historic; FRED (VIX/DXY/UST10y daily); SEC EDGAR 10-K bulk index |
| **COVID 2020-02~04** | PyKRX 1-min not available pre-KIS; KRX direct CSV daily; DART (감사보고서 지연공시 fact-check); ECOS USD/KRW daily fix | Polygon historical (minute bars from 2003 with $79 tier); Tiingo IEX intraday (free, partial); FMP earnings calendar; FRED |
| **2022 bear** | PyKRX EOD; KIS 분봉 (if subscribed during period, else gap); DART; ECOS rate hikes timeline | Polygon minute bars; FMP fundamentals quarterly; FRED rate path (FEDFUNDS, DFF); SEC 8-K event filings |
| **2024-08-05 spike** | KIS 분봉 (assume already subscribed); KRX direct EOD; DART (no special event filings) | Polygon tick (if Advanced tier active 그때) else Finnhub WS log; FMP intraday quotes; FRED VIXCLS |

**Pre-fetch obligation**: For all 4 scenarios, run an initial bulk-cache job once: (a) SEC EDGAR full-index 2007-2025, (b) PyKRX EOD 2000-2025, (c) FRED macro pull, (d) DART filings 2001-2025 (corp_code list × yearly index). Estimated one-time disk: 80-150GB; one-time wallclock: 24-72h respecting all rate limits.

---

## 파킹 로트

- **KIS OpenAPI exact idempotency window** (Round-04 04-1) — separate from this DI scope; punt to Broker branch.
- **Polygon Advanced vs Finnhub Premium WS tradeoff** — depends on whether minute-bar history matters more than live tick. Re-examine when intraday strategy is locked.
- **BOK ECOS documented rate limit** — unresolved; recommend opening support ticket before relying heavily on 2.2 path for ECOS.
- **KRX direct CSV OTP session lifetime** — empirically ~30min; need supervisor to refresh; document in setup_init.py.
- **yfinance deprecation timeline** — fragility flag; recommend full migration to Tiingo+Stooq+FMP triangulation by EOY 2026.
- **FMP vs Polygon redundancy** — both cover US EOD + fundamentals; cost overlap. Pick one as primary, one as failover. Recommend FMP primary (fundamentals depth), Polygon secondary (intraday).
- **DART XBRL parser** — `dart-fss` library Korean-XBRL specific; verify schema stability before relying on it for filings normalization layer.
- **Translations / glossary** — DART field names (e.g., `bsns_year`, `rcept_no`) must enter `translations/glossary.yaml`; not in this DI scope.

## 메모

- Decision pattern consistently favors **2.1 (heavy cache)** for this PRD: combination of (a) hard rate limits on truly free sources (SEC 10/s, FRED 2/s, Alpha Vantage 25/day), (b) replay-correctness requirement for 4 backtest scenarios, (c) decision-loop latency budget, and (d) absolute-기준 1 (quality) — stale-aware cache with vintage tracking beats raw 2.2 fetch latency every time.
- 2.2 is only justified for **truly live, latency-sensitive, real-time** data: Finnhub WS US quotes, KIS WS KR quotes, optionally FMP intraday screener.
- All cache stores must follow R03-SR-A2-3 3-media separation: state.yaml (light SOT), Parquet (time series), SQLite WAL (dedup/index/journal). Cloud sync folders [LOCAL-BLOCKED] per R02-AR-A4 — local SSD only (D:/ on Windows).
- Cron schedule rough sketch: 06:00 KST DART hourly poll start, 16:30 KST KRX EOD, 17:30 KST KIS daily snapshot, 18:00 ET FRED + SEC EDGAR delta, 22:00 ET FMP quarterly fundamentals (event-driven on earnings).
- Setup_init.py extension: validate that cache path is local disk (not OneDrive/iCloud), validate API keys present for DART/FMP/Finnhub/FRED, run smoke test (1 req each).

Sources:
- [OPENDART OpenAPI Guide (Korean FSS)](https://opendart.fss.or.kr/intro/main.do)
- [SEC EDGAR Fair Access Policy (10 req/s)](https://www.sec.gov/filergroup/announcements-old/new-rate-control-limits)
- [SEC.gov Accessing EDGAR Data](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)
- [FMP Pricing Plans](https://site.financialmodelingprep.com/pricing-plans)
- [Polygon.io Pricing](https://polygon.io/pricing)
- [Finnhub API Rate Limit Docs](https://finnhub.io/docs/api/rate-limit)
- [Finnhub Pricing](https://finnhub.io/pricing)
- [Tiingo Pricing](https://www.tiingo.com/about/pricing)
- [Alpha Vantage Premium API Limits](https://www.alphavantage.co/premium/)
- [FRED API Terms of Use](https://fred.stlouisfed.org/docs/api/terms_of_use.html)
- [한국은행 ECOS Open API](https://ecos.bok.or.kr/api/)
- [PyKRX GitHub](https://github.com/sharebook-kr/pykrx)
- [KRX Data Marketplace](https://data.krx.co.kr/contents/MDC/MAIN/main/index.cmd?locale=en)
