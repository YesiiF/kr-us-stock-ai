---
id: R01-OA-A4-component-mapping
round: 1
teammate: OA
axis_id: A4
axis_name: 사용자 표면(View) ↔ 내부 구성요소(Engine) 매핑
canonical_axis: component-mapping
kind: digest
extracted_from: R01-OA-full
extracts_sections: ["§3"]
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  사용자가 인지하는 표면 구성 요소와 내부 구성 요소의 매핑. 가려야 할 복잡도와
  노출이 불가피한 복잡도 구분. A vs B 디폴트 노출 정책.
sources: []
linked:
  - R01-OA-full
  - R01-OA-A1-persona-poweruser
  - R01-OA-A2-persona-investor
choices_count: 10  # 매핑 행
tradeoffs:
  - "추상화 vs 디버깅 가능성"
  - "발신자 책임 명확 vs 사용자 부담 최소화"
saas_flag: false
notes: |
  "결과는 항상 구조화 데이터(JSON/dict)로 반환, 텍스트 출력은 렌더러" 원칙이
  M4 B 어댑터 추가의 핵심 가능 요건 — OA §5.4 #1.
---

# 사용자 표면 ↔ 내부 구성요소 매핑 (OA × A4)

## 매핑 표

| 사용자 표면 (View) | 내부 구성 요소 (Engine) | 가림 권장 |
|---|---|---|
| "오늘의 시장 요약" 카드 | market-news-analyst sub-agent + WebFetch + 캐시 + 토큰 추적 | **B 완전 가림**, A는 토큰 비용 노출 옵션 |
| "매수 후보 N개" 리스트 | vcp-screener / canslim-screener / value-dividend-screener + SOT + 랭킹 결합기 | **B 결과만**, A는 어느 스크리너 기여 표시 |
| "리스크 알람" | market-top-detector + ftd-detector + ibd-distribution-day-monitor 합성 | **B 합성 결과만**, A는 개별 신호 분해 |
| "오늘 주문할 수량/가격" | position-sizer + Kelly/ATR + 포지션 한도 + 슬리피지 | **B 숫자만**, A는 계산 가정 노출 |
| "백테스트 리포트" | strategy.yaml + 데이터 로더 + 시뮬레이션 + 메트릭 | **B 요약 통계**, A는 전체 trade ledger |
| "거래 기록" | SOT + 브로커 어댑터 동기화 + 비용/세금 | 테이블 뷰 (B+A 공통), **B 스키마 가림**, A 노출 |
| "포트폴리오 현황" | 브로커 어댑터 실시간 + 캐시 + 통화 환산 + 손익 | **B 위젯**, A는 API 호출 빈도·캐시 정책 노출 |
| 설정(증권사 키 등) | OS 키체인 + .env + 시크릿 마스킹 + 토큰 갱신 | 마법사로 가림 (B+A 공통). A는 직접 편집 옵션 |
| 스케줄/Hook | OS 스케줄러 + Claude Code Hook + 작업 큐 | **B 완전 가림**, A 직접 편집 |
| LLM 추론 로그·토큰 비용 | Anthropic API 호출 로그 | **B 숨김 가능**, A 실시간 노출 |

## 노출 불가피 (양쪽 공통)

1. **API 키 발급 절차** — 증권사 측 강제 본인 인증·약관. 시스템 자동화 불가. 가이드·동영상·체크리스트로 완화.
2. **시장 휴장일/거래 시간대 차이** — KR/US 시간대·휴장일·서머타임. 캘린더 표시 필수.
3. **첫 1회 데이터 백필 시간** — 수십 분~수 시간. 진행 표시기로 완화.
4. **금전 손실 가능성 고지** — 법적·윤리적으로 가릴 수 없음. 첫 실행 명시 동의 필요.

## 가려야 할 복잡도 (B 특히)

1. Hook/Sub-agent 구성 — 사용자가 알 필요 없음.
2. 데이터 캐시 정책·갱신 주기 — "5분 전 기준" 신선도 표시로 추상화.
3. 토큰 비용·LLM 호출 횟수 — 월간 요금제 안에 캡슐화.
4. 에러 스택 트레이스 — "잠시 후 다시 시도. 문제 시 진단 보내기"로 추상화.

## 추상화 경계의 위험

추상화가 과하면 파워 유저가 디버깅 못 함 → **"개발자 모드" 토글 필요**. Branch A 디폴트 ON, Branch B 디폴트 OFF.

## A 우선 + B 어댑터 후속을 위한 사전 결정 (OA §5.4 6개)

1. **결과는 항상 구조화 데이터(JSON/dict) 반환** — 텍스트는 렌더러가. 카드 UI 변환 쉬워짐.
2. **모든 sub-agent의 "왜"는 자연어 한 문단 함께 출력** — A 안 봐도 됨, B는 그것만 봄.
3. **설정은 YAML/JSON 정형 스키마** — 마법사 생성과 텍스트 편집이 같은 SOT 봄.
4. **알림은 추상화된 채널** — `notify(target, message)` 인터페이스. A=stdout/파일, B=텔레그램/카톡 어댑터.
5. **인증/시크릿은 일관 추상화** — OS 키체인 우선, .env fallback.
6. **L0–L4 게이트는 코드 안에 처음부터** — 나중에 추가하면 위험.

→ 이 6개가 잡혀 있으면 B 추가는 얇은 어댑터/UI 레이어. 안 잡혀 있으면 v1 사실상 폐기·v2 다시.

## PRD 작성 시 결정 포인트

- 본 매핑 표를 PRD §2 또는 §7에 시각화
- 6개 사전 결정을 PRD §3 시스템 경계의 "non-negotiable"로
- "개발자 모드" 토글의 정확한 정의 (한 줄 설정 변경으로 표면 전환)
- 노출 불가피 4개의 사용자 경험 완화 정책 (Stage 2 설치 마법사와 결합)
