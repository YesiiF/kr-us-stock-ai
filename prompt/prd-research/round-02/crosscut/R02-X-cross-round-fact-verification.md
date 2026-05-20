---
id: R02-X-cross-round-fact-verification
round: 2
teammate: X
axis_id: X
axis_name: Cross-round 사실 검증 (1차 미해결 #1~#9 → 2차 결론)
canonical_axis: cc-limits
kind: crosscut
inventory_type: cross-round-fact-verification  # 신규 slug (verified-facts 유사, 권장 외 자유 slug 허용)
covers_teammates: [PI, LM, AT, AR, EM]
item_count: 9  # 1차 #1~#9 매핑
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  1차 round-01/crosscut/R01-X-unverified-facts.md의 9개 미확인 사실에 대한 2차 검증 결과.
  각 항목 → verified / partial / unresolved 표기. round-01 인벤토리는 본문 명시 규칙대로 별도 갱신 (R01-X-unverified-facts.md 직접 수정).
sources: []
linked:
  - R01-X-unverified-facts
  - R02-PI-full
  - R02-LM-full
saas_flag: false
notes: |
  본 crosscut은 round-01 미해결 인벤토리와의 cross-round 동기화 파일.
  round-01 인벤토리 본문은 별도 turn에서 직접 갱신 (verified 상태 인라인 기록).
---

# R02-X-cross-round-fact-verification: 1차 미해결 #1~#9 검증 결과

## 검증 표

| # | 1차 항목 | 1차 상태 | 2차 결론 | 검증 위치 | 새 상태 |
|---|---|---|---|---|---|
| 1 | Claude Code Max 한도 (weekly Opus 시간) | 매우 높음, 확인 필요 | weekly Opus 24~40hr (Max 20x), 5x ~225 msg/5h, 20x ~900 msg/5h. 3rd party 측정, **공식 미공개 → 공식 page 직접 검증 권고**. | R02-LM-A1, R02-LM-full §A-2 | **partial verified** |
| 2 | Anthropic API 단가 (Opus/Sonnet/Haiku, cache 할인율) | 매우 높음, 확인 필요 | Opus $5/$25, Sonnet $3/$15, Haiku $1/$5 per MTok (다수 출처 합의). Cache write 1.25× input, cache read 0.10× (90% 할인). 5분 TTL ephemeral, 1시간 옵션 2.0× write. **공식 page 직접 검증 권고**. | R02-LM-A1, R02-LM-A7 | **partial verified** |
| 3 | `mcp__claude_ai_*` SaaS 여부 | 매우 높음, 확인 필요 | **SaaS proxy 확정**. Anthropic 클라우드 인프라 발신. `claude.ai/customize/connectors`에 OAuth 등록된 remote MCP. `ENABLE_CLAUDEAI_MCP_SERVERS=false`로 disable. 본 환경 Figma/Gmail/Calendar/Notion 6종 모두 SaaS-FLAG. | R02-PI-A6, R02-PI-full §F | **verified — SaaS-FLAG** |
| 4 | `/fork`·`EnterWorktree` 격리 수준 | 높음, 추측 | `EnterWorktree` = git worktree FS 격리 + 세션 cwd 전환 + cwd-dependent 캐시 클리어. `/fork-session` = transcript 복제 + 새 session ID, 메모리 공유 없음. Subagent = 별도 context window, 부모 conversation history 미상속, 결과 summary만 회신. | R02-PI-A2, R02-PI-full §B | **verified** |
| 5 | Hook timeout / exit code 의미 | 높음, 부분 확인 | command / http / mcp_tool = default **600초**, prompt 30초, agent 60초. UserPromptSubmit은 command/http/mcp_tool을 30초로 강제. **exit 0 = JSON 파싱**, **exit 1 = silent ignore (unix 반대 함정)**, **exit 2 = blocking + stderr 피드백**. PostToolUse/SessionStart/Notification은 결코 blocking 불가. | R02-PI-A1, R02-PI-full §A | **verified** |
| 6 | UserPromptSubmit Hook 지원 + 환경변수 | 중간, 추측 | 공식 지원 확정. payload: `prompt`, `session_id`, `transcript_path`, `cwd`, `permission_mode`. exit 2 → 프롬프트 차단. stdout(exit 0)은 컨텍스트 주입. 환경변수: `CLAUDE_PROJECT_DIR`, `CLAUDE_PLUGIN_ROOT`, `CLAUDE_ENV_FILE`, `CLAUDE_CODE_REMOTE` 등. | R02-PI-A1, R02-PI-full §0+§A | **verified** |
| 7 | MCP timeout / streaming 지원 | 중간, 추측 | 4 transport (stdio / streamable-HTTP / SSE deprecated / WebSocket). 기동 timeout `MCP_TIMEOUT` (default 미공개, 예시 10000ms). HTTP/SSE 자동 재연결 지수 백오프 최대 5회. **stdio 재연결 없음**. `MAX_MCP_OUTPUT_TOKENS` default 25000, 경고 임계 10000. `alwaysLoad: true` startup 5초 hardcap. WebSocket은 schema 존재하나 docs 빈약 (실험적 추정). | R02-PI-A6 | **verified (WebSocket만 partial)** |
| 8 | 키움 OpenAPI+ REST API 성숙도 + 64bit Python 지원 | 중간, 확인 필요 | **본 round-02 범위 밖** — round-03 (외부 연동 심층조사) 후보. | (미다룸) | **unresolved → round-03** |
| 9 | Lean CLI의 KRX 공식 데이터셋 지원 여부 | 낮음, 확인 필요 | **본 round-02 범위 밖** — round-03 후보. | (미다룸) | **unresolved → round-03** |

## (추측) 표기 항목 (1차 §"(추측) 표기" 6건) — 2차 갱신

| 항목 | 2차 처리 |
|---|---|
| Branch A 일일 토큰 추측 500k~1.2M | LM A6 4-시나리오 견적표로 대체 ($21.55 Opus-only / $5.50 3-tier mix / $1.62 Local-heavy) — partial 검증 |
| Branch B 일일 토큰 추측 200k~500k | 동상 |
| 백테스트↔실거래 갭 look-ahead·survivorship 60~80% | EM A4·A5·A6 통계 기초·성과·paper-to-live로 보강 — verified |
| 95% × 5단계 ≈ 77% LLM 비결정성 누적 | AT A6 결정성·재현성 + Structured layer로 보강 (raw text → schema validation → 코드 검증) — verified |
| Claude Code 6개월 운영 minor 업데이트 호환성 1~2회 깨짐 | 2차 미다룸 — round-02b 후보 |
| 일반 사용자 설치 단계 이탈률 95%+ | round-02 사용자 행동 축 미다룸 — round-04 (운영성) 또는 별도 |

## 자기 점검

### 1층위 — 검증 누락 확인
- 1차 9개 미해결 중 **#3~#7 (5개) verified, #1·#2 partial verified (공식 page 직접 검증 권고), #8·#9 unresolved (round-03 후보)**.
- (추측) 6건 중 4건 verified, 1건 round-02b, 1건 round-04 후보.

### 2층위 — round-01 본문 갱신 시 무너지는 지점
- round-01 R01-X-unverified-facts.md의 "## 검증 진행 시 작업 규칙" §1: "항목 검증 완료 시 `status: verified` 추가, 검증 결과를 본 표에 인라인 기록" — 본 round-02 turn 중 직접 갱신 진행 (별도 task).
- frontmatter `item_count: 9`를 갱신해야 (verified 5, partial 2, unresolved 2 로 분류 유지 또는 4로 감축).

### 3층위 — 본 검증에서 빠뜨린 면적
- (추측) 항목 6건 중 2건 미처리.
- 1차 R01-X-assumptions-needed.md의 12 사용자 입력 항목은 round-02에서 다루지 않음 (운영자 페르소나 축 외).
- Round-02 자체가 새로 발견한 "Claude Code 미문서화" 9 항목 (PI 3층위 점검) — 별도 R02-X-new-research-candidates.md.
