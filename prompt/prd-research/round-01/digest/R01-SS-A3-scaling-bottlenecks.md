---
id: R01-SS-A3-scaling-bottlenecks
round: 1
teammate: SS
axis_id: A3
axis_name: 확장 한계·병목 (종목 수·거래 빈도·rate limit)
canonical_axis: scaling-limits
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§1.3", "§2.3", "§5"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  SOT 잠금 충돌, 종목 수 증가 시 컨텍스트 윈도우 소진, rate limit, 거래 빈도 임계점,
  멀티 사용자 제약. Branch A/B 임계점 비교.
sources: []
linked:
  - R01-SS-full
  - R01-WA-A3-sot-persistence
  - R01-WA-A6-multi-teammate
choices_count: 5  # 병목 5
tradeoffs:
  - "스윙(보유 수일~수주) vs 데이트레이드"
  - "종목 50개 vs 100+ 컨텍스트 한계"
  - "Claude Code 요청-응답 사이클 vs 실시간성"
saas_flag: false
notes: |
  거래 빈도·종목 수 임계점이 Branch A/B 선택의 강한 신호. 사용자 자가진단 (R01-X-assumptions-needed #5, #6) 답에 의존.
---

# 확장 한계·병목 (SS × A3)

## Branch A 병목 5개

### 1. SOT 파일 잠금 충돌
- 단일 JSON/Markdown을 여러 sub-agent가 동시 수정 → race
- 해결: SQLite WAL 모드 또는 advisory lock (R01-WA-A3 참조)

### 2. 종목 수 증가 → 컨텍스트 윈도우 소진
- 100종목 thesis full text (1종목 평균 1~2k 토큰) = 100~200k → Opus 200k vs 1M 윈도우 사이
- **해결**: thesis는 SQLite에, "현재 관심 10종목"만 컨텍스트 로딩하는 lazy loader sub-agent

### 3. Claude API rate limit
- Max 플랜의 5시간 윈도우 제한
- 여러 sub-agent 병렬 실행은 같은 한도 공유 → 병렬화 이득 빨리 소진

### 4. 거래 빈도 증가 → 실시간성 한계
- Claude Code 본질이 요청-응답 사이클 (수 초~수십 초)
- **분 단위 데이트레이드는 부적합**
- 틱/초 단위 실행은 별도 Python 스크립트가 직접 처리하고 Claude는 사후/사전 의사결정만 → 분리 필수

### 5. 멀티 Teammate 한계
- Branch A 본질은 단일 사용자·단일 머신
- "팀" 자체 어려움. 가족·파트너 1인 추가도 권한 분리·감사 추적 부담

## Branch B 확장성 향상

| 병목 | Branch B 완화 |
|---|---|
| 종목 수 | 1000개+ 가능 (시계열 DB·DuckDB·Polars) |
| 멀티 사용자 | Prefect RBAC·다중 user 지원 → 가족·외주 분석가 추가 가능 |
| 거래 빈도 | Python이 분/초 단위 트리거 직접 처리 → Claude 깨우지 않고 자동 매매 |
| Rate limit | 외부 시세·브로커 API rate limit이 새 병목. 워크플로우 엔진 측 backoff 견고 |

## 거래 빈도·종목 수 임계점 (Branch 선택의 강한 신호)

| 의도 | 권고 |
|---|---|
| 스윙(보유 수일~수주) + 종목 ≤ 50 | **Branch A** 시작 후 6개월 시점에 B로 점진 |
| 데이트레이드 또는 종목 100+ | **처음부터 Branch B** |
| 외부 학습 시간 없음·단일 PC | Branch A 유지 + anti-pattern 주간 자기점검 |

## "자율성 증가 = 책임 추적 비중 증가" (Branch B 주의)

Python이 자율 매매하면 **자동화 비중과 책임 추적 비중의 비대칭 위험** (SS §4 anti-pattern #5). 따라서:
- 자율 단계 명시화 (L0~L4)
- 각 단계 통과 기준 사전 정의
- 1단계라도 추가 시 회귀 테스트

## PRD 작성 시 결정 포인트

- 사용자 자가진단 #5(거래 빈도)·#6(종목 수)으로 Branch 분기 (R01-X-assumptions-needed)
- 종목 수 임계 (예: 50/100) 도달 시 lazy loader 사전 설계
- 거래 빈도가 데이트레이드인 경우 v1을 Branch B로 시작 권고
- Python 자율 데몬 + L 레벨 게이트 동기화 (R01-OA-A5)
