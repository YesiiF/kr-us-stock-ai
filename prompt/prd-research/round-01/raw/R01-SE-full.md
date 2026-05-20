---
id: R01-SE-full
round: 1
teammate: SE
axis_id: full
axis_name: Scenario Explorer 전체 보고서
canonical_axis: scenario-landscape
kind: raw
raw_full: true
created_at: 2026-05-17
agent_id: a5bce5b57262b346c
agent_duration_ms: 363546
status: final
confidence: mixed
source_question: |
  Scenario Explorer 역할로 한국+미국 주식 AI 투자 자동화의 시나리오 지형도를
  (A) Claude Code 단독 완결 vs (B) 외부 도구·API 연동 양 branch에서 조사.
  자동화 대상 작업 유형 전체, 대안 도구 3+ (각각 강·약점·로컬 가능 여부·한국 시장 지원),
  빈도/가치/난이도 Top 3, 시나리오별 워크플로우 요구사항 카드, 공통/충돌 요구사항.
  Branch B 추가: 가격·뉴스·공시·백테스트엔진·영속저장·알람채널·주문SDK 매트릭스.
  로컬 실행 가능성 검증 (사실상 클라우드 의존 도구는 명시 표시). WebSearch/WebFetch 허용.
sources: |
  본 보고서는 외부 검색 결과 25개 URL을 인용함. 보고서 본문 §출처 절 참조.
linked:
  - R01-SE-A1-scenario-landscape
  - R01-SE-A2-alternative-tools
  - R01-SE-A3-data-infrastructure
  - R01-SE-A4-scenario-cards
  - R01-SE-A5-requirements-conflict
saas_flag: false
notes: |
  Anchor ② 점검 결과 violations 0건. SaaS-only 도구 4개 명시 차단(QuantConnect Cloud,
  OctoBot Cloud, Hummingbot Cloud, Heroku/Replit 24/7). IBKR 2024-07 KRX 진출 확인.
  IEX Cloud 2024-08 종료 확인. WebSearch 24회 사용.
---

필요한 1차 자료는 모두 수집했습니다. 부모 프로젝트는 trading 도메인 자체가 아니라 일반 workflow generator이지만, 사용자의 본 임무는 그 위에서 "한국+미국 주식 AI 투자 자동화"를 자식 시스템으로 설계하는 시나리오 탐색입니다. 이제 보고서를 작성합니다.

---

# Scenario Explorer — 심층조사

## 0. 로컬 실행 전제 점검

부모 프로젝트 절대 기준(`CLAUDE.md` §절대 기준 1) 및 본 임무 anchor ②와의 정합 확인:

| 항목 | 판정 | 근거 |
|---|---|---|
| Orchestration 로컬 고정 | OK | Claude Code 자체가 사용자 PC의 로컬 CLI. Sub-agent/Skill/Hook 모두 로컬 파일시스템에서 동작. (alexop.dev) |
| Backtest 엔진 로컬화 | OK 가능 | vectorbt, backtrader, zipline-reloaded, NautilusTrader, QuantConnect Lean CLI 모두 로컬/Docker 로컬 실행 지원 (Lean CLI는 Docker 컨테이너로 로컬에서 backtest 실행) |
| 데이터 API의 로컬 호출 | OK (anchor ② 허용 범위) | 외부 API를 로컬에서 호출하는 것은 명시적으로 허용됨. yfinance/FMP/Alpha Vantage/Polygon/OpenDART/KRX OpenAPI/한국투자증권 KIS 모두 REST 기반 → 로컬에서 호출 가능 |
| 호스팅 SaaS 워크플로우 | **차단** | QuantConnect 클라우드 backtest, Alpaca의 Trading Strategy 호스팅 서비스, OctoBot Cloud($9.99/mo), Hummingbot Cloud, Replit/Heroku 24/7 호스팅 → 모두 워크플로우 자체를 SaaS에 두는 형태이므로 **즉시 표시·제외**. |
| 사용 시나리오에서 SaaS-only 발견 | 후속 단락에서 명시 | §1·§2의 도구표 끝에 `[SaaS-only — 제외]` 라벨로 표시 |

**잠재 위반 위험 도구 사전 표기 (anchor ② 보고 의무 이행)**:
- **QuantConnect Cloud Backtest 모드** (Lean CLI는 OK, Cloud 모드는 NG)
- **OctoBot Cloud / Hummingbot Cloud** (Cloud 호스팅 옵션만 해당, OSS 자체는 로컬 OK이지만 stock 미지원)
- **Alpaca Broker API의 24/5 호스팅 인프라** (단순 trading REST API로 사용하는 한 OK)
- **Heroku/Replit 24/7 워크플로우 호스팅** (Telegram bot 튜토리얼에서 자주 권장됨 → 우리는 로컬만 사용)

---

## 1. Branch A 시나리오 지형도 — "Claude Code 단독 완결"

### 1-A. 가정과 능력 경계

**Branch A 가정**: 외부 백테스트 엔진/거래 SDK 없이, Claude Code의 (a) Skill, (b) Sub-agent, (c) Slash command, (d) Hook, (e) WebSearch/WebFetch, (f) Bash/PowerShell 도구, (g) MCP server(로컬에 한정) 만으로 자동화한다. 데이터는 WebFetch/Bash + 무료 공개 API(yfinance/네이버금융 스크래핑/OpenDART API/KRX OpenAPI/FMP free tier) 위주.

