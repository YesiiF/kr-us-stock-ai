---
id: R01-SE-A1-scenario-landscape
round: 1
teammate: SE
axis_id: A1
axis_name: 시나리오 지형도 (Branch A vs B)
canonical_axis: scenario-landscape
kind: digest
extracted_from: R01-SE-full
extracts_sections: ["§1-A", "§1-B", "§2-C"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  한국+미국 주식 AI 투자 자동화에서 다룰 작업 유형 전체 지형. Branch A/B 각각에서
  자동화 가능 범위·복잡도·빈도·가치 매트릭스.
sources: []
linked:
  - R01-SE-full
  - R01-SE-A4-scenario-cards
choices_count: 32  # A 15 + B 17
tradeoffs:
  - "단독 가능성 vs 품질 (예: 백테스트 A6은 Branch A에선 △)"
  - "빈도 vs 가치 (매일/저가치 vs 가끔/고가치)"
  - "실시간성 vs Claude Code 본질 한계"
saas_flag: false
notes: |
  A는 15개, B는 17개 작업 유형. 핵심 트레이드오프: A6 백테스트·A9 주문·A10 실시간은
  Branch A로는 품질 또는 가능성 명백한 손해. 이것이 하이브리드 권고의 출발점.
---

# 시나리오 지형도 — Branch A vs B (SE × A1)

## Branch A 가정 — Claude Code 단독 완결

외부 백테스트 엔진/거래 SDK 없이, Claude Code의 (a) Skill, (b) Sub-agent, (c) Slash command, (d) Hook, (e) WebSearch/WebFetch, (f) Bash/PowerShell, (g) 로컬 MCP server 만 사용. 데이터는 WebFetch + 무료 공개 API.

### Claude Code 단독 능력 매트릭스

| 능력 | 가능 | 한계 |
|---|---|---|
| LLM 추론·분류·rationale | 매우 강 | 결정론적 재현성 약 |
| Bash 한 줄 실행 | 강 | 장시간 백그라운드는 hook/loop skill 필요 |
| WebFetch 단일 URL | 강 | 인증 필요 API/실시간 스트리밍 ✗ |
| Skill 모듈화 | 강 | 동일 세션 컨텍스트 한정 |
| Sub-agent 위임 | 강 | sub-agent 간 직접 호출 ✗, 부모 통해서만 |
| 정기 실행 | `schedule`, `loop` skill, OS cron | PC 켜져 있어야 함 |
| 영속 상태 저장 | 로컬 JSON/SQLite/Parquet | 트랜잭션 무결성은 외부 도구 필요 |
| 실시간 가격 스트리밍 | ✗ | WebSocket 유지 어렵다. polling 대체 |
| 결정론적 백테스트 | 부분 (Python 호출) | 자체 엔진 작성은 비효율 |

### Branch A 작업 유형 (15개)

| # | 작업 | 빈도 | 가치 | 복잡도 | CC 단독 가능? |
|---|---|---|---|---|---|
| A1 | 일일 시장 환경 리포트 | 매일 | 高 | 中 | ◎ |
| A2 | 시나리오 분석 (뉴스→18M 영향) | 주 2~3 | 高 | 中 | ◎ |
| A3 | 유니버스 스크리닝 | 주 1 | 高 | 中 | ◎ |
| A4 | 차트 기술분석 (이미지 첨부) | 수시 | 中 | 低 | ◎ |
| A5 | 펀더멘털 리포트 | 수시 | 高 | 中 | ◎ |
| A6 | 백테스트 (수치 검증) | 월 1~2 | 매우 高 | 高 | △ |
| A7 | 포지션 사이징 | 주 수회 | 高 | 低 | ◎ |
| A8 | 트레이드 저널·포스트모템 | 거래마다 | 高 | 中 | ◎ |
| A9 | 실시간 주문 실행 | 가변 | 매우 高 | 매우 高 | ✗ |
| A10 | 실시간 가격 모니터링 | 상시 | 高 | 中 | △ |
| A11 | 공시(DART/SEC) 감시 | 일 1~24 | 高 | 中 | ◎ |
| A12 | 신호 집계 | 일 1 | 매우 高 | 中 | ◎ |
| A13 | 노출 게이트 | 일 1 | 매우 高 | 中 | ◎ |
| A14 | 한국 종목 데이터 조회 | 일 N | 高 | 低 | ◎ |
| A15 | 옵션 전략 시뮬레이션 | 가변 | 中 | 中 | ◎ |

### Branch A 빈도/가치/난이도 Top-3

| 축 | Top 1 | Top 2 | Top 3 |
|---|---|---|---|
| 빈번 (매일) | A1 시장 리포트 | A11 공시 감시 | A10 실시간 polling |
| 고가치 | A9 주문 실행 | A12 신호 집계 | A1 시장 리포트 |
| 어려움 | A9 주문 실행 | A6 백테스트 | A10 실시간 모니터링 |

### Branch A 한계 결론

Branch A를 엄격히 지키면 **A6 백테스트가 사실상 불가**하거나 품질 손해. "단독 완결"의 경계는 자연스럽게 *오케스트레이션·해석·합성·게이팅*까지로 그어진다. **A6·A9·A10은 Branch B가 명백히 우월.**

## Branch B 가정 — 외부 도구·API 연동

외부 API/엔진 적극 사용. Claude Code는 **오케스트레이터·해석자·게이트**만. 워크플로우 호스팅은 사용자 PC 로컬.

### Branch B 작업 유형 (17개)

| # | 작업 | Branch B 외부 도구 매핑 |
|---|---|---|
| B1 | 일일 시장 환경 리포트 | FMP + yfinance + FRED + WebSearch |
| B2 | 시나리오 분석 | WebSearch + Claude reasoning |
| B3 | 유니버스 스크리닝 | FINVIZ Elite + FMP + pykrx/FDR |
| B4 | 차트 기술분석 | Multimodal LLM 단독 |
| B5 | 펀더멘털 리포트 | FMP + OpenDART (KR) + SEC EDGAR (US) |
| **B6** | **본격 백테스트** (Branch A 약점) | **vectorbt + backtrader + DuckDB+Parquet** |
| B7 | 포지션 사이징 | 결정론 식 + ATR |
| B8 | 트레이드 저널·포스트모템 | SQLite SOT + trader-memory-core |
| **B9** | **주문 실행** | KIS / python-kis (KR) + Alpaca (US) + IBKR (통합) |
| **B10** | **실시간 가격 모니터링** | Finnhub free WS (US) + KIS 실시간 (KR) → 로컬 daemon 분리 |
| B11 | 공시 감시 | OpenDART + SEC EDGAR REST polling |
| B12 | 신호 집계 | edge-signal-aggregator |
| B13 | 노출 게이트 | exposure-coach |
| B14 | 한국 종목 데이터 | pykrx + FDR + KRX OpenAPI + OpenDART |
| B15 | 옵션 전략 시뮬레이션 | Black-Scholes + py_vollib |
| B16 | 백테스트 시각화·리포트 | matplotlib/plotly 로컬 HTML |
| B17 | 데이터 파이프라인 (수집·캐싱·증분) | pykrx/yfinance/FMP → Parquet partition → DuckDB |

### Branch B 우선 지원 Top 3

1. **B6 백테스트 + B7 사이징 + B12 신호 집계** 통합
2. **B9 주문 + B10 실시간 모니터링 + B13 노출 게이트** (분리 daemon)
3. **B17 데이터 파이프라인** (모든 시나리오의 기반)

## A vs B 적합 매트릭스 (시점 의존성 단계별)

| 단계 | Branch A | Branch B |
|---|---|---|
| 스크리닝(일봉) | ★★★ | ★★★ |
| 정성 리서치 | ★★★ | ★★★ |
| 리스크 평가 | ★★ | ★★★ |
| 백테스트 | ★ | ★★★ |
| 주문 빌드 | ★★ | ★★★ |
| 주문 체결 | ✗ | ★★★ |
| 일중 모니터링 | ✗ | ★★ |
| 저널 작성 | ★★★ | ★★★ |
| 사후 분석 | ★★★ | ★★★ |

## PRD 작성 시 결정 포인트

- 어느 시나리오를 v1 범위 (M1~M3)에 포함할지 — 본 표를 기준으로 선택
- 각 시나리오에 대해 A 패턴/B 패턴/하이브리드 중 어느 것으로 구현할지
- 하이브리드 권고: "오케스트레이션은 Claude Code (A) + 엔진·데이터·실행은 외부 도구 (B)"
