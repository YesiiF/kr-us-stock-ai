---
id: R01-WA-A7-cc-limits
round: 1
teammate: WA
axis_id: A7
axis_name: Claude Code 실제 한계 표
canonical_axis: cc-limits
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["§3"]
created_at: 2026-05-17
status: final
confidence: low  # 다수 항목이 (추측)/(확인 필요)
source_question: |
  Claude Code의 2026-05 기준 실제 한계 20항목. 항목·알려진 한도·출처·확신도 4열 표.
  (추측)/(확인 필요) 적극 표기. PRD 작성 전 사실 확인 패스 권장.
sources:
  - Anthropic 공식 문서(시점별)
  - 본 환경 시스템 메시지 메타
  - 커뮤니티 보고
linked:
  - R01-WA-full
  - R01-X-unverified-facts
choices_count: 0  # 한계 인벤토리
tradeoffs:
  - "단정 가능 vs 시점 의존 (모델 버전별 차이)"
saas_flag: false
notes: |
  본 표는 PRD 작성 전 사실 확인 1패스의 1순위 대상. unverified-facts와 강하게 연결.
---

# Claude Code 실제 한계 표 (WA × A7)

본 표는 2026-05-17 기준 알려진 사실 + 본 조사가 직접 검증하지 못한 항목을 함께 표시. **상당수 항목이 모델 버전·CLI 버전에 따라 달라지므로 (추측)/(확인 필요) 적극 사용**.

| # | 항목 | 알려진 한도 | 출처 | 확신도 |
|---|---|---|---|---|
| 1 | Context window | Claude Opus 4.7 1M 명시. 실효 토큰은 입력+사고+출력 합산이므로 800k 내외(추측)에서 압축 발생 가능 | 시스템 메시지 메타 | 중 |
| 2 | 단일 응답 출력 토큰 | 모델별 상이. Claude 4.x 일반적으로 8k~16k(확인 필요) | Anthropic 공식 문서 | 저 |
| 3 | 동시 Sub-agent 수 | 공식 상한 없음. 실무 4~10 병렬 보고됨(추측) | 커뮤니티 | 저 |
| 4 | Sub-agent 토큰 소비 | 각 sub-agent 독립 컨텍스트 → 동시 N개 = 비용 N배 | 일반론 | 중 |
| 5 | Hooks 이벤트 종류 | SessionStart, SessionEnd, Stop, PreCompact, PreToolUse, PostToolUse, UserPromptSubmit(일부 버전), Notification(일부) | 공식 문서 | 중 |
| 6 | Hooks exit code 의미 | 0=정상, 2=차단(stderr가 LLM에 전달), 기타=경고(확인 필요) | 공식 문서 | 중 |
| 7 | Hook 스크립트 timeout | 기본 60초(추측). 변경 가능성 확인 필요 | 커뮤니티 | 저 |
| 8 | `/fork` 동작 | 세션 컨텍스트 복제. 메모리 공유·버전 차이 확인 필요. 본 환경 `EnterWorktree`/`ExitWorktree` deferred tool 존재 → git worktree로 진화 가능성 | 시스템 메시지 | 저 |
| 9 | Skill 트리거 | description 매칭 기반 자동 호출. 동시 호출 단일(확인 필요) | 시스템 메시지 | 중 |
| 10 | MCP 서버 통신 | stdio + JSON-RPC 표준. SSE/HTTP 변형. 로컬 stdio 가장 보편 | MCP 사양 | 고 |
| 11 | MCP 도구 호출 timeout | 기본값 불명(확인 필요) | - | 저 |
| 12 | 무거운 데이터 인메모리 한계 | LLM 컨텍스트에 시계열 직접 = 토큰 폭증. 일봉 1년 × 100종목 = 25k 행 → 그대로 텍스트화 시 수십만 토큰 → 불가능에 가까움. 요약·집계 후 전달 필수 | 토큰 산정 | 고 |
| 13 | 동시 파일 쓰기 안전성 | 내장 락 없음. 사용자 측 보장 필요 | - | 중 |
| 14 | Hook 환경 변수 | OS env + 주입 변수($CLAUDE_PROJECT_DIR 등). 정확한 목록 버전별 차이(확인 필요) | 공식 문서 | 중 |
| 15 | 슬래시 커맨드 인자 파싱 | `$ARGUMENTS` 단순 치환. 복잡한 파서 없음 | 공식 문서 | 고 |
| 16 | EnterWorktree/ExitWorktree | 본 환경 deferred tool. git worktree 격리 작업 공간 추정(추측) | 시스템 메시지 | 저 |
| 17 | TaskStop | 본 환경 deferred tool. 백그라운드 작업 중단용 추정(추측) | 시스템 메시지 | 저 |
| 18 | Monitor | 백그라운드 프로세스 stdout 스트리밍 | 본 환경 | 고 |
| 19 | WebFetch/WebSearch | 외부 fetch 가능. 잦은 호출 시 비용·rate limit 우려(확인 필요) | 본 환경 | 중 |
| 20 | 비결정성 | 동일 프롬프트·모델이라도 출력 변동. **금융 의사결정 결정성은 LLM에 의지 금지** | 일반론 | 고 |

## 한계로부터 도출되는 설계 원칙 (제안 — 단정 아님)

- 컨텍스트는 "요약 후 주입", 원본 시계열은 외부 파일·DB에
- 결정성 필요 단계는 Hook + 외부 스크립트로 (LLM 분기 금지)
- 모든 외부 호출은 캐시 + 폴백 + idempotency key
- 버전별 차이 큰 기능(/fork, UserPromptSubmit, MCP timeout)은 CI에서 매주 self-check

## PRD 작성 시 결정 포인트

- 본 표의 (확인 필요) 항목 중 #1·#5·#6·#8·#11·#16은 PRD 진입 전 검증 우선순위 (R01-X-unverified-facts 참조)
- 결정성·비결정성 경계 정책 (#20에서 도출): "결정적=Python/Hook, 정성=LLM"
- 무거운 데이터 처리는 무조건 P1 사전 정제(Python) — SS §1.1과 합치
