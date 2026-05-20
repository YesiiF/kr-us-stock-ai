---
id: R04-DI-A1-source-matrix
round: 4
teammate: DI
axis_id: A1
axis_name: 30+ Data source matrix (KR + US + Cross/Macro)
canonical_axis: data-source-survey
kind: digest
extracted_from: R04-DI-full
extracts_sections: ["§Source matrix"]
tradeoffs: ["Free vs paid tier / endpoint cloud + key local"]
choices_count: 30
created_at: 2026-05-19
status: final
confidence: high
source_question: "KR/US/Cross 시장 데이터 30+ source 의 endpoint + auth + rate limit + LOCAL 태그 + 비용 + Branch fit."
sources: []
linked: [R04-DI-full, R04-DI-A4-rate-cost-matrix, R01-SE-A3-data-infrastructure]
saas_flag: false
---

# DI A1 — Data Source Matrix (30+)

## 핵심 분류 (LOCAL legend)

- [LOCAL-OK]: cacheable offline (immutable filings/EOD/macro)
- [LOCAL-DEGRADED]: works local, freshness depends on cache age
- [LOCAL-BLOCKED]: real-time/streaming, no offline equivalent
- [LOCAL-LICENSE]: redistribution license blocks free cache

## KR Market

| Source | Endpoint | Auth | Rate | LOCAL | $/mo | Branch |
|---|---|---|---|---|---|---|
| DART filings list | opendart.fss.or.kr/api/list.json | API key (free) | ~1000/min soft | [LOCAL-OK] | ₩0 | 2.1 cache |
| DART XBRL fin | /api/fnlttSinglAcntAll.json | API key | same | [LOCAL-OK] | ₩0 | 2.1 cache |
| DART raw .xml | /api/document.xml | API key | same | [LOCAL-OK] | ₩0 | 2.1 cache (Parquet/blob) |
| KRX direct CSV | data.krx.co.kr POST OTP→CSV | Session OTP | ~5-10/min safe | [LOCAL-OK] | ₩0 | 2.1 cache (nightly cron) |
| KRX Open API | openapi.krx.co.kr | API key | 10,000/day | [LOCAL-OK] | ₩0 | 2.1 EOD + 2.2 intraday |
| PyKRX (lib) | KRX+Naver scraping | none | ~1/s self-throttle | [LOCAL-OK] backfill | ₩0 | 2.1 backfill only |
| BOK ECOS | ecos.bok.or.kr/api | API key (free) | undoc soft | [LOCAL-OK] | ₩0 | 2.1 cache |
| KIS 시세 | openapi.koreainvestment.com | OAuth 24h | 20/s REST, WS 41 simult | [LOCAL-BLOCKED] live / [LOCAL-DEGRADED] daily | ₩0 | 2.2 live + 2.1 EOD snapshot |

## US Market