**Claude Code 단독으로 가능한 작업의 핵심 능력 매트릭스**:

| 능력 | 가능 | 한계 |
|---|---|---|
| LLM 추론·분류·rationale 생성 | 매우 강 | 결정론적 재현성 약 |
| Bash/PowerShell 한 줄 실행 | 강 | 장시간 백그라운드는 hook/loop skill 필요 |
| WebFetch 단일 URL 분석 | 강 | 인증 필요한 API/실시간 스트리밍 ✗ |
| Skill 기반 모듈화 (10월 2025 Skills) | 강 | 동일 세션 내 컨텍스트 공유 한정 |
| Sub-agent 위임 | 강 | sub-agent 간 직접 호출 ✗, 부모 통해서만 |
| 정기 실행 / 스케줄링 | `schedule` skill, `loop` skill, OS cron 호출 | 사용자 PC가 켜져 있어야 함 |
| 영속 상태 저장 | 로컬 JSON/SQLite/Parquet | 트랜잭션 무결성은 외부 도구 필요 |
| 실시간 가격 스트리밍 | ✗ | WebSocket 유지가 어렵다. polling 대체 |
| 결정론적 백테스트 | 부분 가능 (Python 호출) | 자체 백테스트 엔진 작성은 비효율 |

### 1-B. Branch A 시나리오 지형도 (작업 유형 표)

| # | 작업 | 빈도 | 가치 | 복잡도 | CC 단독 가능? | 비고 |
|---|---|---|---|---|---|---|
| A1 | 일일 시장 환경 리포트 (브레드스/레짐/distribution day) | 매일 | 高 | 中 | ◎ | 부모 skill 중 `market-breadth-analyzer`, `breadth-chart-analyst`, `ibd-distribution-day-monitor`, `macro-regime-detector`, `ftd-detector` 그대로 사용 |
| A2 | 시나리오 분석(뉴스→18M 영향) | 주 2~3 | 高 | 中 | ◎ | `scenario-analyzer` skill 존재. 일본어 출력이 기본이라 한국어 대응 추가 필요 |
| A3 | 유니버스 스크리닝 (CANSLIM/VCP/배당) | 주 1 | 高 | 中 | ◎ | `canslim-screener`, `vcp-screener`, `value-dividend-screener`, `dividend-growth-pullback-screener` 사용. FMP/FINVIZ API 키 필요 |
| A4 | 차트 기반 기술분석 (사용자가 이미지 첨부) | 수시 | 中 | 低 | ◎ | `technical-analyst` skill — multimodal LLM 본연 강점 |
| A5 | 펀더멘털 리포트 생성 (개별 종목) | 수시 | 高 | 中 | ◎ | `us-stock-analysis`, `kanchi-dividend-sop` skill 활용 |
| A6 | 백테스트 (수치 검증) | 월 1~2 | 매우 高 | 高 | △ | 자체 엔진 작성보다 외부 lib 호출이 압도. **Branch A로 풀려고 하면 품질 손해**. 부모 skill `backtest-expert`도 외부 엔진을 가정 |
| A7 | 포지션 사이징 계산 | 주 수회 | 高 | 低 | ◎ | `position-sizer`, `breakout-trade-planner`로 ATR/리스크 기반 산정 — 결정론적 식 |
| A8 | 트레이드 저널/포스트모템 | 거래마다 | 高 | 中 | ◎ | `trader-memory-core`, `signal-postmortem` skill + 로컬 JSON 영속화 |
| A9 | 실시간 주문 실행 | 가변 | 매우 高 | 매우 高 | ✗ | 거래 API 자체는 외부지만 anchor ②상 호출은 OK. 그러나 결정론적 실행을 LLM에 맡기는 것은 **금지선**. 트리거 후 결정론적 Python 스크립트 분리 |
| A10 | 실시간 가격 모니터링 (분당 N회 polling) | 상시 | 高 | 中 | △ | `loop` skill + bash polling 가능하나 PC on 필요. Telegram bot은 별도 프로세스 권장 |
| A11 | 공시(DART/SEC) 변화 감시 | 일 1~24 | 高 | 中 | ◎ | OpenDART/SEC EDGAR REST를 WebFetch/Bash로 폴링 |
| A12 | 콜레질 / 합성·집계(스킬 간 신호) | 일 1 | 매우 高 | 中 | ◎ | `edge-signal-aggregator`, `stanley-druckenmiller-investment` skill — Claude의 multi-source 통합 강점 |
| A13 | 의사결정 게이트(시장 노출 한도) | 일 1 | 매우 高 | 中 | ◎ | `exposure-coach` |
| A14 | 한국 종목 데이터 조회 | 일 N | 高 | 低 | ◎ | `korean-stock-search`, `k-skill-proxy`, KRX OpenAPI WebFetch |
| A15 | 옵션 전략 시뮬레이션 | 가변 | 中 | 中 | ◎ | `options-strategy-advisor` (Black-Scholes 식 결정론) |

### 1-C. Branch A에서 활용 가능한 대안 도구 비교 (로컬 작동 가능 여부)

