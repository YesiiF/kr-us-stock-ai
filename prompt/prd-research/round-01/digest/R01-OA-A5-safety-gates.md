---
id: R01-OA-A5-safety-gates
round: 1
teammate: OA
axis_id: A5
axis_name: 운용 안전 — L0~L4 신뢰 모델 + 감사 가능성
canonical_axis: safety-gates
kind: digest
extracted_from: R01-OA-full
extracts_sections: ["§4.1", "§4.2", "§4.3", "§4.4"]
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  주문 자동화의 5단계 신뢰 모델 L0~L4, 금전 손실 단계의 UX 패턴, 감사 가능성,
  로컬 실행에서 약한 부분 (시간 동기화·시크릿·백업·부정 사용).
sources: []
linked:
  - R01-OA-full
  - R01-WA-A5-hooks-mapping
  - R01-WA-A2-branching-recovery
  - R01-SS-A4-observability
choices_count: 5  # L0~L4
tradeoffs:
  - "자율성 vs 책임 추적"
  - "사용자 신뢰 vs 자동화 ROI"
  - "감사 로그 보관 비용 vs 사후 추적 가능성"
saas_flag: false
notes: |
  L0~L4 모델은 SS anti-pattern #5와 결합되어 PRD §6의 핵심 framework. M2 paper 90일은
  L 레벨 승급 trigger.
---

# 운용 안전 — L0~L4 신뢰 모델 + 감사 가능성 (OA × A5)

## 5단계 신뢰 모델 (L0~L4)

| Level | 동작 | 인간 승인 | 적합 사용자 |
|---|---|---|---|
| **L0 — Observe** | 정보 수집·요약만 | 불필요 | B, A 초반 |
| **L1 — Suggest** | 매수/매도 후보 제안, 사용자가 수동 실행 | 사용자가 실행 결정 | B, A 초반 |
| **L2 — Stage** | 주문서 dry-run 준비, 사용자가 "송신" 버튼 한 번 | 모든 송신 직전 확인 | A, B 중급 |
| **L3 — Conditional Auto** | 사전 정의 규칙 안에서만 자동 송신 | 규칙 외 모두 차단 | A 위주 |
| **L4 — Full Auto** | 전략 단위 자동 송신 | Kill-switch만 인간 | A 고급 (권장 안 함) |

### 경계 원칙
- 신규 사용자: L0–L1만 노출. 90일 사용 후 L2 권유.
- L3 이상: 옵트인. 손절 한도 + 일일 최대 손실 한도 강제.
- L4: 기본 비활성. **paper trading 90일 정합성 ≥ X% 객관 조건** 충족 시에만 (X는 미정 — R7 파킹 로트).

## 금전 손실 단계의 신뢰 유지 UX 5패턴

1. **"최후 요약 카드"** — 종목·수량·가격·예상 비용·예상 최대 손실(-X% 시) 한 화면.
2. **연쇄 실수 방지** — 동일 종목·방향 N분 내 N회 송신 차단 (rate limit).
3. **장 시작/마감 ±5분 추가 확인** — 변동성 시간대 의도 외 주문 방지.
4. **"되돌리기"는 거짓말** — 체결은 되돌릴 수 없음. "반대 주문 가이드"를 비용과 함께.
5. **에러는 큰 글자로** — 토큰 만료·잔고 부족·시장 휴장은 명료한 한국어 화면 중앙.

## 감사 가능성 (Auditability)

### 필수 보관 항목
- 모든 주문 시도의 (의도, 컨텍스트, LLM 추론, 송신 전후 상태, 브로커 응답).
- 각 sub-agent 호출의 입력/출력 해시.
- SOT 변경 이력 (append-only 또는 audit table).

### 보관 위치
- 로컬 디스크 우선.
- **외부 저장소 옵션**: 사용자 지정 개인 클라우드·외장 SSD에 일별 압축 백업. **SaaS 가정 금지**.

### 감사 부담의 균형
- A: raw 형태 노출 (JSONL + DuckDB 쿼리).
- B: "왜 이 결정?" 한 문단 자연어. raw는 "진단 모드"에서만.

## 로컬 실행에서 특히 약한 부분 (4가지)

1. **시간 동기화** — NTP 멈춤 사례 흔함. 시스템 시작 시 시간 오차 확인·경고.
2. **시크릿 저장** — `.env` 평문 위험. OS 키체인 권장 (Credential Manager / macOS Keychain). (Claude Code·MCP 서버 키체인 표준 지원 확인 필요)
3. **백업 부재 단일 장애점** — 로컬 SQLite 깨지면 모든 기록 손실. 자동 백업·체크섬 검증 필수.
4. **부정 사용** — 가족 PC 공유 시 의도치 않은 주문 — OS 레벨 잠금(생체·OS 비번 재확인) 이상적이나 구현 부담 큼. 최소 비활성 후 재인증.

## SS §4 anti-pattern과의 연결

- anti-pattern #3 (LLM이 안전 룰 판단 금지) ↔ L 레벨 코드 게이트
- anti-pattern #5 (자동화/책임 추적 비대칭) ↔ 본 L0~L4 명시적 단계화

## PRD 작성 시 결정 포인트

- L0~L4 framework를 PRD §6의 단일 표준으로 채택
- M2 paper 90일 통과 기준 X%의 정량화 (별도 round)
- 5개 UX 패턴을 §7 운용 안전에 인용
- 백업 정책 (자동 빈도·매체·체크섬) — §11 관찰가능성 또는 §13 실패 복구
- 한국 사정의 "가족 공유 PC" 시나리오 — R11 파킹 로트
- OS 키체인 Claude Code 표준 지원 확인 (unverified-facts 추가 필요)
