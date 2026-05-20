---
id: R01-WA-A3-sot-persistence
round: 1
teammate: WA
axis_id: A3
axis_name: SOT·상태 저장 방식
canonical_axis: data-persistence-sot
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.3", "Branch B §2-B.3"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  단일 SOT vs 분산 메모리. 포맷(YAML·JSON·Markdown·SQLite·Parquet) 선택지·트레이드오프.
  동시성·아토믹 쓰기·롤백·LLM↔DB 인터페이스.
sources: []
linked:
  - R01-WA-full
  - R01-OA-A4-component-mapping
  - R01-SS-A4-observability
choices_count: 4
tradeoffs:
  - "가독성 vs 트랜잭션 (YAML vs SQLite)"
  - "단일 진실 vs 격리 부담 (단일 SOT vs 분산 메모리)"
  - "LLM 친화 vs 동시성 (Markdown vs SQLite)"
saas_flag: false
notes: |
  본 보고서가 "SOT 동시성 = 1순위 균열" 라고 지목. 금융 도메인에서 holdings·orders
  진실 흔들림은 치명. PRD §5 1순위 결정.
---

# SOT·상태 저장 방식 (WA × A3)

## 단일 SOT vs 분산 메모리 — 결론: 단일

### 단일 SOT
- 후보 포맷:
  - **YAML**: 가독성 최고, 주석 가능
  - **JSON**: 파싱 쉬움, 주석 없음
  - **Markdown**: LLM 친화적, 구조 약함
  - **SQLite**: 트랜잭션, 사람이 읽기 어려움
- 주식 도메인 권장 (제안): **YAML + 시계열은 Parquet/CSV로 분리**
  - 의사결정 상태(phase, holdings, risk_budget) → YAML
  - 무거운 시계열 → 외부 파일 참조

### 분산 메모리 (sub-agent 자체 memory 파일)
- **강점**: 충돌 가능성 감소, sub-agent 단위 디버깅 용이.
- **약점**: 전역 일관성을 누가 보장? "포지션 1개"의 진실이 여러 메모리에 다르게 기록되면? **금융 도메인에서 holdings 진실은 단일** → 분산 부적합.

## 동시성 정책 (핵심)

- 여러 sub-agent가 동시에 SOT 쓰면 race condition.
- Claude Code 내장 락 메커니즘 **없음** (확인 필요).
- 해소 옵션:
  - Windows: `msvcrt.locking` 또는 `portalocker` (A-P3 파킹 로트)
  - PreToolUse Hook에서 advisory lock 시도
  - **읽기는 병렬, 쓰기는 직렬화** (오케스트레이터가 단독으로 commit)

## 아토믹 쓰기

- Python·PowerShell 모두 "임시 파일 쓰기 → rename" 패턴으로 아토믹 가능.
- Hook 스크립트에 이 패턴 강제 권장.
- Claude Code의 `Edit` 도구는 아토믹성 명시 X (확인 필요). 중요 SOT는 별도 스크립트로 쓰는 게 안전.

## 롤백

- 매 단계 SOT 변경 직후 git commit 자동화 → `git reflog`로 의사결정 이력 복구 가능.
- 본 환경 안전 Hook(시크릿 필터·위험 명령 차단)과 충돌 없음.

## Branch B 추가 — SQLite + Parquet 권장 조합

| 매체 | 용도 | 이유 |
|---|---|---|
| **SQLite (WAL 모드)** | 의사결정 상태·주문·체결 | 트랜잭션·동시성·SQL 집계, 표준 라이브러리(`sqlite3`) |
| **Parquet** | 시계열(분봉·일봉) | 압축률·읽기 속도 |
| **YAML/Markdown** | LLM이 직접 읽을 요약 | Branch A의 SOT 유지 |

### LLM ↔ DB 인터페이스
- LLM이 SQL 직접 작성 = 위험 (스키마 변경 시 깨짐).
- **저장 프로시저 격의 슬래시 커맨드 또는 MCP 도구** 두고 LLM은 그것만 호출.
- 예: `/holdings-current`, `/orders-pending`, `/pnl-today` (read-only).

### Branch B 롤백
- SQLite: 트랜잭션 롤백 내장.
- Parquet: immutable append-only (`partition_date=YYYYMMDD/`) → 잘못된 파티션 삭제로 롤백.

## 본 보고서가 지목한 가장 큰 균열 지점

> "SOT 동시성: 멀티 sub-agent가 가벼운 워크플로우에서는 무사하나, 시장이 빠르게 움직이는
> 날(예: FOMC 직후)에 동시 쓰기 충돌이 발생하면 holdings·orders의 진실이 흔들린다.
> **금융 도메인에서 가장 치명적**. → 락·트랜잭션 설계가 PRD의 1순위."
> — WA §5 2층위 #1

## PRD 작성 시 결정 포인트

- 3-매체 분리(SQLite + Parquet + YAML) 채택 여부 — SE §4 공통 요구사항 #1과 합치.
- WAL 모드 + 단일 writer 원칙 명시.
- 모든 의사결정 기록 스키마(trace_id 포함) — SS §1.4 decision log 스키마와 동기화.
- A-P3 파일 락 라이브러리 선택 사전 검증.
