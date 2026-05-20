---
id: R01-SS-A5-failure-recovery
round: 1
teammate: SS
axis_id: A5
axis_name: 실패 복구·서킷브레이커·재시도 예산·heartbeat
canonical_axis: failure-recovery
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§1.5", "§2.5"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  부분 실패 처리 정책 (시세 다운·토큰 초과·인터넷 단절), 재시도 예산 RB1~RB3,
  서킷브레이커, 사용자 부재 중 자율 실행 트리거 (heartbeat, panic.flag).
sources: []
linked:
  - R01-SS-full
  - R01-WA-A2-branching-recovery
choices_count: 4  # 시나리오 4
tradeoffs:
  - "보수 모드(자동 차단) vs 사용자 경험"
  - "재시도 비용 vs 신뢰성"
  - "Claude 다운 시 폴백 LLM vs Claude-only 정합"
saas_flag: false
notes: |
  RB1~RB3 패턴은 부모 프로젝트 `validate_retry_budget.py`와 일치.
  heartbeat·panic.flag는 사용자 부재 운용의 핵심 메커니즘.
---

# 실패 복구·서킷브레이커 (SS × A5)

## 부분 실패 처리 정책 (Branch A 표준)

| 실패 상황 | 처리 |
|---|---|
| **시세 API 다운** | 마지막 캐시 + STALE 플래그 + 신규 진입 금지 모드 |
| **토큰 한도 초과** | Opus → Sonnet → Haiku 다운그레이드. 그래도 안 되면 "no-decision 모드" (기존 포지션 유지·신규 진입 중단) |
| **인터넷 단절** | 모든 신규 주문 차단. 기존 stop-loss는 로컬 보관 브로커 API로 지속 폴링 시도 |
| **브로커 API 실패** | (Branch B) primary → secondary → 캐시 → OPS_LOCK 플래그 |

## 재시도 예산 RB1~RB3

| 예산 | 시간 단위 | 정책 |
|---|---|---|
| **RB1** | 분 | 즉시 3회 지수 백오프 |
| **RB2** | 시간 | 15분 후 재시도, 최대 4회 |
| **RB3** | 일 | 다음 사이클까지 대기 + 알림 |

(부모 프로젝트 `validate_retry_budget.py` 패턴과 합치)

## 서킷브레이커

- 연속 N회 실패 시 해당 sub-agent를 6시간 격리
- **일일 손실 한도 (예: 자본의 2%) 도달 시 모든 주문 차단** (사용자 자가진단 #7 자본 규모 + L 레벨에 의존)

## 사용자 부재 중 자율 실행 트리거

### heartbeat 파일
- `liveness.txt` — 5분마다 갱신
- 외부에서 텔레그램으로 확인 가능
- 멈춰있으면 사용자가 시스템 다운 인지

### panic.flag 파일
- 텔레그램 명령 `/stop`이 이 파일 생성
- 모든 hook이 즉시 종료

## Branch B 추가 안전망

- 워크플로우 엔진의 **재시도·서킷브레이커·dead letter queue** 산업 표준 수준
- Claude API 다운 시 워크플로우 엔진이 자동 대기·degrade 모드 (Branch A보다 우아)
- 인터넷 단절 시 **로컬 큐가 메시지 보존** → 복구 후 재처리
- 비상 정지: Grafana alert → 웹훅 → kill switch (브로커 전 포지션 시장가 청산은 별도 권한 게이트)

## 사용자 자가진단 의존 정책

| 정책 | 자가진단 항목 |
|---|---|
| 일일 손실 한도 % | #7 자본 규모 + #8 자율성 허용 범위 |
| Kill-switch 채널 | #11 LLM 외 fallback + 알림 채널 |
| 자율 실행 허용 시간대 | #3 PC 가용성 |
| 데이터 정체 시 보수 모드 | #5 거래 빈도 (스윙이면 보수 더 강하게) |

## PRD 작성 시 결정 포인트

- 본 폴백 트리·RB1~RB3·서킷브레이커를 PRD §13의 표준으로 채택
- 일일 손실 한도 % 정량화 (자가진단 #7 후)
- heartbeat·panic.flag 구현 책임 주체 (Hook? 별도 daemon?)
- Branch B 도입 시 dead letter queue·워크플로우 엔진 선택 (Prefect vs Dagster)
- Claude API SPOF 완화 — 사용자 #11 답에 따라 GPT/Gemini fallback 또는 no-decision 모드
