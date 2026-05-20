---
id: R01-OA-A3-user-journey
round: 1
teammate: OA
axis_id: A3
axis_name: 사용자 여정 (설치 → 확장) 6단계 마찰·이탈 위험
canonical_axis: user-journey
kind: digest
extracted_from: R01-OA-full
extracts_sections: ["§1.3", "§2.3", "§5.5"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  설치 → 초기 설정 → 첫 실행 → 매일 반복 → 신뢰 확보 → 확장의 6단계 여정.
  각 단계 마찰·이탈 위험 (A 파워 vs B 일반). 권장 로드맵 M1~M5.
sources: []
linked:
  - R01-OA-full
  - R01-OA-A1-persona-poweruser
  - R01-OA-A2-persona-investor
choices_count: 6  # 단계
tradeoffs:
  - "사용자 진입 비용 vs 시스템 깊이"
  - "M1 A 우선 vs B 우선 (사용자 자가진단 의존)"
saas_flag: false
notes: |
  M1~M5 로드맵 스케치가 PRD §14의 단일 후보. M2 paper trading 90일 통과 기준이
  L 레벨 승급 가능 시점.
---

# 사용자 여정 — 6단계 (OA × A3)

## Stage별 마찰·이탈 위험 비교

| Stage | Branch A (파워 유저) 이탈 위험 | Branch B (일반 사용자) 이탈 위험 |
|---|---|---|
| 1. 설치 | 낮음 (README 어지러워도 끝까지) | **매우 높음** (95%+ 추측 — Node/npm 한 줄에 막힘) |
| 2. 초기 설정 (API 키 발급 등) | 중간 (며칠 묵힐 수 있음) | **매우 높음** (그림 한 장 없으면 99% 포기) |
| 3. 첫 워크플로우 실행 | 중간 (환각된 가격 1회로 신뢰 깨짐) | 높음 (액션 명료성 부족 시 ChatGPT로 회귀) |
| 4. 매일 반복 (Week 1~4) | 낮음 (비결정성에 익숙. 단 월 $200+면 ROI 재평가) | 높음 (PC 켜는 습관 없음. 모바일 채널 필수) |
| 5. 신뢰 확보 (Month 1~3) | 낮음 (로그 일관성만 있으면 자연 진입) | 중간 (1~2회 좋은 추천이 맞으면 형성) |
| 6. 확장 (Month 3+) | 낮음 (시스템이 "내 시스템" 됨) | 거의 없음 ("더 알려달라" 정도) |

## Stage별 권장 액션 (PRD §14·§7에 매핑)

### Stage 1 (설치)
- A: `requirements.txt`/`pyproject.toml`/OS 분기를 명확히. 1시간 이내 통과.
- B: OS별 설치 프로그램 (.msi/.dmg). 의존성 자동.

### Stage 2 (초기 설정)
- A: API 키 발급 가이드 충실 (한투 KIS의 모의→실전 다단계).
- B: 마법사 — 6~8단계 클릭으로 완료.

### Stage 3 (첫 워크플로우)
- A: 결과의 데이터 출처 추적 가능해야 신뢰.
- B: "그래서 사라는 거야 말라는 거야"가 명확한 액션 카드.

### Stage 4 (매일 반복)
- A: 토큰 비용 가시화 (월 $200 임계).
- B: 모바일 알림 채널 (텔레그램·카톡·이메일 중) 필수.

### Stage 5 (신뢰 확보)
- A: 로그 포맷 일관 (DuckDB 쿼리 가능).
- B: "왜 이 종목" 한 문단 자연어 (raw 차트 X).

### Stage 6 (확장)
- A: 신규 sub-agent 추가의 회귀 테스트.
- B: 거의 없음. "더 자주" 정도.

## 권장 로드맵 M1~M5 (OA §5.5)

| 단계 | 목표 | 누구 위주 |
|---|---|---|
| **M1 — Foundation** | SOT, 신호 엔진 한두 개, 브로커 어댑터 1개(예: 한투), L0–L1 동작 | A 전용 |
| **M2 — Validation** | 백테스트 ↔ 라이브 브리지, paper trading 90일 | A 전용 |
| **M3 — Hardening** | L2 게이트, 감사 로그, 백업 | A |
| **M4 — B Adapter** | 마법사, 모바일 알림 채널, 카드 UI. 핵심 안 건드림 | B 진입 |
| **M5 — B Expansion** | 알림 프리셋, 거래 기록 자동화, "체결됨" 버튼 | B 확장 |

## M2 통과 객관 기준 (정량화 필요 — R7 파킹 로트)

- paper trading 90일 + 백테스트↔라이브 정합성 ≥ X% (X는 차후 결정)
- 메트릭 후보: 체결가 차이·슬리피지·승률 차이·Sharpe 차이
- 본 기준 미달 시 L2+ 진입 불가

## PRD 작성 시 결정 포인트

- 본 로드맵을 PRD §14의 단일 후보로 채택
- M2 통과 기준 X% 정량화 (별도 round 또는 사용자 결정)
- Stage 1·2·4의 이탈 위험 완화 정책을 §7 운용 안전 UX에 반영
- "사용자 본인이 페르소나 A에 가깝다"는 자가진단을 PRD §2에 명시 + 자가진단이 B에 가까우면 시스템 자체 가정 재검토