| 도구 | 로컬 가능 | 라이선스 | 한국 시장 | 강점 | 약점 |
|---|---|---|---|---|---|
| **Backtrader** (Python) | ◎ | GPLv3 | △ (가격 데이터 별도) | 가장 쉬운 idea→live 경로, swing 트레이더 친화 | 속도 느림, 분/틱 데이터 처리 약함 |
| **vectorbt** (OSS) / vectorbt PRO (유료) | ◎ | OSS Apache 2.0 / PRO 유료 | △ | NumPy 벡터화, Numba JIT — 가장 빠름. 대용량 파라미터 스윕 강 | event-driven 정확도 △, 학습 곡선 高 |
| **zipline-reloaded** | ◎ | Apache 2.0 | △ | Pipeline API로 dynamic universe + factor research 최강 | 분 데이터 느림, 라이브 트레이딩 본격 지원 ✗ |
| **NautilusTrader** | ◎ | LGPLv3 | △ (FX/Equities/Futures/Options 추상 지원) | Rust 코어, nanosecond 해상도, deterministic event-driven, 백테스트→라이브 동일 코드 | 학습 곡선 매우 高, 커뮤니티 작음 |
| **QuantConnect Lean CLI** | ◎ (Docker, on-premise) | Apache 2.0 | ✗ (공식 KRX 데이터셋 미발견 — 추측: 직접 데이터 import 필요) | 백테스트·최적화·라이브를 통합한 production-grade. KRX/Alpaca/IBKR adapter 존재 | Docker 의존, cloud 모드는 SaaS이므로 anchor ②상 회피 |
| **Freqtrade** | ◎ | GPLv3 | ✗ stock 미지원 | crypto 한정. 자기참조 강한 ML 워크플로우 | **stock 도메인에 부적합 — 제외** |
| **Hummingbot / OctoBot** | ◎ (OSS) / ✗ Cloud는 SaaS | Apache 2.0 / 자체 | ✗ stock 미지원 | crypto market-making | **stock 도메인 부적합 — 제외** |
| **backtesting.py** | ◎ | AGPL | △ | 1파일 학습 쉬움 | 멀티에셋·portfolio 빈약 |

→ **Branch A 결론**: Branch A 가정을 엄격히 지키면 A6 (백테스트)이 사실상 불가하거나 품질이 크게 떨어진다. Claude Code는 **외부 Python 엔진을 Bash로 호출**하는 형태로 풀어야 하므로, "단독 완결"의 경계는 *오케스트레이션·해석·합성·게이팅까지*로 자연스럽게 그어진다. A6·A9·A10은 Branch B가 명백히 우월.

### 1-D. 빈도/가치/난이도 Top-3

| 축 | Top 1 | Top 2 | Top 3 |
|---|---|---|---|
| **빈번 (매일)** | A1 일일 시장 리포트 | A11 공시 감시 | A10 실시간 polling |
| **고가치** | A9 주문 실행 | A12 신호 집계 | A1 일일 시장 리포트 |
| **어려움** | A9 주문 실행 | A6 백테스트 (재현성/슬리피지) | A10 실시간 모니터링 (안정성) |

### 1-E. Branch A 우선 지원 시나리오 Top 3 + 핵심 구성요소

**A1 일일 시장 환경 리포트 + A12 신호 집계 + A13 노출 게이트 (통합 워크플로우)**
- 구성: `market-breadth-analyzer` → `uptrend-analyzer` → `macro-regime-detector` → `ibd-distribution-day-monitor` → `ftd-detector` → `theme-detector` → `edge-signal-aggregator` → `exposure-coach` → `stanley-druckenmiller-investment`
- 산출: 일일 0~100 conviction score, 자산배분 권고 (cash-priority vs new-entry-allowed)
- Gate: 사용자 결재 후 A9(주문) 트리거

**A3 유니버스 스크리닝 (CANSLIM/VCP/배당 통합)**
- 구성: 사용자 의도 분류 → 적절 screener 호출 → `breakout-trade-planner` 또는 `kanchi-dividend-sop`로 트레이드 플랜 → `position-sizer`
- 산출: 후보 종목 + 진입/스탑/타겟 + 포지션 크기 + Alpaca 주문 템플릿(미국) / 한국투자증권 호출 스크립트(한국)

**A8 트레이드 저널·포스트모템 (thesis lifecycle)**
- 구성: `trader-memory-core` (등록·상태전환·검토일) → `signal-postmortem` (P&L, MAE/MFE 분석) → SOT JSON (CLAUDE.md 절대 기준 2: 단일 SOT)
- Gate: 매 종가 후 자동 체크, 검토 due 종목 알림

### 1-F. 🅿️ Branch A 파킹 로트

- **A6 본격 백테스트**: Branch A 단독으로 풀면 품질 손해. 외부 엔진 호출 형태로 풀되 "엔진은 도구일 뿐 워크플로우는 로컬"이라는 anchor ②와 충돌 없음 → §2에서 다룬다.
- **A10 24/7 실시간 모니터링**: Claude Code 세션이 종료되면 끊긴다. 별도 Python daemon + Telegram bot 분리 권장. (잠재적 → Branch B)
- **자체 백테스트 엔진 개발**: 시간 대비 ROI 매우 낮음. 폐기.
- **Sub-agent 간 직접 호출**: Claude Code는 부모 경유만 허용. 다단 chain은 1 turn에 묶어야 함.

---

## 2. Branch B 시나리오 지형도 — "외부 도구·API 연동 전제"

### 2-A. 가정

외부 API/엔진을 적극 사용한다. Claude Code는 **오케스트레이터·해석자·게이트**로만 행동. 모든 워크플로우 호스팅은 사용자 PC 로컬(anchor ②).

