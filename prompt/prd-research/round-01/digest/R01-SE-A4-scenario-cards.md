---
id: R01-SE-A4-scenario-cards
round: 1
teammate: SE
axis_id: A4
axis_name: 시나리오 워크플로우 요구사항 카드 6장
canonical_axis: scenario-card
kind: digest
extracted_from: R01-SE-full
extracts_sections: ["§3 카드 1~6"]
created_at: 2026-05-17
status: final
confidence: high  # 카드 자체는 명확한 추출
source_question: |
  주요 시나리오 6개의 입력·처리·산출·게이트·빈도·데이터 의존성 카드.
  PRD §4 시나리오 카탈로그의 템플릿 후보.
sources: []
linked:
  - R01-SE-full
  - R01-SE-A1-scenario-landscape
  - R01-SE-A3-data-infrastructure
  - R01-OA-A5-safety-gates
choices_count: 6
tradeoffs: []
saas_flag: false
notes: |
  본 카드 템플릿이 PRD §4의 단일 양식 후보. 신규 시나리오 추가 시 같은 7필드 강제.
  각 카드의 "게이트" 필드가 OA §4 L 레벨과 직접 연결.
---

# 시나리오 워크플로우 카드 6장 (SE × A4)

각 카드는 7필드 양식: 입력 / 처리 / 산출 / 게이트 / 빈도 / 데이터 의존 / (위험·비고).

## 카드 1 — 일일 시장 환경 리포트 (A1/B1)
- **입력**: SPY/QQQ/KOSPI/KOSDAQ EOD, 섹터 ETF, 매크로 (FRED), 부모 skill 다수
- **처리**: breadth → uptrend → regime → distribution → FTD → aggregator → exposure-coach
- **산출**: `daily_report_YYYY-MM-DD.md`, 0~100 conviction score, 자산배분 권고
- **게이트**: 사용자 한 줄 결재 (`OK to proceed / hold`) — Hook으로 SessionStart에 표시
- **빈도**: 매일 1회, EOD 후
- **데이터 의존**: yfinance + FMP + FRED + FINVIZ + pykrx

## 카드 2 — 유니버스 스크리닝 (A3/B3)
- **입력**: 사용자 의도 ("CANSLIM 후보", "한국 배당 성장주", "VCP")
- **처리**: 의도 분류 → 적절 screener → `breakout-trade-planner` 또는 `kanchi-dividend-sop` → `position-sizer`
- **산출**: 후보 표(JSON+MD), 진입/스탑/타겟, 포지션 크기, **주문 템플릿**
- **게이트**: 후보별 사용자 선별 + 리스크 한도 자동 체크
- **빈도**: 주 1~수회
- **데이터 의존**: FINVIZ Elite + FMP + pykrx/FDR + OpenDART (펀더멘털)

## 카드 3 — 시나리오 분석 (A2/B2)
- **입력**: 뉴스 헤드라인 / 사용자가 붙여넣은 이벤트
- **처리**: `scenario-analyzer` (1·2·3차 영향) → `strategy-reviewer` 세컨드 오피니언
- **산출**: 18M 시나리오, 추천 섹터/종목, Bear/Base/Bull
- **게이트**: 권고를 trader-memory에 thesis로 등록할지 사용자 결정
- **빈도**: 주 2~3
- **데이터 의존**: WebSearch + (선택) FRED 시계열

## 카드 4 — 본격 백테스트 (B6 / Branch A 약점)
- **입력**: 전략 YAML (entry/exit rules, stop, target, universe, period)
- **처리**: vectorbt 파라미터 grid → robustness 점수 → backtrader 단일 검증 → `backtest-expert` 해석 → `edge-strategy-reviewer` PASS/REVISE/REJECT
- **산출**: equity curve, drawdown, MAE/MFE, Sharpe, params heatmap, **kill criteria 기록**
- **게이트**: REVIEW 결과가 PASS여야만 paper/live 진입 후보화
- **빈도**: 월 1~2 또는 신규 가설마다
- **데이터 의존**: DuckDB+Parquet (KR+US 통합 EOD)

## 카드 5 — 주문 실행 + 실시간 모니터링 (B9+B10)
- **입력**: 카드 2 또는 카드 4가 만든 주문 템플릿
- **처리**:
  - `monitor_daemon.py` (Finnhub WS / KIS 실시간) → 트리거 발화 → Telegram 알람
  - 사용자 컨펌 → `order_daemon.py`가 결정론적 주문 (Alpaca/KIS/IBKR)
- **산출**: 체결 영수증, 포지션 업데이트, SOT 동기화
- **게이트**: **모든 주문은 사용자 컨펌 필수** (anchor ① 품질·② 로컬 — Claude 자율 발주 금지)
- **빈도**: 가변
- **위험**: 결정론적 코드 분리 + dry-run/`paper` 모드 default

## 카드 6 — 트레이드 저널·포스트모템 (A8/B8)
- **입력**: 체결 이벤트, 카드 1 일일 시장 환경, 카드 4 backtest 가정
- **처리**: `trader-memory-core` 상태전환(screen→watch→entry→hold→exit) → `signal-postmortem`
- **산출**: thesis lifecycle JSON, postmortem MD, 회기 분석 (가정 vs 실제)
- **게이트**: thesis 종료마다 강제 postmortem 작성 — 미작성 시 새 진입 차단 (품질 hook)
- **빈도**: 거래마다 + 주간 리뷰
- **데이터 의존**: SQLite SOT

## 게이트 ↔ L 레벨 매핑 (OA §4.1과 연결)

| 카드 | 게이트 종류 | L 레벨 |
|---|---|---|
| 1 | 사용자 한 줄 결재 | L1 Suggest |
| 2 | 후보별 사용자 선별 | L1 Suggest |
| 3 | thesis 등록 사용자 결정 | L0 Observe / L1 Suggest |
| 4 | PASS 자동 + 라이브 진입은 별도 컨펌 | L2 Stage |
| 5 | 모든 주문 사용자 컨펌 | L1 Suggest → L2 Stage |
| 6 | postmortem 강제 (코드 게이트) | (안전 게이트, L 무관) |

## PRD 작성 시 결정 포인트

- 본 카드 양식을 PRD §4의 단일 템플릿으로 채택
- 신규 시나리오 추가 시 7필드 강제 (PRD 작성 규칙)
- 게이트 × L 레벨 매핑을 PRD §6에 명시
- 카드별 데이터 의존을 §9 외부 인프라 스택과 동기화
