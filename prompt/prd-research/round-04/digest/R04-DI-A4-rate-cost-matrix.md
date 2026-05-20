---
id: R04-DI-A4-rate-cost-matrix
round: 4
teammate: DI
axis_id: A4
axis_name: Rate limit + 비용 매트릭스 + per-source 권장
canonical_axis: data-rate-limit-budget
kind: digest
extracted_from: R04-DI-full
extracts_sections: ["§비교 + 권장 (Per-source recommendation)"]
tradeoffs: ["Free tier 한도 vs paid tier 비용 ($22-399/mo)"]
choices_count: 0  # 매트릭스
created_at: 2026-05-19
status: final
confidence: high
source_question: "Per-source 권장 branch 매트릭스 + Net architecture."
sources: []
linked: [R04-DI-full, R04-DI-A1-source-matrix, R04-DI-A2-heavy-cache, R04-DI-A3-on-demand]
saas_flag: false
---

# DI A4 — Per-source 권장 매트릭스

| Source | 권장 branch | 근거 |
|---|---|---|
| DART filings | **2.1** | Immutable, ban-risk scraping, XBRL parsing amortized |
| **SEC EDGAR** | **2.1 mandatory** | 10/s ban → reasoning loop 호출 불가 |
| KRX EOD (data.krx + Open API) | 2.1 | CSV download cron > session-OTP decision-time |
| KRX intraday (KIS) | 2.2 | 20/s headroom, latency-sensitive |
| PyKRX | 2.1 backfill only | Scraping ToS gray |
| BOK ECOS | 2.1 | Macro 일/월; undoc rate → caution |
| FMP fundamentals | 2.1 | Quarterly cadence, pre-fetch on earnings |
| FMP ratios/screener | 2.2 | Volatile, recompute-friendly |
| Polygon (any tier) | 2.2 | Pay-for-live 모델 |
| **Finnhub** | **2.2 primary** | Best free real-time WS |
| Alpha Vantage Free | 2.1 | 25/day quota = 2.2 unusable |
| **yfinance** | 2.1 backfill, **deprecate live** | Fragility (rate clamp, ToS) |
| Tiingo Free | 2.1 | 50 sym/hr free EOD redundancy |
| Stooq | 2.1 | Static CSV redundancy |
| **FRED / ALFRED** | **2.1** | 2/s ceiling + vintage-aware PIT |
| USD/KRW (ECOS) | 2.1 | Official daily fix |
| USD/KRW (Yahoo intraday) | 2.2 | Strategy 필요 시만 |
| Oil/Gold/UST10y/DXY | 2.1 via FRED | Daily series trivial cache |
| VIX | 2.1 EOD + 2.2 intraday | EOD via FRED, intraday vol-targeting 한정 |
| KIS 시세 | 2.2 + 2.1 EOD snapshot | Live + replay |

## Net Architecture (Hybrid biased 2.1)

```
Default: 2.1 cache
Whitelist 2.2:
  - Finnhub WS US quotes (live)
  - KIS WS KR quotes (live)
  - FMP screener/ratios (volatile)
```

## 비용 매트릭스 (월간, Balanced 시나리오)

| 항목 | $/mo | 의무 |
|---|---|---|
| DART (free) | ₩0 | Y |
| KRX (free) | ₩0 | Y |
| BOK ECOS (free) | ₩0 | Y |
| SEC EDGAR (free) | $0 | Y |
| FRED (free) | $0 | Y |
| Finnhub Free | $0 | Y (live US) |
| KIS OpenAPI (account) | ₩0 | Y (live KR) |
| FMP Starter | ~$22 | 옵션 (fundamentals depth) |
| Polygon Starter | $29 | 옵션 (15-min delayed) |
| Tiingo Free | $0 | Y (EOD redundancy) |
| **Balanced 합** | **~$0-22/mo** | Free + optional FMP |
| **Full** 합 | ~$300-450/mo | + Polygon Advanced + Tiingo Power 등 |

## Round-04b 파킹 (data 부분)

- BOK ECOS 정확 rate limit (support ticket)
- KRX OTP 세션 lifetime 정확 측정
- Polygon vs Finnhub WS 정량 비교 (latency / completeness)
- yfinance → Tiingo+Stooq+FMP 마이그레이션 절차
- DART XBRL parser (dart-fss) schema 안정성