### 2-B. 외부 인프라 매핑

#### 가격 데이터

| 데이터 | 한국 | 미국 | 무료/유료 | 지연/실시간 | 추천 |
|---|---|---|---|---|---|
| **yfinance** | ◎ (KS 접미사) | ◎ | 무료 | 15분 지연/일봉 | 1차 백업, EOD 충분 |
| **FinanceDataReader (FDR)** | ◎ (네이버/KRX 종합) | ◎ | 무료 | EOD | 한국 종목 코드 + KRX 일봉 |
| **pykrx** | ◎ (KRX 직접 스크래핑) | ✗ | 무료 | EOD | 공매도·재무·지수 분류 |
| **KRX OpenAPI** | ◎ | ✗ | 무료(API 키) | EOD | 공식, 신뢰성 최상 |
| **한국투자증권 KIS Open API** | ◎ | ◎ (해외주식) | 무료(앱키) | 실시간(20 req/sec 제한) | 한국 본격 운용 시 표준 |
| **FMP** | △ | ◎ | free 250req/day, 유료 | 일/분 | 부모 skill 다수가 의존 |
| **Polygon.io** | ✗ | ◎ | free 5/min, 유료 | 실시간 | 미국 실시간 WS 본격용 |
| **Alpha Vantage** | △ | ◎ | free 25/day | 일 | 너무 제한적 |
| **Finnhub** | △ | ◎ | free + WebSocket | 실시간 | 무료에서 WS 가능 — 한국+미국 모니터링 가성비 최고 |
| **Twelve Data** | △ | ◎ | free 800/day | 일/분 | balance 좋음 |
| **FINVIZ Elite** | ✗ | ◎ | 유료 | EOD | 다수 부모 skill의 1차 스크리너 |
| ~~IEX Cloud~~ | - | - | - | - | **2024-08 종료. 제외** |

#### 뉴스·공시·매크로

| 소스 | 도메인 | 비용 | 비고 |
|---|---|---|---|
| **OpenDART** (FSS) | 한국 공시 | 무료(API 키) | OpenDartReader / dart-fss Python lib. 공식 |
| **SEC EDGAR** | 미국 공시 | 무료 | 8-K/10-K/10-Q/13F |
| **FRED** (St. Louis Fed) | 미국 매크로 | 무료 | 금리/실업률/PCE/CPI |
| **NewsAPI** | 일반 뉴스 | free tier 제한 | |
| **WebSearch/WebFetch** | Claude 내장 | 포함 | 가장 유연. 최근 뉴스 1차 |

#### 백테스트 엔진 (이번 조사 핵심)

| 엔진 | 추천 시나리오 | 비고 |
|---|---|---|
| **vectorbt** | 대량 파라미터 스윕 / 인디케이터 그리드 서치 / portfolio backtest | 가장 빠름. 부모 skill `backtest-expert`의 "beating ideas to death" 방법론과 직결 |
| **backtrader** | 단일 전략 idea→live | live broker 연결 쉬움 |
| **zipline-reloaded** | factor research / dynamic universe (CANSLIM·VCP·배당 screener와 궁합) | Pipeline API |
| **NautilusTrader** | 본격 운용·라이브 동일 코드 / nanosecond | 학습비용 高 |
| **Lean CLI (local Docker)** | production-grade·통합·옵션·다자산 | KRX 데이터 직접 import 필요(추측) |

→ **권고**: Phase 1은 **vectorbt**(파라미터 robustness)와 **backtrader**(단일 전략 검증) 이중 운영. Phase 2 본격 라이브 시 backtrader 또는 NautilusTrader.

#### 영속 저장

| 옵션 | 적합 |
|---|---|
| **DuckDB + Parquet** | EOD/분봉 대량 분석. 컬럼나 + Parquet 직접 쿼리. **시계열 분석에 압도적** |
| **SQLite** | 트랜잭션·저널·thesis lifecycle 등 OLTP 성격 작업 |
| **혼합** | 권장: 가격은 DuckDB+Parquet, 트레이드 로그·thesis SOT는 SQLite |

#### 알람 채널

| 채널 | 로컬 | 비고 |
|---|---|---|
| **Telegram Bot (python-telegram-bot)** | ◎ (로컬 daemon) | crossplatform push, 무료. 부모 skill `telegram:configure`/`telegram:access` 존재 |
| **Desktop notification (win10toast/plyer/notify-py)** | ◎ | OS native |
| **Email SMTP** | ◎ | 신뢰성·아카이브 |
| **Slack/Discord webhook** | ◎ | 팀 협업 시 |

→ Heroku/Replit 등 클라우드 호스팅 권유는 anchor ②상 거부.

#### 주문 실행 SDK

| 시장 | SDK | 비고 |
|---|---|---|
| 한국 | **한국투자증권 KIS Open API** (공식 GitHub `koreainvestment/open-trading-api`) | OAuth2, 20 req/sec 제한, LLM 친화 예제 포함 |
| 한국 | **python-kis** (Soju06) | 커뮤니티 wrapper, REST 기반 |
| 한국/대안 | 이베스트/키움 OpenAPI+ | (조사 미포함, 추측: COM/Win32 의존 — 운용 비용 증가) |
| 미국 | **Alpaca** | REST·WebSocket·24/5. 부모 skill `portfolio-manager`이 Alpaca MCP Server 사용 |
| 미국+한국 통합 | **Interactive Brokers** (IBKR) — 2024-07 KRX 추가, 1,800+ KRX 종목 | ib_insync / ib_async. KRX market data 별도 신청 필요. **유일한 단일 SDK로 한미 동시 운용 옵션** |

