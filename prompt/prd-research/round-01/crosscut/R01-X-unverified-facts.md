---
id: R01-X-unverified-facts
round: 1
teammate: X
axis_id: X
axis_name: 미확인 사실 / 추측 인벤토리 (round-02 cross-update 반영)
canonical_axis: cc-limits
kind: crosscut
inventory_type: unverified-fact
covers_teammates: [WA, SE, OA, SS]
item_count: 4  # 2026-05-17 round-02 cross-update: 9 → 4 (5 verified, 2 partial verified는 잔여, 2 round-03 후보)
created_at: 2026-05-17
last_updated_at: 2026-05-17
last_updated_by: round-02 cross-update
status: final
confidence: high  # 인벤토리 자체는 정확
source_question: |
  4 teammate가 (추측)/(확인 필요)로 표기한 사실 중 PRD 결정에 중요한 항목을
  우선순위순으로 정리. PRD 진입 전 검증 우선순위 결정에 사용.
sources: []
linked:
  - R01-X-assumptions-needed
  - R01-WA-A7-cc-limits
  - R02-X-cross-round-fact-verification  # round-02 검증 결과 통합 위치
saas_flag: false
notes: |
  본 표는 "어느 항목을 검증하면 어느 PRD 결정이 흔들리는가"를 명시한다. 신규 round에서
  fact 한 줄을 검증할 때마다 본 표에서 항목 제거 + frontmatter item_count 갱신.

  2026-05-17 round-02 cross-update:
  - #3·#4·#5·#6·#7 verified (R02-PI-full, R02-PI-A1~A8 digest).
  - #1·#2 partial verified (다수 출처 합의, 공식 page 직접 검증 권고) — R02-LM-A1, R02-LM-A7.
  - #8·#9 round-03 (외부 연동) 후보로 이전.
  - 잔여 = #1, #2 (공식 검증 권고) + #8, #9 (round-03) = 4 항목.
---

# 미확인 사실 / 추측 인벤토리

PRD 진입 전 또는 작성 중에 검증 필요한 사실. 각 항목은 검증 시 PRD 어느 결정을 잠그는지 명시.