| Source | Auth | Rate | LOCAL | $/mo | Branch |
|---|---|---|---|---|---|
| SEC EDGAR submissions | User-Agent | **10/s ban (403/10min)** | [LOCAL-OK] | $0 | **2.1 mandatory** (avoid ban) |
| SEC EDGAR companyfacts XBRL | User-Agent | 10/s | [LOCAL-OK] | $0 | 2.1 cache |
| SEC EDGAR full index | User-Agent | 10/s | [LOCAL-OK] | $0 | 2.1 bulk DL |
| FMP Free | API key | 250/day | [LOCAL-OK] | $0 | 2.1 sample only |
| FMP Starter | API key | 300/min + 20GB BW | [LOCAL-OK] | ~$22 | 2.1 cache + EOD |
| FMP Premium | API key | higher + 50GB | [LOCAL-OK] | ~$50 | 2.1 full universe |
| Polygon Free | API key | 5/min EOD only | [LOCAL-DEGRADED] | $0 | 2.1 EOD bootstrap |
| Polygon Starter | API key | unlimited REST 15min delay | [LOCAL-DEGRADED]/[LOCAL-OK] hist | $29 | 2.2 delayed + 2.1 hist |
| Polygon Developer | API key | unlimited + minute aggregates | [LOCAL-DEGRADED] | $79 | 2.2 + WS streaming |
| Polygon Advanced | API key | unlimited + tick + WS real-time | [LOCAL-BLOCKED] live tick | $199-399 | 2.2 only |
| Finnhub Free | API key | 60/min US only, WS 50 sym | [LOCAL-DEGRADED] | $0 | **2.2 primary live** + 2.1 fundamentals |
| Finnhub Premium | API key | higher + intl + full WS | [LOCAL-DEGRADED] | $11.99-99.99 | 2.2 primary live |
| Alpha Vantage Free | API key | **25/day** | [LOCAL-OK] series | $0 | **2.1 only** (2.2 FAIL) |
| Alpha Vantage Premium | API key | 75-1200 RPM | [LOCAL-OK] | $50-150 | redundant if FMP — skip |
| yfinance | none | unofficial ~2k/hr | [LOCAL-DEGRADED] + fragility | $0 | 2.1 backfill only |
| Tiingo Free | API key | 50 sym/hr, 1k req/hr | [LOCAL-OK] EOD | $0 | 2.1 cache (free redundancy) |
| Tiingo Starter/Power | API key | 5k/10k+ req/hr | [LOCAL-OK] | $10-50 | 2.1 cache best free EOD |
| Stooq CSV | none | unofficial ~1-2/s | [LOCAL-OK] | $0 | 2.1 backfill |

## Cross / Macro

| Source | Auth | Rate | LOCAL | $/mo | Branch |
|---|---|---|---|---|---|
| FRED | API key (free) | 120/min (~2/s) | [LOCAL-OK] | $0 | 2.1 cache (Parquet) |
| ALFRED (FRED bulk) | API key | same | [LOCAL-OK] vintage | $0 | 2.1 PIT-correct backtest |
| USD/KRW BOK ECOS | API key | undoc soft | [LOCAL-OK] official daily fix | ₩0 | 2.1 preferred |
| USD/KRW Yahoo (KRW=X) | none | yfinance unofficial | [LOCAL-DEGRADED] | $0 | 2.2 intraday only |
| WTI/Brent oil | FRED `DCOILWTICO`/`DCOILBRENTEU` | API key | 120/min | [LOCAL-OK] | 2.1 cache |
| Gold LBMA | FRED `GOLDAMGBD228NLBM` | API key | 120/min | [LOCAL-OK] | 2.1 cache |
| VIX | FRED `VIXCLS` EOD | API key | 120/min | [LOCAL-OK] EOD | 2.1 EOD + 2.2 intraday (FMP/Finnhub) |
| DXY | FRED `DTWEXBGS` | API key | 120/min | [LOCAL-OK] | 2.1 cache |
| UST 10y | FRED `DGS10` | API key | 120/min | [LOCAL-OK] | 2.1 cache |

## 핵심 발견

1. **SEC EDGAR 10/s ban policy** — 2.2 reasoning loop 호출 시 ban 위험. **2.1 cache mandatory**.
2. **Alpha Vantage Free 25/day** = 2.2 incompatible. Premium $50 redundant if FMP.
3. **Polygon Advanced $199-399** vs **Finnhub Premium $11.99-99.99** — 동일 use case 비용 차이 큼. Finnhub WS 가 본 PRD 권장.
4. **yfinance fragility flag** — 2026-05 rate clamp + ToS gray. **Tiingo+Stooq+FMP 삼각 마이그레이션 권장** (EOY 2026).
5. **FRED 2 req/s** + ALFRED vintage 이 PIT-correct backtest 의무.
6. **BOK ECOS rate undocumented** — 2.2 위험, support ticket 권고 (round-04b 파킹).
7. **KRX 직접 CSV OTP 세션 ~30min** — supervisor + setup_init 검증 필수.

## LOCAL 태그 정책

- 모든 source endpoint = [LOCAL-PARTIAL] (endpoint cloud, key/lib local)
- Cache storage (Parquet/SQLite WAL) = [LOCAL-OK]
- Cloud sync 폴더 내 cache = [LOCAL-BLOCKED] (R02-AR-A4)