### 2-C. Branch B 시나리오 지형도 (확장 표)

| # | 작업 | 빈도 | 가치 | 복잡도 | Branch B 외부 도구 매핑 |
|---|---|---|---|---|---|
| B1 | 일일 시장 환경 리포트 | 매일 | 高 | 中 | FMP + yfinance + FRED + WebSearch (부모 skill 그대로) |
| B2 | 시나리오 분석 | 주 2~3 | 高 | 中 | WebSearch + Claude reasoning. 외부 도구 추가 효용 작음 |
| B3 | 유니버스 스크리닝 | 주 1 | 高 | 中 | FINVIZ Elite + FMP + pykrx/FDR (한국분) |
| B4 | 차트 기술분석 | 수시 | 中 | 低 | Multimodal LLM 단독으로 충분 |
| B5 | 펀더멘털 리포트 | 수시 | 高 | 中 | FMP + OpenDART (한국) + SEC EDGAR (미국) |
| **B6** | **본격 백테스트 (Branch A의 명백한 우위 영역)** | 월 1~2 | 매우 高 | 高 | **vectorbt** (파라미터 robustness) + **backtrader** (단일 검증) + DuckDB+Parquet 데이터레이크 |
| B7 | 포지션 사이징 | 주 수회 | 高 | 低 | 결정론적 식 + ATR (yfinance 등에서 ATR 계산) |
| B8 | 트레이드 저널·포스트모템 | 거래마다 | 高 | 中 | SQLite SOT + `trader-memory-core` skill |
| **B9** | **주문 실행** | 가변 | 매우 高 | 매우 高 | **한국**: KIS Open API + python-kis. **미국**: Alpaca SDK. **통합**: IBKR. 결정론적 Python 스크립트로 게이팅 |
| **B10** | **실시간 가격 모니터링** | 상시 | 高 | 中 | **Finnhub free WebSocket** (US) + KIS 실시간 (KR) → 로컬 daemon 분리 |
| B11 | 공시 감시 | 일 1~24 | 高 | 中 | OpenDART API + SEC EDGAR RSS/REST polling |
| B12 | 신호 집계 | 일 1 | 매우 高 | 中 | `edge-signal-aggregator` + 외부 신호 weight 적용 |
| B13 | 노출 게이트 | 일 1 | 매우 高 | 中 | `exposure-coach` |
| B14 | 한국 종목 데이터 | 일 N | 高 | 低 | pykrx + FDR + KRX OpenAPI + OpenDART |
| B15 | 옵션 전략 시뮬레이션 | 가변 | 中 | 中 | Black-Scholes 자체 + (선택) py_vollib / yfinance options chain |
| B16 | 백테스트 결과 시각화·리포트 | 월 1~2 | 中 | 中 | matplotlib/plotly로 로컬 HTML 생성. 부모 skill `downtrend-duration-analyzer` 패턴 |
| B17 | 데이터 파이프라인 (수집·캐싱·증분 갱신) | 매일 | 高 | 中 | pykrx/yfinance/FMP → Parquet partition (year/ticker) → DuckDB 쿼리 |

### 2-D. Branch B 우선 지원 시나리오 Top 3

1. **B6 본격 백테스트 + B7 포지션 사이징 + B12 신호 집계 통합**
 - vectorbt로 파라미터 그리드 → robustness 보고 → backtrader로 단일 전략 정밀 검증 → 결과를 `trade-hypothesis-ideator` / `edge-strategy-reviewer`로 게이트 → 통과 시에만 라이브 진입.
 - SOT: `strategy_results/` (Parquet) + `strategies/*.yaml` (메타데이터).

2. **B9 주문 실행 + B10 실시간 모니터링 + B13 노출 게이트**
 - 분리 데몬: `monitor_daemon.py` (Finnhub WS + KIS 실시간) → Telegram 알람 + 로컬 Redis/SQLite 큐.
 - 실행 데몬: `order_daemon.py` (Alpaca + KIS) — Claude Code는 *플랜 작성·검토*만 담당, 실제 주문은 결정론적 Python.
 - Claude Code는 사용자 확인 후 `loop` skill / `schedule` skill로 트리거.

3. **B17 데이터 파이프라인 (모든 시나리오의 기반)**
 - 매일 EOD 후: pykrx + FDR → KR 종목 EOD Parquet 증분 갱신. yfinance/FMP → US 동일.
 - DuckDB 단일 view로 한미 통합 쿼리 가능.
 - 부모 skill들의 데이터 호출 비용을 절감하는 캐시 레이어 역할.

### 2-E. 🅿️ Branch B 파킹 로트

- **IEX Cloud**: 종료. 제외.
- **QuantConnect Cloud 모드**: SaaS — 거부.
- **OctoBot/Hummingbot Cloud**: SaaS + stock 미지원 — 거부.
- **Heroku/Replit 24/7**: 호스팅 SaaS — 거부.
- **이베스트/키움 COM API**: Win32 의존, 64bit 호환·격리 어려움. v2로 평가 보류.
- **Polygon WebSocket**: 월 $79 — 한국 트레이더에게 가성비 낮음. Finnhub free WS로 대체.
- **vectorbt PRO**: 유료 라이선스. OSS vectorbt로 우선 시작.