| # | 항목 | 출처 보고서·섹션 | 영향 받는 PRD 결정 | 검증 우선순위 | 검증 방법 | **상태 (2026-05-17 cross-update)** |
|---|---|---|---|---|---|---|
| 1 | Claude Code Max 한도 (2026-05 weekly/Opus 시간, sliding window 정확값) | SS §3, WA §3 #2 | Branch A vs B 선택, 비용 모델, sub-agent 병렬 수 | **매우 높음** | anthropic.com 가격·한도 페이지 | **partial verified** — Max 20x weekly Opus 24~40hr 추정 (R02-LM-A1, 3rd party 측정). **공식 page 직접 검증 권고**. |
| 2 | Anthropic API 단가 (Opus/Sonnet/Haiku 입출력, cache 할인율) | SS §3 | 정액 vs 종량 결정, 3-tier 모델 라우팅 비용 함수 | **매우 높음** | anthropic.com API 가격 페이지 | **partial verified** — Opus $5/$25, Sonnet $3/$15, Haiku $1/$5 per MTok 다수 출처 합의 (R02-LM-A1). cache 5분 TTL = read 0.10× (90% 할인) (R02-LM-A7). **공식 page 직접 검증 권고**. |
| 3 | `mcp__claude_ai_*` 도구군이 로컬 stdio MCP인지 SaaS proxy인지 | WA §5 1층위 | SaaS-FLAG 적용 범위 확정, 보조 용도 허용 한계 | **매우 높음** | MCP 서버 통신 캡처 또는 공식 문서 | **✅ verified (SaaS-FLAG)** — Anthropic 클라우드 인프라 발신. `claude.ai/customize/connectors` OAuth 등록. `ENABLE_CLAUDEAI_MCP_SERVERS=false`로 disable. 본 환경 Figma/Gmail/Calendar/Notion/Drive 6종 모두 SaaS-FLAG (R02-PI-A6). |
| 4 | `/fork`·`EnterWorktree`/`ExitWorktree`의 정확한 동작 사양 (격리 수준·메모리 공유) | WA §3 #8, #16 | 시나리오 분기 설계, 멀티 페르소나 토론 패턴 가능 여부 | 높음 | 본 환경에서 직접 실행 테스트 | **✅ verified** — `EnterWorktree`=git worktree FS 격리 + cwd 전환 + cwd-dependent 캐시 클리어. `/fork-session`=transcript 복제 + 새 session ID, 메모리 공유 없음. Subagent=별도 context window, 부모 history 미상속 (R02-PI-A2). |
| 5 | Hook timeout 기본값·변경 가능성·exit code 정확한 의미 | WA §3 #6, #7 | 안전 게이트 설계, 장기 실행 Hook 패턴 | 높음 | Claude Code 공식 문서 + 실제 실행 | **✅ verified** — command/http/mcp_tool default **600초**, prompt 30초, agent 60초. UserPromptSubmit은 30초로 강제 하향. **exit 0=JSON 파싱, exit 1=silent ignore (unix 반대 함정), exit 2=blocking + stderr 피드백** (R02-PI-A1). |
| 6 | UserPromptSubmit Hook 지원 여부, 환경 변수 목록 | WA §3 #5, #14 | 자동 트리거 설계 (예: 자연어 종목 코드 자동 시세 첨부) | 중간 | 본 환경에서 직접 등록 테스트 | **✅ verified** — 공식 지원. payload: prompt/session_id/transcript_path/cwd/permission_mode. 환경변수: CLAUDE_PROJECT_DIR / CLAUDE_PLUGIN_ROOT / CLAUDE_ENV_FILE / CLAUDE_CODE_REMOTE 등 (R02-PI-A1). |
| 7 | MCP timeout 기본값, WebSocket/SSE streaming 지원 여부 | WA §3 #11, SE §B-P1 | 실시간 모니터링 (Finnhub WS · KIS 실시간) 가능성 | 중간 | MCP 사양·각 서버 구현 확인 | **✅ verified** — 4 transport (stdio / streamable-HTTP / SSE deprecated / WebSocket). HTTP/SSE 자동 재연결 5회, **stdio 재연결 없음**. `MAX_MCP_OUTPUT_TOKENS` default 25000, `alwaysLoad: true` startup 5초 hardcap. WebSocket은 schema 존재하나 docs 빈약 (실험적 추정) (R02-PI-A6). |
| 8 | 키움 OpenAPI+ REST API 성숙도 (2026-05 기준), 64bit Python 지원 | OA §1.3 Stage 2 | 한국 브로커 선택지 폭, 신규 사용자 친화도 | 중간 | 키움 개발자센터 확인 | **unresolved → round-03 (외부 연동) 후보**. |
| 9 | Lean CLI의 KRX 공식 데이터셋 지원 여부 | SE §1-C | 백테스트 엔진 후보 평가, 한국 시장 백테스트 품질 | 낮음 | QuantConnect Datasets 카탈로그 | **unresolved → round-03 후보**. |

## 검증 진행 시 작업 규칙

1. 항목 검증 완료 시 `status: verified` 추가, 검증 결과를 본 표에 인라인 기록.
2. 검증 결과가 보고서의 결론을 뒤집으면 해당 raw 파일의 `confidence` 필드 갱신.
3. 일정 round에서 통합 검증 시, 본 파일을 `RXX-X-verified-facts.md`로 evolve.

## (추측) 표기 항목 (미확인보다는 약한 신호)

- Branch A 일일 토큰 추측 500k~1.2M (SS §1.1)
- Branch B 일일 토큰 추측 200k~500k (SS §2.1)
- 백테스트↔실거래 갭의 60~80%가 look-ahead·survivorship·체결가 오류 (OA §1.5 T2)
- 95% × 5단계 ≈ 77% LLM 비결정성 누적 (WA §5 2층위)
- Claude Code 6개월 운영 시 minor 업데이트 1~2회 호환성 깨짐 (SS §1.6)
- 일반 사용자 설치 단계 이탈률 95%+ (OA §2.3 Stage 1)

## 변경 이력

- 2026-05-17: 초기 작성 (9개 미확인 + 6개 추측).
- 2026-05-17: round-02 cross-update — #3~#7 verified, #1·#2 partial verified, #8·#9 round-03 후보. item_count 9→4. 상세 통합: `R02-X-cross-round-fact-verification.md`.
