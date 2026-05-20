---
id: R02-PI-A1-hooks
round: 2
teammate: PI
axis_id: A1
axis_name: Hooks 시스템 (29종 카탈로그, exit code 의미, 정책 강제 한계)
canonical_axis: hooks-mapping
kind: digest
created_at: 2026-05-17
source_question: |
  Claude Code Hooks 시스템 전체 사양 — 이벤트 카탈로그·exit code·timeout·blocking 가능성·환경변수·우선순위.
  1차 미해결 #5 (Hook timeout/exit code) 검증.
sources:
  - https://code.claude.com/docs/en/hooks
  - https://code.claude.com/docs/en/hooks-guide
  - https://code.claude.com/docs/en/permissions
linked:
  - R01-WA-A5-hooks-mapping
  - R02-PI-full
extracted_from: R02-PI-full
extracts_sections:
  - "§0 사전 결론 — 미해결 #5"
  - "§A Hooks 시스템"
tradeoffs:
  - "Branch 1.1 max-util(29 이벤트 활용) vs Branch 1.2 limit-aware(model 결정 변경 불가)"
  - "exit 0 (JSON 파싱) vs exit 1 (silent ignore, unix 반대) vs exit 2 (blocking + stderr 피드백)"
choices_count: 5  # command / http / mcp_tool / prompt / agent 타입
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  1차 #5 검증 완료. exit 1이 unix convention과 정반대로 silent ignore라는 함정 식별.
  PreToolUse hook의 permissionDecision: "allow"는 deny rule을 우회 못함 (deny가 절대 우선).
---

# R02-PI-A1: Hooks 시스템

## 6-field 정리

**작동 원리**
Claude Code lifecycle 이벤트에서 외부 shell command / HTTP endpoint / MCP tool / prompt(LLM) / agent(LLM)를 실행. JSON payload를 stdin으로 전달, stdout/exit code로 결정 회신. exit 0 + JSON output = 표준 결정 채널, exit 2 + stderr = blocking 채널.

**전제 조건**
- `~/.claude/settings.json` 또는 `.claude/settings.json`에 `hooks` 블록 등록
- `command` 타입은 로컬 실행 파일
- `http` 타입은 `allowedHttpHookUrls` 화이트리스트 매칭 필수
- 자동 주입 환경변수: `CLAUDE_PROJECT_DIR`, `CLAUDE_PLUGIN_ROOT`, `CLAUDE_ENV_FILE`, `CLAUDE_CODE_REMOTE`

**Timeout default**
- command / http / mcp_tool: **600초**
- prompt: 30초
- agent: 60초
- UserPromptSubmit은 command/http/mcp_tool을 **30초로 강제 하향**

**Exit code 의미 (1차 #5 결론)**
- exit **0** = JSON 파싱 (표준 결정)
- exit **1** = non-blocking 에러 (silent ignore — unix convention과 정반대 함정)
- exit **2** = blocking 에러 (stderr가 Claude에 피드백)

**29종 이벤트 카탈로그 (1차 인식보다 광범)**
SessionStart / SessionEnd / PreToolUse / PostToolUse / **PostToolUseFailure** / Stop / **StopFailure** / PreCompact / UserPromptSubmit / **UserPromptExpansion** / Notification / **TeammateIdle** / **TaskCreated** / **TaskCompleted** / **WorktreeCreate** / **WorktreeRemove** / **InstructionsLoaded** / **ConfigChange** / **CwdChanged** / **FileChanged** / **PostToolBatch** / **Elicitation** / **ElicitationResult** + 기타.

**트레이드오프**
- Branch 1.1 (Max-Util): 29개 이벤트 모두 활용 시 turn-단위 quality gate(PostToolUse), prompt 검증(UserPromptSubmit), 자동 컨텍스트 주입(SessionStart additionalContext), 외부 트레이딩 게이트(Stop/PostToolBatch + risk-check + exit 2) deterministic 제어. 자동매매 핵심 4종: **PostToolUse + Stop + PreCompact + UserPromptSubmit**.
- Branch 1.2 (Limit-Aware): Hook은 turn-level이며 model 의사결정 자체는 변경 못함. **PreToolUse exit 2는 단일 tool call만 차단** — 멀티 tool batch 중 일부만 차단되면 model이 우회 시도. 정책 강제용은 반드시 exit 2.

**한계**
- exit code 1을 정책 위반에 사용하면 silent ignore (transcript에 hook error 표시만, 동작 진행)
- `PostToolUse` / `SessionStart` / `Notification`은 **결코 blocking 불가** (이미 발생한 사건)
- HTTP hook은 `allowedHttpHookUrls` glob 매칭 + `httpHookAllowedEnvVars` 화이트리스트 필수
- Plugin hook은 `hooks` / `mcpServers` / `permissionMode` frontmatter 무시 (보안 격리)
- `PostToolUseFailure`는 별도 이벤트 — `PostToolUse`만 등록하면 실패 케이스 놓침

**반증/실패 사례**
공식 docs: "Hook decisions do not bypass permission rules. Deny... evaluated regardless of what a PreToolUse hook returns." → PreToolUse hook의 `hookSpecificOutput.permissionDecision: "allow"`는 deny rule 우회 불가. Hook으로 "허용 권한 자체"를 만들 수 없음, "거부"만 추가 가능.

**로컬 실행 태그**
[LOCAL-OK] (command 타입 완전 로컬) / [LOCAL-PARTIAL] (http 타입은 외부 endpoint)

## PRD 함의

- 정책 강제는 항상 exit 2. exit 1 사용은 silent ignore 함정.
- 자동매매 시스템 핵심 4 hook: PostToolUse(품질 게이트) + Stop(risk-check) + PreCompact(상태 dump) + UserPromptSubmit(prompt 검증).
- Hook은 turn-level boundary이지 model 내부 의사결정 강제는 불가 → 정량 hard rule은 코드 layer.

## Sources

- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/hooks-guide
- https://code.claude.com/docs/en/permissions
