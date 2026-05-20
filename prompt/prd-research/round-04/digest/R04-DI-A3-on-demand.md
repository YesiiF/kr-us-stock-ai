---
id: R04-DI-A3-on-demand
round: 4
teammate: DI
axis_id: A3
axis_name: Branch 2.2 On-demand fetch (live quote whitelist 한정)
canonical_axis: data-caching-strategy  # 다축
kind: digest
extracted_from: R04-DI-full
extracts_sections: ["§Branch 2.2 — On-demand fetch", "§Rate limit budget table"]
tradeoffs: ["Live freshness vs latency + rate limit + replay 불가"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "Branch 2.2 적용 가능 시나리오 + rate limit budget."
sources: []
linked: [R04-DI-full, R04-DI-A2-heavy-cache, R04-DI-A4-rate-cost-matrix]
saas_flag: false
---

# DI A3 — Branch 2.2 On-demand (live only)

## 관점

Cache 0. Agent decision time API 호출. Per-vendor TTL + pagination 의존.

**적합**: live-quote-dominated workflow (staleness >1min 불가), 또는 ultra-narrow universe (5-20 ticker).
**부적합**: agent reasoning loop 에서 SEC EDGAR/DART 호출 (ban/scraping ToS), AV 25/day (incompatible).

## Rate limit budget (2,000 fetches/day 가정 = 100 decisions × 5 sym × 4 item)

| Source | Limit | Daily 가능 | 2,000 fit? |
|---|---|---|---|
| SEC EDGAR | 10/s | 864,000 | OK 이론 but ban risk (bursty) |
| FRED | 2/s | 172,800 | OK |
| FMP Starter | 300/min | 432,000 | OK |
| Finnhub Free | 60/min | 86,400 | OK |
| **Alpha Vantage Free** | **25/day** | **25** | **FAIL** |
| AV Premium | 75 RPM | 108,000 | OK |
| Polygon Starter | unlimited REST | unlimited (delayed) | OK |
| Tiingo Free | 1,000/hr | 24,000 | OK |
| yfinance | ~2k/hr unofficial | ~48,000 | OK but fragility |
| KIS OpenAPI | 20/s | 1,728,000 | OK |
| BOK ECOS | undoc | unknown | **risky** (round-04b) |
| DART | ~1000/min | 1,440,000 | OK but cache anyway |
| KRX direct | informal | ~7,200 safe | borderline |

## 5 강점

1. Stale data risk 0
2. Storage cost ~0
3. Cache invalidation 부담 없음
4. Schema migration 자동 (API 응답 그대로)
5. ultra-narrow universe 에 최적

## 5 한계

1. **Latency**: network RTT 200-2000ms/fetch → reasoning loop 10 fetches = 2-20s wallclock
2. **Replay 불가**: GFC/COVID time-machine 재구성 불가
3. **Vendor outage = trading outage** (cache fallback 없음)
4. **Rate limit ban**: SEC EDGAR 10/s burst → 403/10min ban
5. **Scraping ToS**: KRX/DART/yfinance bursty 호출 위험

## Per-source 권장 (2.2 적용)

- ✅ **Finnhub WS US live**: 2.2 primary (best free WS)
- ✅ **KIS live KR quote**: 2.2 (20/s headroom)
- ✅ FMP screener/ratios: 2.2 (volatile, recompute-friendly)
- ✅ Polygon (any tier): 2.2 (pay-for-live 모델)
- ⚠️ USD/KRW Yahoo intraday: 2.2 (strategy 필요 시만)
- ❌ Alpha Vantage Free: incompatible (25/day)
- ❌ SEC EDGAR: 2.1 mandatory (ban)
- ❌ DART filings: 2.1 (immutable)

## LOCAL 태그

모든 source endpoint = [LOCAL-PARTIAL].
