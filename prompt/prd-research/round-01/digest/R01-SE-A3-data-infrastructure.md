---
id: R01-SE-A3-data-infrastructure
round: 1
teammate: SE
axis_id: A3
axis_name: 외부 데이터·인프라 매트릭스 (가격/뉴스/저장/알람/주문 SDK)
canonical_axis: external-data-infra
kind: digest
extracted_from: R01-SE-full
extracts_sections: ["§2-B 가격 데이터", "§2-B 뉴스·공시·매크로", "§2-B 영속 저장", "§2-B 알람 채널", "§2-B 주문 실행 SDK"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  Branch B에서 사용할 외부 인프라 후보 매트릭스. 가격·뉴스·공시·매크로·영속 저장·알람·주문 SDK
  각 카테고리별 비교. 무료/유료·로컬 가능·한국+미국 커버리지.
sources:
  - https://opendart.fss.or.kr/intro/main.do
  - https://openapi.krx.co.kr/
  - https://github.com/sharebook-kr/pykrx
  - https://github.com/FinanceData/FinanceDataReader
  - https://github.com/koreainvestment/open-trading-api
  - https://alpaca.markets/
  - https://www.interactivebrokers.com/en/accounts/fees/KSE.php
  - https://motherduck.com/learn/duckdb-vs-sqlite-databases/
linked:
  - R01-SE-full
  - R01-SE-A2-alternative-tools
  - R01-WA-A3-sot-persistence
choices_count: 30  # 다양한 데이터·인프라 후보
tradeoffs:
  - "무료/지연 vs 유료/실시간"
  - "범용성(yfinance) vs 정밀(KIS 실시간)"
  - "단일 통합 SDK(IBKR) vs 시장별 최적(Alpaca + KIS)"
  - "DuckDB(분석) vs SQLite(OLTP)"
saas_flag: false
notes: |
  IEX Cloud 2024-08 종료. IBKR 2024-07 KRX 진출. Polygon WS 월 $79.
  Phase 1: yfinance + FMP free + pykrx + FDR + 한투 KIS + Alpaca + DuckDB+SQLite + Telegram.
---

# 외부 데이터·인프라 매트릭스 (SE × A3)

## 가격 데이터

| 데이터 | 한국 | 미국 | 비용 | 지연/실시간 | 추천 위치 |
|---|---|---|---|---|---|
| **yfinance** | ◎ (KS 접미사) | ◎ | 무료 | 15분 지연/일봉 | 1차 백업, EOD 충분 |
| **FinanceDataReader (FDR)** | ◎ (네이버/KRX 종합) | ◎ | 무료 | EOD | 한국 종목 코드 + KRX 일봉 |
| **pykrx** (KRX 스크래핑) | ◎ | ✗ | 무료 | EOD | 공매도·재무·지수 분류 |
| **KRX OpenAPI** | ◎ | ✗ | 무료(API 키) | EOD | 공식, 신뢰성 최상 |
| **한국투자증권 KIS Open API** | ◎ | ◎ (해외) | 무료(앱키) | 실시간 (20 req/sec) | 한국 본격 운용 시 표준 |
| **FMP** | △ | ◎ | free 250req/day, 유료 | 일/분 | 부모 skill 다수 의존 |
| **Polygon.io** | ✗ | ◎ | free 5/min, 유료 | 실시간 | 미국 실시간 WS 본격용 |
| **Alpha Vantage** | △ | ◎ | free 25/day | 일 | 너무 제한적 |
| **Finnhub** | △ | ◎ | free + WebSocket | 실시간 | **무료 WS — 가성비 최고** |
| **Twelve Data** | △ | ◎ | free 800/day | 일/분 | balance 좋음 |
| **FINVIZ Elite** | ✗ | ◎ | 유료 | EOD | 다수 부모 skill 1차 스크리너 |
| ~~IEX Cloud~~ | - | - | - | - | **2024-08 종료. 제외** |

## 뉴스·공시·매크로

| 소스 | 도메인 | 비용 | 비고 |
|---|---|---|---|
| **OpenDART (FSS)** | 한국 공시 | 무료(API 키) | `OpenDartReader` / `dart-fss` Python lib. 공식 |
| **SEC EDGAR** | 미국 공시 | 무료 | 8-K/10-K/10-Q/13F |
| **FRED (St. Louis Fed)** | 미국 매크로 | 무료 | 금리/실업률/PCE/CPI |
| **NewsAPI** | 일반 뉴스 | free tier 제한 | |
| **WebSearch/WebFetch** | Claude 내장 | 포함 | 가장 유연. 최근 뉴스 1차 |

## 영속 저장

| 옵션 | 적합 용도 |
|---|---|
| **DuckDB + Parquet** | EOD/분봉 대량 분석. 컬럼나 + Parquet 직접 쿼리. **시계열 분석 압도적** |
| **SQLite (WAL)** | 트랜잭션·저널·thesis lifecycle 등 OLTP |
| **혼합 (권장)** | 가격 = DuckDB+Parquet, 트레이드 로그·thesis SOT = SQLite |

(상세는 R01-WA-A3-sot-persistence 참조)

## 알람 채널

| 채널 | 로컬 | 비고 |
|---|---|---|
| **Telegram Bot (python-telegram-bot)** | ◎ (로컬 daemon) | 부모 `telegram:configure`·`telegram:access` skill 존재. 무료 |
| **Desktop notification** (`win10toast`/`plyer`/`notify-py`) | ◎ | OS native |
| **Email SMTP** | ◎ | 신뢰성·아카이브 |
| **Slack/Discord webhook** | ◎ | 팀 협업 시 |

**Heroku/Replit 24/7 호스팅 권유는 anchor ②상 거부** (R01-X-saas-flag-inventory).

## 주문 실행 SDK

| 시장 | SDK | 비고 |
|---|---|---|
| 한국 | **한국투자증권 KIS Open API** (공식 GitHub `koreainvestment/open-trading-api`) | OAuth2, 20 req/sec, LLM 친화 예제 포함 |
| 한국 | **python-kis** (Soju06 커뮤니티) | REST 기반 wrapper |
| 한국/대안 | 이베스트/키움 OpenAPI+ | (추측: COM/Win32 의존 — 운용 비용 증가). E3 파킹 로트 |
| 미국 | **Alpaca** | REST·WebSocket·24/5. 부모 skill `portfolio-manager`이 Alpaca MCP Server 사용 |
| 통합 (KR+US) | **Interactive Brokers (IBKR)** — 2024-07 KRX 추가, 1,800+ 종목 | `ib_insync` / `ib_async`. KRX market data 별도 신청 필요. **유일한 단일 SDK 옵션** |

## Phase 1 권장 1차 스택

```
가격:    yfinance (EOD 보강) + 한투 KIS (KR 실시간) + Finnhub free WS (US)
공시:    OpenDART (KR) + SEC EDGAR (US)
백테스트: vectorbt OSS + backtrader (SE A2)
저장:    SQLite (트랜잭션) + DuckDB+Parquet (시계열)
알림:    Telegram bot + Desktop notify
주문:    한투 KIS (KR) + Alpaca (US)
```

## Phase 2 검토

- IBKR 단일 SDK로 한미 동시 운용 (KRX market data 비용·승인 필요)
- Polygon WS 미국 본격 실시간 (월 $79, E4 파킹 로트)
- vectorbt PRO 도입 검증

## PRD 작성 시 결정 포인트

- 1차 스택에서 어느 도구를 v1 범위에 포함할지
- 각 도구의 폴백 트리 (R01-WA-A2-branching-recovery)
- 키 보관 정책 (KIS 앱키, FMP API 키, Telegram 봇 토큰, Alpaca 키)
- 데이터 캐시 정책 (1일/1시간/실시간 — Branch B PostToolUse Hook 매핑)
- DuckDB + Parquet 단일 view 설계 (KR+US 통합 쿼리 가능)