---

## 3. 시나리오별 워크플로우 요구사항 카드 (주요 6개)

### 카드 1 — 일일 시장 환경 리포트 (A1/B1)
- **입력**: SPY/QQQ/KOSPI/KOSDAQ EOD, 섹터 ETF, 매크로 (FRED), 부모 skill 다수
- **처리**: breadth/uptrend/regime/distribution/FTD → aggregator → exposure-coach
- **산출**: `daily_report_YYYY-MM-DD.md`, 0~100 conviction score, 자산배분 권고
- **게이트**: 사용자 한 줄 결재 (`OK to proceed / hold`) — Hook으로 SessionStart에 표시
- **빈도**: 매일 1회, EOD 후
- **데이터 의존**: yfinance + FMP + FRED + FINVIZ + pykrx

### 카드 2 — 유니버스 스크리닝 (A3/B3)
- **입력**: 사용자 의도 ("CANSLIM 후보", "한국 배당 성장주", "VCP")
- **처리**: 적절 screener skill → `breakout-trade-planner` 또는 `kanchi-dividend-sop` → `position-sizer`
- **산출**: 후보 표(JSON+MD), 진입/스탑/타겟, 포지션 크기, **주문 템플릿**
- **게이트**: 후보별 사용자 선별 + 리스크 한도 자동 체크
- **빈도**: 주 1~수회
- **데이터 의존**: FINVIZ Elite + FMP + pykrx/FDR + OpenDART (펀더멘털)

### 카드 3 — 시나리오 분석 (A2/B2)
- **입력**: 뉴스 헤드라인 / 사용자가 붙여넣은 이벤트
- **처리**: `scenario-analyzer` (1·2·3차 영향) → `strategy-reviewer` 세컨드 오피니언
- **산출**: 18M 시나리오, 추천 섹터/종목, Bear/Base/Bull
- **게이트**: 권고를 trader-memory에 thesis로 등록할지 사용자 결정
- **빈도**: 주 2~3
- **데이터 의존**: WebSearch + (선택) FRED 시계열

### 카드 4 — 본격 백테스트 (B6 / Branch A 약점)
- **입력**: 전략 YAML (entry/exit rules, stop, target, universe, period)
- **처리**: vectorbt 파라미터 grid → robustness 점수 → backtrader 단일 검증 → `backtest-expert` 해석 → `edge-strategy-reviewer` PASS/REVISE/REJECT
- **산출**: equity curve, drawdown, MAE/MFE, Sharpe, params heatmap, **kill criteria 기록**
- **게이트**: REVIEW 결과가 PASS여야만 paper/live 진입 후보화
- **빈도**: 월 1~2 또는 신규 가설마다
- **데이터 의존**: DuckDB+Parquet (KR+US 통합 EOD)

### 카드 5 — 주문 실행 + 실시간 모니터링 (B9+B10)
- **입력**: 카드 2 또는 카드 4가 만든 주문 템플릿
- **처리**:
 - `monitor_daemon.py` (Finnhub WS / KIS 실시간) → 트리거 발화 → Telegram 알람
 - 사용자 컨펌 → `order_daemon.py`가 결정론적 주문 (Alpaca/KIS/IBKR)
- **산출**: 체결 영수증, 포지션 업데이트, SOT 동기화
- **게이트**: **모든 주문은 사용자 컨펌 필수** (anchor ① 품질 우선, ② 로컬 실행 — Claude가 자율 발주 금지)
- **빈도**: 가변
- **위험**: 결정론적 코드 분리 + dry-run/`paper` 모드 default

### 카드 6 — 트레이드 저널·포스트모템 (A8/B8)
- **입력**: 체결 이벤트, 카드 1의 일일 시장 환경, 카드 4의 backtest 가정
- **처리**: `trader-memory-core` 상태전환(screen→watch→entry→hold→exit) → `signal-postmortem`
- **산출**: thesis lifecycle JSON, postmortem MD, 회기 분석 (가정과 실제 차이)
- **게이트**: thesis 종료마다 강제 postmortem 작성 — 미작성 시 새 진입 차단(품질 hook)
- **빈도**: 거래마다 + 주간 리뷰
- **데이터 의존**: SQLite SOT

---

## 4. 공통/충돌 요구사항 분석

### 공통 요구사항 (모든 시나리오가 공유)

1. **로컬 SOT 1개**: thesis·포지션·주문·시장상태를 단일 파일로 관리 (부모 절대 기준 2). SQLite 권장.
2. **데이터 캐시 레이어**: 동일 데이터 중복 호출 금지. DuckDB+Parquet.
3. **결정론과 LLM의 분리**: 주문/사이징/엔트리 트리거는 결정론. 해석·합성·게이트는 LLM.
4. **사용자 게이팅 강제**: 자동 발주는 default off. anchor ① 품질 우선.
5. **API 키 시크릿 관리**: 부모 hook `output_secret_filter.py`로 출력 검열. `.env` 분리.
6. **재현 가능 백테스트**: 동일 seed/동일 데이터 스냅샷 → 동일 결과. Parquet 스냅샷 버전 관리.
7. **Sub-agent 부담 격리**: 각 skill의 출력은 표준 JSON 스키마. `skill-integration-tester` 활용.

### 충돌 요구사항 (트레이드오프 발생)

