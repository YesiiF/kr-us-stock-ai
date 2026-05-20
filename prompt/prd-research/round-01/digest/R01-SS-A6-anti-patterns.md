---
id: R01-SS-A6-anti-patterns
round: 1
teammate: SS
axis_id: A6
axis_name: 양 Branch 공통 anti-pattern Top 5
canonical_axis: safety-gates  # 다축 (safety + auditability + observability)
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§4"]
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  Branch A·B 공통의 anti-pattern 5개. 각 항목은 PRD의 비기능요구(NFR) 후보.
sources: []
linked:
  - R01-SS-full
  - R01-WA-A2-branching-recovery
  - R01-OA-A5-safety-gates
  - R01-WA-A3-sot-persistence
choices_count: 5
tradeoffs:
  - "단일 큰 sub-agent vs 책임 분리 부담"
  - "rationale 의무 vs 토큰 비용"
  - "안전 룰 코드 게이트 vs LLM 유연성"
saas_flag: false
notes: |
  5개 모두 PRD §6 또는 §11의 하드 요구사항(non-negotiable) 후보. 특히 #3는 4 teammate
  합의의 핵심 anchor 원칙.
---

# 양 Branch 공통 anti-pattern Top 5 (SS × A6)

## #1. "한 큰 sub-agent"가 모든 의사결정 담당

- **현상**: 단일 sub-agent에 200k 토큰 컨텍스트를 매번 던지는 패턴.
- **결과**: 토큰 비용 폭증 + 변경 시 영향 범위 큼 + 디버깅 불가능.
- **상쇄**: 책임 분리된 작은 sub-agent + 명시적 데이터 contract.
- **연결**: R01-WA-A6 (멀티 Teammate)

## #2. rationale 미기록 의사결정

- **현상**: 매수·매도 결정만 기록하고 "왜"를 빼는 것.
- **결과**: 1개월 후 본인도 추적 불가. postmortem·signal-postmortem 자체 불가능.
- **상쇄**: 모든 결정에 `rationale` + `inputs_hash` 필수.
- **연결**: R01-SS-A4 decision log 스키마

## #3. AI가 "안전" 룰까지 판단 (anchor 원칙)

- **현상**: 손절 라인·일일 손실 한도·포지션 사이즈 상한 같은 **불변량**을 LLM이 매번 다시 판단.
- **위험**: LLM이 가끔 "예외 상황이라며" 룰 위반을 합리화.
- **상쇄**: 안전 룰은 **하드코딩된 Python이 차단**. LLM은 결정을 제안, Python이 게이트키퍼.
- **연결**: R01-WA-A2 (결정성=Python/Hook), R01-OA-A5 (L0~L4)
- **상태**: **4 teammate 모두 같은 결론** — PRD §3 시스템 경계의 1순위 원칙

## #4. 로그·메트릭 후순위

- **현상**: "일단 작동시키고 나중에 모니터링 붙이자".
- **결과**: 작동 시작 직후 1~2주 사이 이미 수십 건의 결정·실행 누적. 후행적 관측 불가능.
- **상쇄**: **첫 커밋부터 SQLite 이벤트 로그 + trace_id 의무화**.
- **연결**: R01-SS-A4 (관찰가능성), R01-OA-A5 (감사 가능성)

## #5. 자동화 비중과 책임 추적 비중의 비대칭

- **현상**: 자동화는 빠르게 늘리고 감사 추적은 천천히.
- **결과**: 사고 시 책임 위치 식별 불가 → 사용자 자신에 대한 신뢰 파괴.
- **상쇄**: 자동화 신뢰 단계(L0 suggest only → L1 → L2 → L3 → L4)를 **명시 단계화**. 각 단계 통과 기준 사전 정의.
- **연결**: R01-OA-A5 (5단계 신뢰 모델)

## PRD 작성 시 결정 포인트

- 5개 anti-pattern 모두를 PRD §6 또는 §11의 **non-negotiable**로 등재
- #3는 PRD §3 시스템 경계 "결정성=Python/Hook, 정성=LLM"의 표준 인용 출처
- #4는 PRD §11 관찰가능성의 "첫 커밋부터" 요구사항
- #5는 PRD §6 L 레벨 framework의 정당화
- #1·#2는 §3 sub-agent 설계 + §5 decision log 스키마와 결합
