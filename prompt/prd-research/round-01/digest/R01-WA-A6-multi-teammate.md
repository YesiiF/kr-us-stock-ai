---
id: R01-WA-A6-multi-teammate
round: 1
teammate: WA
axis_id: A6
axis_name: 멀티 Teammate 실행 (컨텍스트 격리·결과 통합)
canonical_axis: multi-teammate
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.6", "Branch B §2-B.6"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  Sub-agent 컨텍스트 격리, 결과 통합 메커니즘, 동일 SOT 동시 쓰기 방지, /fork 활용.
  주식 도메인 적용 예시 (시장별 동시 분석, bull/bear/quant 다중 의견).
sources: []
linked:
  - R01-WA-full
  - R01-WA-A3-sot-persistence
choices_count: 3
tradeoffs:
  - "격리(자체 컨텍스트) vs 데이터 전달 효율(텍스트만)"
  - "JSON 강제 vs LLM 비결정성 (파싱 실패율)"
  - "병렬 의견 다양성 vs 종합 부담"
saas_flag: false
notes: |
  "/fork", `EnterWorktree`/`ExitWorktree`, `TaskStop`은 본 환경 deferred tools로 존재.
  정확한 사양 unverified-facts #4.
---

# 멀티 Teammate 실행 (WA × A6)

"Teammate" = 동시 실행되는 sub-agent 또는 별도 Claude Code 인스턴스.

## 컨텍스트 격리

- Sub-agent는 자체 컨텍스트 윈도우 (공식 문서).
- 호출자에게 텍스트 결과만 반환 → 격리 효과 있음.
- `/fork` 명령은 현재 세션 컨텍스트를 복제해 별도 분기 생성 (확인 필요 — 버전별 차이).
  - 시나리오 분석("FOMC 25bp 인하 시 vs 동결 시")에 유용.
- 본 환경에 deferred tools `EnterWorktree`/`ExitWorktree` 존재 → fork 의미가 git worktree로 진화했을 가능성 (추측).

## 결과 통합

- Sub-agent 결과는 자연어 텍스트로만 돌아옴.
- 구조화 결과 받으려면 sub-agent에게 "JSON으로만 출력" 강제 명령 필요.
- LLM 비결정성 → 100% 신뢰 어려움. 호출자에서 JSON 파싱 실패 처리 필수 (A-P2 파킹 로트).

## 동일 SOT 충돌 방지 (핵심)

> **읽기는 병렬, 쓰기는 직렬화** (오케스트레이터가 단독으로 commit)

추가 정책:
- Lock file (`state/.lock`) + PID 기록
- 모든 쓰기는 임시 파일 → rename (아토믹)
- Git commit hash를 SOT 헤더에 기록 → stale write 감지

(상세는 R01-WA-A3-sot-persistence 참조)

## 주식 도메인 적용 예시

### 시장별 동시 분석
- `kr-researcher` + `us-researcher` 병렬 실행
- 각자 자기 시장 시계열만 조회
- 오케스트레이터가 통합 포트폴리오 리스크 계산

### 의견 다양성 (4계층 품질 게이트 확장)
- 같은 종목을 `bull-analyst`, `bear-analyst`, `quant-analyst` 세 sub-agent에 동시 분석
- reviewer agent가 통합
- 부모 프로젝트 `.claude/agents/reviewer.md` 패턴과 자연 결합

## Branch B 추가 — MCP 서버를 통한 단일 진실의 소스

- 모든 sub-agent가 "주문 상태"를 알고 싶을 때 → MCP 도구 `get_orders()` 호출 → SQLite 단일 소스 조회.
- 격리되어 있어도 일관된 결과.
- 동시 쓰기 충돌은 SQLite 트랜잭션이 해결.

### MCP 서버 후보 (2026-05 기준 — 일부 추측·확인 필요)
- (추측) alpaca-mcp — Alpaca REST 래퍼 (커뮤니티 비공식 다수)
- (추측) ibkr-mcp / ib-async-mcp — IBKR TWS Gateway 래퍼
- KIS·LS 공식 MCP는 알려진 바 없음 → 자체 구현 필요
- `mcp__claude_ai_*` 도구군 → 트레이딩 핵심 경로 금지 [SaaS-FLAG]
- `mcp__claude_ai_Notion__*` → 저널 **사본** 동기화에만 허용

### 자체 MCP 서버 구축
- Python `mcp` SDK로 KIS/LS/Alpaca 래퍼를 stdio MCP 서버로 작성 → 로컬에서만 동작
- 강점: 인증·캐시·폴백 한 곳 집중. 다른 LLM 클라이언트와 재사용.
- 약점: 유지보수 부담. 브로커 API 변경 시 즉시 수정.

## PRD 작성 시 결정 포인트

- Sub-agent 트리 설계 (screener / researcher / risk / trader / journalist + reviewer)
- 다중 의견(bull/bear/quant) 패턴 도입 여부
- /fork 격리 수준 사전 검증 (unverified-facts #4)
- MCP 서버 자체 구축 시 우선순위 (KIS 먼저? Alpaca 먼저?)
- `mcp__claude_ai_*` SaaS-FLAG 적용 범위 (unverified-facts #3)
