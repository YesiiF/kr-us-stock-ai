---
id: R01-WA-A1-pipeline-unit
round: 1
teammate: WA
axis_id: A1
axis_name: 파이프라인 기본 단위
canonical_axis: pipeline-unit
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.1", "Branch B §2-B.1"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  파이프라인 기본 단위(태스크 / 세션 / 프롬프트 체인)의 선택지·근거·트레이드오프 추출.
  Branch A vs B 각각의 변형 + 주식 도메인 적합성 + 권장 조합.
sources: []
linked:
  - R01-WA-full
  - R01-WA-A2-branching-recovery
choices_count: 3
tradeoffs:
  - "재현성 vs 컨텍스트 연속성"
  - "시점 일관성 vs 토큰 효율"
  - "부분 실패 복구 vs 단일 컨텍스트 흐름"
saas_flag: false
notes: |
  Branch B에서 세 단위 모두 그대로 사용되나, 계산은 외부로 위임되어 LLM 단이 가벼워짐.
---

# Pipeline 기본 단위 (WA × A1)

## 선택지 (3가지)

### ① 태스크 단위 (Slash Command = 파이프라인 1단계)
- **구현**: `/screen-kr`, `/risk-check`, `/order-build`, `/journal-close` 등 단계별 슬래시 커맨드. 각 커맨드는 입력 파일을 읽고 출력 파일을 쓴다.
- **강점**: 재진입성·재현성 최고. 명시적 입·출력 계약. 부분 실패 시 해당 단계만 재실행 가능.
- **약점**: 단계마다 호출 필요 → 완전 자동화에 외부 스케줄러(Windows Task Scheduler, cron, `loop` skill) 의존 → "단독" 경계 흐림.
- **주식 도메인 적합성**: 높음. 시점 의존성(KST 09:00·EST 09:30 등) 기록·검증 자연스러움.

### ② 세션 단위 (`/clear`로 분리되는 대화 = 파이프라인 1실행)
- **구현**: SessionStart Hook이 SOT를 주입, 한 세션 안에서 스크리닝→리서치→리스크→주문 연속, SessionEnd Hook이 결과 commit.
- **강점**: 컨텍스트 연속성 최고. 정성 판단이 다음 단계에서 그대로 활용.
- **약점**: 30분 이상 세션이면 시세 변동 → 의사결정 일관성 깨짐. PreCompact 위험.
- **주식 도메인 적합성**: 중간. 시점 민감도 낮은 정성 리서치에만.

### ③ 프롬프트 체인 (Sub-agent 위임 그래프)
- **구현**: 오케스트레이터 커맨드가 `screener-agent` → `researcher-agent` → `risk-agent` → `trader-agent` → `journalist-agent` 순차/병렬 호출. 각 sub-agent는 자체 컨텍스트 윈도우.
- **강점**: 컨텍스트 격리로 토큰 효율 최고. reviewer/fact-checker 분리하는 4계층 품질 게이트와 자연 결합.
- **약점**: sub-agent 간 데이터 전달이 "파일 또는 반환 텍스트"만. 복잡 자료구조(DataFrame, 옵션 체인) 전달 비효율. 실패 처리는 호출자가 텍스트 파싱 추론 (확인 필요).
- **주식 도메인 적합성**: 높음 (단 데이터 가벼울 때 — 후보 50종목 이하).

## 트레이드오프 매트릭스

| 차원 | 태스크 | 세션 | 프롬프트 체인 |
|---|---|---|---|
| 재현성 | ★★★ | ★ | ★★ |
| 시점 일관성 | ★★★ | ★ | ★★ |
| 컨텍스트 연속성 | ★ | ★★★ | ★★ |
| 토큰 효율 | ★★ | ★ | ★★★ |
| 부분 실패 복구 | ★★★ | ★ | ★★ |

## Branch B 변화

- 태스크 단위 슬래시 커맨드 = 얇은 오케스트레이터. 실 계산은 `python scripts/screen.py` 호출.
- 세션 단위는 시점 의존성과 여전히 충돌하나 무거운 계산이 빠져 PreCompact 위험 감소.
- 프롬프트 체인의 sub-agent는 "MCP 도구 호출자" 역할.
- 시점 일관성 ↑ (외부 API 빠름), 재현성 ↓ (응답 시점마다 다름 → 캐시 정책 핵심), 토큰 효율 ↑↑.

## 권장 조합 (제안 — 단정 아님)

- **외층 = 태스크 단위** (재현성·시점 일관성)
- **내층(리서치) = 프롬프트 체인** (토큰 효율·컨텍스트 격리)
- **세션 단위 = 인터랙티브 디버깅 모드에만**

## PRD 작성 시 결정 포인트

- 어느 시나리오를 어느 단위로? 시나리오 카드(R01-SE-A4)와 매핑 필요.
- 외부 스케줄러를 "Claude Code 단독"의 외부로 두는가, 안으로 두는가? (A-P1 파킹 로트)
- Sub-agent 결과 포맷(JSON 강제)의 파싱 실패 처리 정책 — A-P2 파킹 로트.
