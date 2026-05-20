---
id: R04-DI-A5-replay-sourcing
round: 4
teammate: DI
axis_id: A5
axis_name: 4 시나리오 replay 데이터셋 sourcing (GFC/COVID/2022/2024-08)
canonical_axis: data-replay-sourcing
kind: digest
extracted_from: R04-DI-full
extracts_sections: ["§4 시나리오 replay 데이터셋 sourcing"]
tradeoffs: ["Bulk-cache 80-150GB 1회 + 24-72h vs replay-correctness"]
choices_count: 4
created_at: 2026-05-19
status: final
confidence: high
source_question: "R03-VQ-A7 의 4 시나리오 replay 데이터셋 KR+US sourcing 매트릭스."
sources: []
linked: [R04-DI-full, R03-VQ-A7-workflow-regression, R04-DI-A2-heavy-cache]
saas_flag: false
---

# DI A5 — 4 시나리오 Replay Sourcing

R03-VQ-A7 regression test 4 시나리오 (GFC / COVID / 2022 bear / 2024-08 spike). Replay = **2.1 cache mandatory** (2.2 reconstruction 불가).

## 시나리오별 sourcing

| 시나리오 | 기간 | KR source | US source |
|---|---|---|---|
| **GFC** | 2008-09-15 ~ 2009-03 | PyKRX EOD (1980s+) + KRX direct CSV + DART (2001+) + ECOS macro | Tiingo EOD (30y) + FMP 10-K + FRED (VIX/DXY/UST10y) + SEC EDGAR bulk |
| **COVID** | 2020-02-19 ~ 2020-04 | KRX direct daily + DART (감사보고서 지연) + ECOS USD/KRW | Polygon historical minute ($79 tier, 2003+) + Tiingo IEX (free partial) + FMP earnings + FRED |
| **2022 bear** | 2022-01 ~ 2022-10 | PyKRX EOD + KIS 분봉 (subscribed 기간만) + DART + ECOS rate hikes | Polygon minute + FMP quarterly + FRED rate path (FEDFUNDS/DFF) + SEC 8-K |
| **2024-08-05 spike** | 2024-08-05 | KIS 분봉 (already subscribed 가정) + KRX EOD | Polygon tick (Advanced active 그때) or Finnhub WS log + FMP intraday + FRED VIXCLS |

## Pre-fetch obligation (1회 bulk-cache job)

| 작업 | 크기 | 시간 |
|---|---|---|
| SEC EDGAR full-index 2007-2025 | ~30-50GB | 8-24h (10/s 준수) |
| PyKRX EOD 2000-2025 | ~5-10GB | 4-8h |
| FRED macro pull (200+ series) | ~500MB | 1-2h |
| DART filings 2001-2025 (corp_code × yearly index) | ~50-80GB | 24-72h |
| **총** | **~85-140GB** | **~24-72h** |

## Cron + 일회 setup

```
초기 bulk job (1회):
  python scripts/bulk_cache.py --source sec --year 2007-2025
  python scripts/bulk_cache.py --source pykrx --year 2000-2025
  python scripts/bulk_cache.py --source fred --series-all
  python scripts/bulk_cache.py --source dart --year 2001-2025

이후 daily delta:
  06:00 KST DART hourly (재공시 추가)
  16:30 KST KRX EOD
  18:00 ET FRED + SEC EDGAR delta
  22:00 ET FMP quarterly (event-driven)
```

## 검증

각 시나리오 replay 시:
1. Cache hit ratio ≥ 99% (network 호출 없이 cache 만으로 backtest 완료 확인)
2. Vintage-aware (ALFRED): 2008-09-15 시점에 알 수 있던 데이터만 사용 (lookahead bias 회피)
3. Daily PnL 재현성: 동일 input + 동일 seed → 동일 PnL (R02-AT-A6 한계 인정)

## LOCAL 태그

전체 [LOCAL-OK] cache. 디스크 SSD 256-512GB 권장.
