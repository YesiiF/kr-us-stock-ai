---
id: R01-WA-A2-branching-recovery
round: 1
teammate: WA
axis_id: A2
axis_name: 분기·반복·실패 복구
canonical_axis: branching-recovery
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.2", "Branch B §2-B.2"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  분기·반복·실패 복구 메커니즘 후보의 선택지·근거·트레이드오프. "결정성=Python/Hook,
  정성=LLM" 경계 도출. 재시도 예산·롤백·idempotency 정책.
sources: []
linked:
  - R01-WA-full
  - R01-SS-A5-failure-recovery
  - R01-OA-A5-safety-gates
choices_count: 3
tradeoffs:
  - "결정성 vs 표현력 (Hook exit code vs LLM 자연어 분기)"
  - "재진입성 vs 단순성 (state machine SOT vs LLM 흐름)"
  - "LLM 누적 비결정성 vs 작업 분리 부담"
saas_flag: false
notes: |
  "결정적=Python/Hook, 정성=LLM" 경계는 4 teammate 합의 핵심. 본 보고서가 발원지.
---

# 분기·반복·실패 복구 (WA × A2)

## 분기 메커니즘 후보 (3가지)

### ① Hook exit code 분기
- PreToolUse Hook이 비-0 반환 시 도구 호출 차단.
- **장점**: 결정적. 주문 직전 위험 게이트("포지션 한도 초과"면 차단)에 자연스러움.
- **단점**: 표현력 빈약 (boolean 수준). "어느 분기로 갈지"는 어렵다.

### ② Sub-agent의 LLM 자연어 분기
- 오케스트레이터 프롬프트에 "IF X THEN A ELSE B" 자연어로.
- **장점**: 표현력 풍부.
- **단점**: LLM 비결정성 → 동일 입력에 다른 분기 가능. **결정성이 중요한 주문 단계에 부적합**.

### ③ State machine in SOT
- SOT 파일에 현재 phase 명시 (`phase: SCREEN_DONE`), 다음 커맨드가 phase 검증·전이.
- **장점**: 가장 결정적·디버깅 쉬움.
- **단점**: phase 정의·전이 규칙 사전 설계 필요.

## 권장 분리 (제안 — 단정 아님)

> **결정적 분기 = Python·Hook / 정성 분기 = LLM / 안전 게이트 = Hook exit 2**

이 분리는 SS §4 anti-pattern #3("LLM이 안전 룰 판단 금지")과 정확히 합치한다.

## 반복(루프) 메커니즘

- Claude Code 자체에 명시적 `for` 루프 없음. LLM 자연어 반복 또는 외부 스크립트 반복.
- 종목 수십 개 이상이면 LLM 자연어 반복은 누락 위험.
- **권장**: 외부 PowerShell/Python 스크립트가 종목 리스트 받아 `claude -p` 반복 호출. → 단 "Claude Code 단독"의 경계를 살짝 넘음 (Branch A의 한계).
- Branch B에서는 Python 측 `asyncio` fan-out → 100종목 스크리닝 수 초 내 완료.

## 실패 복구

### 재시도 예산 (retry budget)
- SOT에 `retry_count`, `last_error` 필드.
- 각 단계 진입 시 Hook이 검증. 3회 초과 시 자동 중단·알림.
- (Note: 부모 프로젝트의 RB1-RB3 패턴과 일치 — `validate_retry_budget.py`)

### 롤백 지점
- 각 단계 시작 시 SOT 스냅샷을 `state/snapshots/YYYYMMDDHHMM.yaml`로 보존.
- 실패 시 가장 최근 정상 스냅샷 복귀.
- 변형: SOT 디렉토리를 git 워킹 트리로 두고 `git stash`/`git reset` 활용 (외부 git 호출 필요).

### 알림 채널
- SessionEnd/Stop Hook에서 텔레그램·이메일.
- 부모 `telegram:configure` skill로 Claude Code 단독 범위에서 구현 가능.

## Branch B 추가 정책

### 외부 API 폴백 트리
- 가격: KIS → LS → 네이버 → 캐시
- 미국 시세: Alpaca → Polygon → Tiingo → AlphaVantage → 캐시
- 뉴스: 한경 → 연합 → 네이버 → RSS 캐시
- 폴백은 Python 처리, LLM은 `fallback_used: kis_failed → ls_ok` 메타데이터만 받음.

### Idempotency
- 주문 단계는 `client_order_id` 기준 중복 방지.
- KIS·Alpaca·IBKR 모두 지원 (확인 필요 — 명칭 다름).

## PRD 작성 시 결정 포인트

- 어느 단계가 "결정적", 어느 단계가 "정성"? 결정성 매핑이 §3 시스템 경계의 핵심.
- State machine in SOT의 phase 어휘 표준화 필요.
- 폴백 트리는 Branch B의 표준 — SE §2-B 외부 데이터 매트릭스와 연결.