| 충돌 | A 쪽 입장 | B 쪽 입장 | 해소안 |
|---|---|---|---|
| 백테스트 정확성 vs 시스템 단순성 | 단순성 우선 → 자체 식 | 정확성 우선 → vectorbt/backtrader | **B 채택, 도구는 외부 OK (anchor ②)** |
| 실시간성 vs 로컬 PC on | polling으로 타협 | WebSocket daemon | **B 채택, 별 프로세스 + Telegram** |
| 한국+미국 통합 vs 시장별 최적화 | IBKR 단일 SDK | Alpaca(US)+KIS(KR) 분리 | **단계: Phase1은 분리, Phase2는 IBKR 검토** |
| LLM 자율성 vs 사용자 컨펌 | 가능한 자동화 | 모든 주문 컨펌 | **컨펌 default. dry-run/paper 모드만 자율 허용** |
| 자유 라이선스 vs 유료 도구 | OSS만 | FMP/Polygon/vectorbt PRO 유료 허용 | **MVP는 OSS, 검증 후 유료 단계적 도입** |
| 부모 절대 기준 1(품질) vs 작업량 | 작업량 무시·품질 우선 | 동일 | **무충돌 — 부모 정책 그대로 채택** |
| Branch A의 단독 완결 vs Branch B의 외부 의존 | 깔끔함·이식성 | 품질·실용성 | **하이브리드: 오케스트레이션은 Claude Code, 엔진·SDK는 외부 — anchor ②와 정합** |

---

## 5. A vs B 비교 — 종합

| 축 | Branch A (단독) | Branch B (외부) |
|---|---|---|
| 백테스트 품질 | ✗ 자체 식 한계 | ◎ vectorbt+backtrader |
| 일일 리포트 품질 | ◎ 부모 skill만으로 충분 | ◎ + 외부 데이터 보강 |
| 실시간 모니터링 | △ polling | ◎ Finnhub/KIS WS |
| 주문 실행 | ✗ | ◎ Alpaca/KIS/IBKR |
| 학습·운영 비용 | ◎ 매우 낮음 | △ daemon 운영 필요 |
| 이식성 (다른 사용자에게 배포) | ◎ skill만 복사 | △ API 키 + 환경 |
| 데이터 비용 | ◎ 무료 위주 | △ 일부 유료 가속 가능 |
| Claude Code DNA 정합 (절대기준2 SOT) | ◎ | ◎ (SOT는 양쪽 동일 가능) |
| anchor ②(로컬) 정합 | ◎ | ◎ (호출 대상 외부, 호스팅 로컬) |

→ **권고 아키텍처 (잠정)**: **하이브리드 — Claude Code가 오케스트레이션·해석·게이트, 외부 도구가 엔진·데이터·실행**. Branch A의 깔끔함을 오케스트레이션 레이어에서 살리고, Branch B의 품질을 데이터·엔진·실행 레이어에서 얻는다. 이 권고는 다음 단계(아키텍처 설계)에서 정밀화해야 하며 본 단계는 1차 조사이다.

---

## 6. 자기 점검 — 1·2·3층위

### 1층위 — 사실 점검
- IEX Cloud 종료(2024-08): 출처 확인.
- IBKR 한국 KRX 진출(2024-07): 출처 확인. 단, 본 조사 시점(2026-05)에서 1,800+ 종목 운용 중인 것으로 보고됨.
- vectorbt가 backtrader/zipline보다 빠름: 다수 비교 출처 일치.
- Lean CLI는 로컬 Docker 실행 지원: 공식 문서 확인. KRX 데이터 공식 셋은 미확인 — **(추측)** 직접 import 필요.
- Freqtrade/Hummingbot/OctoBot은 stock 미지원: 다수 출처 일치.
- KIS Open API 초당 20 req 제한: 한국투자증권 정책 (검색 결과).
- 부모 프로젝트 자체는 trading 도메인이 아닌 일반 workflow-generator. Trading은 자식 시스템으로 설계되어야 함 — `CLAUDE.md` §"DNA 유전"과 정합.

### 2층위 — 누락·왜곡 점검
- **누락**: 이베스트/키움 OpenAPI+의 운용 가능성을 깊게 보지 않았다. Win32 COM 의존 → 별도 격리 필요. v2에서 별도 평가.
- **누락**: 한국 옵션 시장(코스피200 옵션) 데이터·실행 경로. 본 임무 범위에서 옵션은 부수적이므로 보류.
- **왜곡 가능**: vectorbt가 "가장 빠르다"는 다수 출처는 PRO 기준일 수 있음. OSS vectorbt도 빠르지만 PRO 대비 일부 기능 제한. 본문에 라이선스 구분 명시.
- **왜곡 가능**: IBKR이 "한미 단일 SDK"라는 정리는 매력적이지만, KRX market data 별도 비용·승인 필요. 단순 채택 권고는 아니다 — Phase2 검토로 명시.
- **누락**: 데이터 정합성(survivorship bias, look-ahead) 처리. `backtest-expert` skill이 다룬다고 보고 패스했으나, 본 시스템에서 어떤 hook으로 강제할지는 다음 설계 단계 과제.

### 3층위 — 절대 제약 재확인 (anchor)
- **anchor ① 품질 우선**: 본 보고는 토큰·작업량·분량 제한 무시하고 1차 지형도 완성에 집중. ✓
- **anchor ② 로컬 실행 불변**: 모든 후보 도구를 로컬/Docker-on-premise/REST 호출로 한정. SaaS-only 도구는 §0과 §1-F, §2-E에서 명시 차단. ✓
- **anchor ③ 최종 산출 아님**: 본 보고는 의도적으로 결론을 단일 안으로 못박지 않고 **하이브리드 권고를 잠정 권고**로 표시. 다음 단계(아키텍처 설계/시나리오 우선순위 확정/skill 추가 또는 wrapping 결정)로 위임. ✓

---

## 출처 (Sources)

- [Battle-Tested Backtesters: VectorBT vs Zipline vs Backtrader — Medium](https://medium.com/@trading.dude/battle-tested-backtesters-comparing-vectorbt-zipline-and-backtrader-for-financial-strategy-dee33d33a9e0)
- [Backtrader vs NautilusTrader vs VectorBT vs Zipline-reloaded — autotradelab](https://autotradelab.com/blog/backtrader-vs-nautilusttrader-vs-vectorbt-vs-zipline-reloaded)
- [The Python Backtesting Landscape (2026) — python.financial](https://python.financial/)
- [Lean CLI Documentation — QuantConnect](https://www.quantconnect.com/docs/v2/lean-cli)
- [lean backtest API reference — QuantConnect](https://www.quantconnect.com/docs/v2/lean-cli/api-reference/lean-backtest)
- [QuantConnect/Lean GitHub](https://github.com/QuantConnect/Lean)
- [NautilusTrader official](https://nautilustrader.io/)
- [NautilusTrader GitHub](https://github.com/nautechsystems/nautilus_trader)
- [Freqtrade official](https://www.freqtrade.io/en/stable/)
- [Freqtrade GitHub](https://github.com/freqtrade/freqtrade)
- [Interactive Brokers Adds Korea Exchange Access — StockTitan](https://www.stocktitan.net/news/IBKR/interactive-brokers-launches-access-to-korean-equities-breaking-new-d3fbed2a40vi.html)
- [Korea Stock Exchange Fees — Interactive Brokers](https://www.interactivebrokers.com/en/accounts/fees/KSE.php)
- [Alpaca — Developer-first API](https://alpaca.markets/)
- [Alpaca's 2025 in Review](https://alpaca.markets/blog/alpacas-2025-in-review/)
- [한국투자증권 공식 GitHub open-trading-api](https://github.com/koreainvestment/open-trading-api)
- [KIS Developers 개발자센터](https://apiportal.koreainvestment.com/apiservice)
- [python-kis — Soju06 GitHub](https://github.com/Soju06/python-kis)
- [한국투자증권 Open API 자동매매 튜토리얼 — tgparkk blog](https://tgparkk.github.io/stock/2025/03/08/auto-stock-1-init.html)
- [OpenDART 공식](https://opendart.fss.or.kr/intro/main.do)
- [OpenDartReader GitHub](https://github.com/FinanceData/OpenDartReader)
- [KRX OpenAPI 공식](https://openapi.krx.co.kr/)
- [pykrx GitHub](https://github.com/sharebook-kr/pykrx)
- [FinanceDataReader GitHub](https://github.com/FinanceData/FinanceDataReader)
- [Financial Data APIs Compared (Polygon/IEX/Alpha Vantage) — ksred 2026](https://www.ksred.com/the-complete-guide-to-financial-data-apis-building-your-own-stock-market-data-pipeline-in-2025/)
- [Best Free Stock Market APIs 2026 — DEV Community](https://dev.to/nexgendata/best-free-stock-market-apis-and-data-tools-in-2026-a-developers-honest-comparison-1926)
- [Beyond yFinance: Comparing Financial Data APIs — Medium](https://medium.com/@trading.dude/beyond-yfinance-comparing-the-best-financial-data-apis-for-traders-and-developers-06a3b8bc07e2)
- [Hummingbot vs OctoBot — market-making.octobot.cloud](https://market-making.octobot.cloud/en/blog/hummingbot-vs-octobot)
- [Hummingbot official](https://hummingbot.org/)
- [DuckDB vs SQLite — DataCamp](https://www.datacamp.com/blog/duckdb-vs-sqlite-complete-database-comparison)
- [DuckDB vs SQLite — MotherDuck](https://motherduck.com/learn/duckdb-vs-sqlite-databases/)
- [Embedded Databases in 2026 — Kestra](https://kestra.io/blogs/embedded-databases)
- [Understanding Claude Code's Full Stack (MCP/Skills/Subagents/Hooks) — alexop.dev](https://alexop.dev/posts/understanding-claude-code-full-stack/)
- [Claude Code Customization Guide — alexop.dev](https://alexop.dev/posts/claude-code-customization-guide-claudemd-skills-subagents/)
- [Create custom subagents — Claude Code Docs](https://code.claude.com/docs/en/sub-agents)
- [claude-trading-skills — tradermonty GitHub](https://github.com/tradermonty/claude-trading-skills)
- [Build A Real-Time Stock Alert Telegram Bot with Python — InsightBig](https://www.insightbig.com/post/build-a-real-time-stock-alert-telegram-bot-with-python)
- [Telegram Bot For Trading Signals 2025 — Medium](https://nigelthornton1.medium.com/telegram-bot-for-trading-signals-a-comprehensive-guide-to-automated-market-alerts-in-2025-7de07778fe36)
