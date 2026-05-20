---
id: R02-PI-full
round: 2
teammate: PI
axis_id: full
axis_name: Platform-Internals (Claude Code 자체 사양·한계·미문서화 동작 — 전체)
canonical_axis: cc-limits
kind: raw
created_at: 2026-05-17
source_question: |
  Claude Code 플랫폼의 실제 작동 사양·한계·문서화되지 않은 동작 심층조사.
  1차 미해결 #3 (`mcp__claude_ai_*` SaaS 여부) / #4 (`/fork`·Worktree 격리) / #5 (Hook timeout/exit code) /
  #6 (UserPromptSubmit 지원·환경 변수) / #7 (MCP timeout/streaming) 직접 검증.
  파킹 로트 T1·T2·T4·T5·T9 추가.
  Branch 1.1 Maximum Utilization vs Branch 1.2 Limitation-Aware 동시 실행.
  각 항목 6-field (작동 원리 / 전제 조건 / 트레이드오프 / 한계 / 반증 / 로컬 실행 태그) + 3+ 근거.
sources:
  - https://code.claude.com/docs/en/hooks
  - https://code.claude.com/docs/en/hooks-guide
  - https://code.claude.com/docs/en/permissions
  - https://code.claude.com/docs/en/sub-agents
  - https://code.claude.com/docs/en/agent-teams
  - https://code.claude.com/docs/en/memory
  - https://code.claude.com/docs/en/context-window
  - https://code.claude.com/docs/en/settings
  - https://code.claude.com/docs/en/skills
  - https://code.claude.com/docs/en/mcp
  - https://code.claude.com/docs/en/how-claude-code-works
  - https://code.claude.com/docs/en/sandboxing
  - https://sunpeak.ai/blogs/what-are-claude-connectors/
  - https://www.morphllm.com/claude-code-auto-compact
  - https://github.com/anthropics/claude-code/issues/34202
linked:
  - R01-WA-A5-hooks-mapping
  - R01-WA-A4-claudemd-hierarchy
  - R01-WA-A6-multi-teammate
  - R01-WA-A7-cc-limits
  - R01-X-unverified-facts
  - R01-X-parking-lot-merged
status: final
confidence: high
unresolved:
  - 1차 #1 (Max 한도 공식 수치) — LM teammate 담당
  - 1차 #2 (API 단가 공식 수치) — LM teammate 담당
saas_flag: true
raw_full: true
agent_id: a5abdba91da1ee9fc
agent_duration_ms: 392292
agent_output_tokens: 146951
notes: |
  raw verbatim. agent의 메타 발언("I now have enough authoritative material..." 등)도 보존.
  본 raw는 axis별로 R02-PI-A1~A8 8개 digest로 분리됨.
---

I now have enough authoritative material. Let me compose the deep-dive.

---

# Round-02 T1: Platform-Internals 심층조사 결과

## 0. 사전 결론 요약 (anchor ② 적용)

| 미확인 사실 | 1차 조사 상태 | 2차 결론 |
|---|---|---|
| #3 `mcp__claude_ai_*`의 정체 | 확인 필요 | **SaaS proxy 확정** — Anthropic 클라우드 인프라를 경유. `claude.ai/customize/connectors`에서 추가된 remote MCP. `ENABLE_CLAUDEAI_MCP_SERVERS=false`로 비활성화 가능. **SaaS-FLAG** |
| #4 `/fork`·`EnterWorktree` 격리 | 추측 | `EnterWorktree`는 git worktree 기반 파일시스템 격리 + 세션 상태 reset (cwd-dependent 캐시 클리어). `/fork`(=`--fork-session`)는 transcript 복제 (session ID 신규 발급), 컨텍스트 메모리는 부모와 별개. Subagent는 별도 context window, **부모 conversation history 미상속**, 결과 summary만 반환. |
| #5 Hook timeout/exit code | 부분 확인 | command/http/mcp_tool **default 600초**, prompt 30초, agent 60초. `UserPromptSubmit`은 command/http/mcp_tool을 30초로 강제 하향. **exit 0 = JSON 파싱, exit 1 = non-blocking 에러, exit 2 = blocking 에러 (stderr가 Claude에 피드백)**. 이벤트별 blocking 가능 여부 표 확보. |
| #6 UserPromptSubmit Hook | 추측 | **공식 지원 확정**. payload: `prompt`, `session_id`, `transcript_path`, `cwd`, `permission_mode`. exit 2 → 프롬프트 차단/삭제. stdout(exit 0)은 **컨텍스트에 주입됨** (SessionStart, UserPromptExpansion 동일). |
| #7 MCP timeout / streaming | 추측 | **stdio / streamable-HTTP / SSE(deprecated) / WebSocket** 4종. 기동 timeout: `MCP_TIMEOUT` 환경변수 (default 미공개, 예시 `MCP_TIMEOUT=10000`). HTTP/SSE는 **자동 재연결 (지수 백오프, 최대 5회)**. stdio는 재연결 없음. `MAX_MCP_OUTPUT_TOKENS` default **25,000**, 경고 임계 10,000. `alwaysLoad: true`는 startup connect timeout **5초 hardcap**. |

추가 발견 (1차 미식별):
- **Hooks 카탈로그가 29종**으로 1차 인식보다 훨씬 광범. `PostToolUseFailure`, `StopFailure`, `TeammateIdle`, `TaskCreated/Completed`, `WorktreeCreate/Remove`, `InstructionsLoaded`, `ConfigChange`, `CwdChanged`, `FileChanged`, `PostToolBatch`, `Elicitation`, `ElicitationResult`, `UserPromptExpansion` 등.
- **Agent teams은 experimental** (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` 필요), v2.1.32+. Subagent와는 통신 모델이 다름.
- **Auto-compaction은 hardcoded ~150K tokens (200K 윈도우의 75%)**. 1M 컨텍스트에서는 15%만 사용해도 발화 — GitHub Issue #34202.
- **MicroCompact**는 LLM 미경유 inline 정리 (redundant tool output 제거), turn마다 warning threshold 초과 시 자동 실행.

---

## A. Hooks 시스템

- **작동 원리**: Claude Code lifecycle 이벤트에서 외부 shell command / HTTP endpoint / MCP tool / prompt(LLM) / agent(LLM)를 실행. JSON payload를 stdin으로 전달, stdout/exit code로 결정을 회신. exit 0 + JSON output이 표준 결정 채널, exit 2 + stderr가 blocking 채널.
- **전제 조건**: `~/.claude/settings.json` 또는 `.claude/settings.json`에 `hooks` 블록 등록. `command` 타입은 로컬 실행 파일 필요. `http` 타입은 `allowedHttpHookUrls` 화이트리스트 매칭 필수. `CLAUDE_PROJECT_DIR`·`CLAUDE_PLUGIN_ROOT` 등 환경변수가 자동 주입됨.
- **트레이드오프**:
  - Branch 1.1 (max util): 29개 이벤트 모두 활용 시 turn 단위 quality gate (PostToolUse), prompt 검증 (UserPromptSubmit), 자동 컨텍스트 주입 (SessionStart `additionalContext`), 외부 트레이딩 게이트 (Stop/PostToolBatch에서 risk-check 후 exit 2)까지 deterministic 제어 가능. 로컬 PC 자동매매 시스템에는 **PostToolUse + Stop + PreCompact + UserPromptSubmit이 핵심 4종**.
  - Branch 1.2 (limitation): Hook은 turn-level이며 model의 의사결정 자체는 변경 못함. **PreToolUse exit 2는 단일 tool call만 차단** — 멀티 tool batch 중 일부만 차단되면 model이 우회 시도. 또한 exit 1은 non-blocking이라 unix convention과 정반대인 함정. 정책 강제용은 반드시 exit 2.
- **한계**:
  - exit code 1을 정책 위반에 사용하면 silent ignore 됨 (transcript에 hook error 표시만, 동작 진행).
  - `PostToolUse`·`SessionStart`·`Notification` 등은 **결코 blocking 불가** (이미 발생한 사건).
  - HTTP hook은 `allowedHttpHookUrls` glob 매칭 필수 — 환경변수도 `httpHookAllowedEnvVars`로 화이트리스트 필요.
  - Plugin hook은 `hooks` / `mcpServers` / `permissionMode` frontmatter 무시 (보안 격리).
  - `PostToolUseFailure`는 별도 이벤트 — `PostToolUse`만 등록하면 실패 케이스 놓침.
- **반증/실패 사례**: GitHub 이슈에 따르면 PreToolUse hook의 `hookSpecificOutput.permissionDecision: "allow"`는 deny 룰을 우회하지 못함 (deny rule이 hook decision보다 우선). 즉 hook으로 "허용 권한 자체"를 만들 수는 없음, "거부"만 추가 가능.
- **로컬 실행 태그**: **[LOCAL-OK]** — command 타입은 완전 로컬. http 타입만 외부 endpoint 필요.
- **근거**:
  1. https://code.claude.com/docs/en/hooks — 29개 이벤트, exit code semantics, timeout default, payload schema 전체 확보.
  2. https://code.claude.com/docs/en/hooks-guide — 환경변수 (`CLAUDE_PROJECT_DIR`, `CLAUDE_ENV_FILE`, `CLAUDE_CODE_REMOTE`) 명세.
  3. https://code.claude.com/docs/en/permissions — "Hook decisions do not bypass permission rules. Deny... evaluated regardless of what a PreToolUse hook returns."

---

## B. Sub-agent / Teammate / `/fork` / Worktree

- **작동 원리**:
  - **Subagent**: 동일 세션 내에서 별도 context window로 spawn. system prompt = subagent의 markdown body. 부모 conversation history 미공유. 결과는 summary로만 반환. `.claude/agents/<name>.md` (project) 또는 `~/.claude/agents/`. **Subagent는 다시 subagent를 spawn 못함** (Plan agent로만 우회). `isolation: worktree`로 git worktree 격리 가능.
  - **Teammate (agent team)**: experimental, 별도 Claude Code 인스턴스. 각자 독립 context window + mailbox 통신 + 공유 task list. 부모 conversation history **미상속**, 단 CLAUDE.md / MCP / skills는 자동 로드. `~/.claude/teams/{team}/config.json` + `~/.claude/tasks/{team}/`.
  - **`/fork-session`**: 현재 transcript 복제 후 새 session ID 부여. 부모 세션 불변. 메모리 공유 없음.
  - **`EnterWorktree`**: `.claude/worktrees/`에 git worktree 생성, 세션 cwd 전환 + cwd-dependent 캐시(시스템 프롬프트 섹션, 메모리 파일, plans 디렉터리) 클리어. 같은 세션 내 격리.
- **전제 조건**:
  - Subagent: 아무 전제 없음.
  - Teammate: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` + v2.1.32+. split-pane은 tmux 또는 iTerm2 필요.
  - Worktree: git repo 또는 `WorktreeCreate/Remove` hook 설정.
- **트레이드오프**:
  - Branch 1.1: Subagent로 백테스트 분석 / 스크리너 호출을 격리해 main context 보존. Teammate로 한국주식 lead × 미국주식 worker × 리스크 reviewer 동시 진행 가능. `isolation: worktree`는 자동 회수.
  - Branch 1.2: Teammate는 **lead 고정** (승격 불가), **세션 resume 시 in-process teammate 미복원**, **nested team 불가**, **per-teammate permission mode 불가** — 자동매매처럼 24/7로 돌아야 하는 경우 lead 죽으면 전체 붕괴. Subagent는 단순하지만 nested 불가 + 단방향 결과 회신.
- **한계**:
  - Teammate는 **experimental** (안정성 보증 없음, 명시적 limitation 다수).
  - Subagent: 컨텍스트 단방향. 부모와 message 교환 불가.
  - 동시 실행 한계: subagent는 main agent가 sequential dispatch하면 직렬, parallel dispatch도 가능하지만 명시적 cap 미문서화 (확인 필요). Teammate는 "3-5명 권장, 하드 캡 없음".
  - `EnterWorktree`는 세션당 하나만 활성, exit 전 추가 호출 불가.
  - Worktree teardown 정책: `action: "remove"` 시 uncommitted 변경이 있으면 `discard_changes: true` 강제 필요.
- **반증/실패 사례**:
  - Agent teams limitation 페이지에 명시: "`/resume` and `/rewind` do not restore in-process teammates" — 재시작 후 lead가 없어진 teammate에게 메시지를 보내려 시도하는 버그 보고.
  - "Task status can lag — teammates sometimes fail to mark tasks as completed, which blocks dependent tasks".
- **로컬 실행 태그**: **[LOCAL-OK]** — 모두 로컬 프로세스. (단, 각 인스턴스는 Anthropic API에 모델 호출은 함.)
- **근거**:
  1. https://code.claude.com/docs/en/sub-agents — frontmatter 전체 필드, scope, isolation.
  2. https://code.claude.com/docs/en/agent-teams — Architecture / Limitations 섹션.
  3. `EnterWorktree` / `ExitWorktree` tool schema (이 세션의 ToolSearch 결과).

---

## C. CLAUDE.md 계층

- **작동 원리**: managed policy → user(`~/.claude/CLAUDE.md`) → project(`./CLAUDE.md` 또는 `./.claude/CLAUDE.md`) → local(`./CLAUDE.local.md`) 순으로 **concat** (override 아님). cwd로부터 부모 디렉터리 방향으로 walk-up하며 발견되는 모든 `CLAUDE.md` 자동 로드. 서브디렉터리의 CLAUDE.md는 **lazy** — Claude가 그 디렉터리의 파일을 읽을 때만 주입. `@path/to/file` import는 **최대 5 hops**, relative path는 import 한 파일 기준 해석.
- **전제 조건**: 파일 존재만으로 자동 로드. import 첫 사용 시 approval dialog. `claudeMdExcludes` glob으로 제외 가능.
- **트레이드오프**:
  - Branch 1.1: 계층 + `@import` + `.claude/rules/*.md` (path-frontmatter 가능)로 도메인별 컨텍스트 분리. 한국주식 모듈 디렉터리에는 KIS API rules, 미국주식 디렉터리에는 Alpaca rules를 nested CLAUDE.md로 자동 주입.
  - Branch 1.2: **import도 launch 시 전부 로드** — 토큰 절감 효과 없음, 단순 organizational tool. 200 lines 초과 시 adherence 저하 공식 경고. **PreCompact 후 nested CLAUDE.md는 재주입 안 됨** — 해당 디렉터리 파일을 다시 읽어야 reload.
- **한계**:
  - 토큰 측정 도구가 `/context` 외에 직접 노출 없음 — SLM 토큰 소비를 hook으로 측정하려면 InstructionsLoaded hook을 띄워 file_path마다 wc -c 추정해야 함 ([추측]).
  - **HTML 주석 `<!-- ... -->`는 컨텍스트 주입 전에 strip** — 코드 블록 내부는 보존. 메인터너용 메모로 활용 가능 (미문서화 동작이 아니라 공식 문서에 명시).
  - `claudeMd` setting (managed only)으로 settings.json에 직접 CLAUDE.md 내용 inline 가능. user/project settings에서는 무시.
  - `--add-dir` 디렉터리의 CLAUDE.md는 기본 미로드. `CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` 필요.
- **반증/실패 사례**: "Two rules contradict each other → Claude may pick one arbitrarily" — 계층 충돌 시 deterministic 우선순위 없이 모델 판단에 위임.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **근거**:
  1. https://code.claude.com/docs/en/memory — load order, import depth 5, claudeMdExcludes, HTML comment stripping.
  2. https://code.claude.com/docs/en/context-window — "Path-scoped rules and nested CLAUDE.md files load into message history when their trigger file is read, so compaction summarizes them away."

---

## D. `.claude/` 디렉터리 구조 & settings 우선순위

- **작동 원리**: 설정 precedence (highest → lowest):
  1. Managed (`/Library/.../ClaudeCode/managed-settings.json` 등)
  2. CLI args
  3. `.claude/settings.local.json` (gitignored)
  4. `.claude/settings.json` (committed)
  5. `~/.claude/settings.json` (user)

  Permission rules는 **override가 아니라 merge** — deny가 어느 layer에서든 매칭되면 차단. Hook도 merge. env도 merge. `agents/`·`commands/`·`skills/` 디렉터리는 각 scope별로 별도 디렉터리, 같은 name 충돌 시 우선순위에 따라 한쪽만 활성.
- **전제 조건**: 파일 존재만으로 활성. managed settings는 admin privileges 필요 경로.
- **트레이드오프**:
  - Branch 1.1: project settings를 git에 commit해 팀 공유 + local settings로 개인 비밀(API 키) 보관. permission allow rules + `allowed-tools` skill frontmatter로 prompt-free 자동매매 파이프라인 구성 가능.
  - Branch 1.2: **`permissions.allow`는 화이트리스트 추가만, deny가 우선** — managed deny가 있으면 어떤 allow도 무효. workspace trust dialog로 사용자 1회 승인 강제. `disableAllHooks` / `allowManagedHooksOnly`가 managed 측에 있으면 사용자 hook 모두 무력화.
- **한계**:
  - `additionalDirectories`로 추가한 dir은 file access만 grant — skills와 일부 plugin settings만 로드, **subagent / commands / hooks 미로드**.
  - `defaultMode: "bypassPermissions"`는 강력하지만 `.git`·`.claude` 보호 안 함 — VM/container 권장.
  - `apiKeyHelper`·`awsCredentialExport` 등 외부 명령 호출 helper들은 sandbox 내에서도 실행됨 (보안 함정).
- **반증/실패 사례**: GitHub Issue 다수 — settings.local.json이 managed deny를 우회한다고 보고됐으나 실제 deny rule은 모든 scope에서 정상 동작 (오해 사례).
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **근거**:
  1. https://code.claude.com/docs/en/settings (위 fetch 결과) — precedence table, full keys.
  2. https://code.claude.com/docs/en/permissions — "Deny rules from any scope are evaluated before allow rules."

---

## E. Skill system

- **작동 원리**: `<scope>/skills/<name>/SKILL.md` (YAML frontmatter + markdown body). Description은 **항상 컨텍스트 적재** (Claude가 invoke 판단용), body는 **invoke 시에만 로드**. `disable-model-invocation: true` → 사용자 명시적 `/name` 호출만 가능 (description도 미로드). `context: fork`는 forked subagent에서 실행. `paths:` frontmatter로 path-scoped activation. `!`command`` inline shell injection 지원. Skill body는 한번 로드되면 **세션 내 영속** (re-read 안 됨).
- **전제 조건**:
  - Skill listing budget: 컨텍스트 윈도우의 **1% (skillListingBudgetFraction)**.
  - Description+when_to_use 각 항목 **1,536 chars cap**.
  - `allowed-tools` frontmatter는 **workspace trust dialog 승인 후** 발효.
- **트레이드오프**:
  - Branch 1.1: backtest-expert, vcp-screener, position-sizer 등 도메인 스킬을 풀로 갖춰 진입 시 자동 매칭. `disable-model-invocation: true`로 risk-critical 액션(`/deploy`, `/submit-order`)은 사용자 게이트 강제. `paths:` frontmatter로 한국 종목 파일 열 때만 KIS rules 로드.
  - Branch 1.2: **Skill 다수 시 listing budget overflow → 가장 적게 invoke된 skill description부터 drop** → invoke 빈도 낮은 skill은 사실상 invisible. body는 invoke 후에도 **5,000 tokens/skill 캡, 25,000 tokens 전체 캡**으로 compaction 후 truncate. 토큰 절감을 위해 reference.md / scripts/ 분리 필수.
- **한계**:
  - Plugin skill은 `hooks` / `mcpServers` / `permissionMode` frontmatter 무시 (보안).
  - `--add-dir` 디렉터리 skill은 로드되지만 commands/agents는 미로드.
  - `disableSkillShellExecution: true` 설정 시 `!`command``가 `[shell command execution disabled by policy]`로 치환 — managed setting에서 강제 가능.
  - Skill description은 hard 1,536 chars cap — 길게 쓰면 잘림.
- **반증/실패 사례**: 공식 troubleshooting — "Skill descriptions are cut short… budget overflow… `/doctor` to check." 즉 skill 너무 많으면 자동 invoke 신뢰성 저하 공식 인정.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **근거**:
  1. https://code.claude.com/docs/en/skills — frontmatter 전체, lifecycle, budget.
  2. https://code.claude.com/docs/en/context-window — skill body re-injection cap.

---

## F. MCP 서버 통신 (`#3`, `#7` 결론)

- **작동 원리**: 4가지 transport: **stdio / streamable-HTTP / SSE(deprecated) / WebSocket**. 로컬 stdio는 자식 프로세스로 spawn하고 stdin/stdout JSON-RPC. HTTP/SSE는 원격 URL. Anthropic은 **자동 재연결 (지수 백오프, HTTP/SSE 최대 5회)** 지원, **stdio는 재연결 없음**. MCP tool은 `mcp__<server>__<tool>` 네이밍. ENABLE_TOOL_SEARCH=true(default)면 tool schema는 deferred 로드.
- **전제 조건**: `claude mcp add` CLI 또는 `.mcp.json` / `~/.claude.json` 설정. project-scope `.mcp.json`은 첫 사용 시 사용자 approval.
- **트레이드오프**:
  - Branch 1.1: KIS / Alpaca / yfinance / TradingView 등 모든 데이터 소스를 stdio MCP server로 wrap하면 단일 인터페이스로 통합 가능. `alwaysLoad: true`로 자주 쓰는 도구는 deferred 우회. Project-scope `.mcp.json` 커밋으로 팀 공유.
  - Branch 1.2: stdio 재연결 미지원 — 장시간 자동매매 세션 중 MCP server crash 시 수동 `/mcp` 필요. `MAX_MCP_OUTPUT_TOKENS` default 25,000 → 큰 결과는 disk persist되어 file reference로 치환 (모델은 직접 못 봄). `MCP_TIMEOUT` 기본값 미문서화 (예시만 10,000ms), `alwaysLoad: true` startup connect는 **5초 hardcap** (`MCP_CONNECTION_NONBLOCKING=1`이어도 적용).
- **한계**:
  - **`mcp__claude_ai_*` 도구군 = Anthropic 클라우드 SaaS connector**. 사용자가 `claude.ai/customize/connectors`에 등록한 remote MCP server를 Claude Code가 OAuth 토큰으로 연결. **이 세션의 Figma / Gmail / Google Calendar / Notion / Telegram 모두 SaaS-FLAG**. `ENABLE_CLAUDEAI_MCP_SERVERS=false claude`로 disable. **SaaS-FLAG**.
  - `mcp__plugin_telegram_telegram__*` 같은 plugin namespace는 다른 카테고리 — plugin이 bundle한 MCP는 stdio일 수도 HTTP일 수도 있음 (이 세션 telegram은 telegram bot API HTTP 경유 추정, plugin 측 코드 확인 필요).
  - HTTP/SSE의 **WebSocket transport는 schema에 존재**하나 docs 본문에서 거의 안 다룸 — 실험적 추정.
  - Plugin MCP는 `${CLAUDE_PLUGIN_ROOT}` 치환 자동, 일반 .mcp.json은 default 필수 (`${CLAUDE_PROJECT_DIR:-.}`).
- **반증/실패 사례**: GitHub Issue들에서 stdio server가 crash해도 Claude Code가 무한 재시도 없이 fail mark — 의도된 동작. 또한 plugin MCP의 `disabled` flag는 일부 버전에서 무시 보고.
- **로컬 실행 태그**:
  - stdio MCP server: **[LOCAL-OK]**
  - HTTP/SSE/WebSocket remote MCP: **[LOCAL-PARTIAL]** — 클라이언트는 로컬, 서버는 원격. Cloudflare Workers 등 self-host로 [LOCAL-OK]로 전환 가능.
  - `mcp__claude_ai_*` connectors: **[LOCAL-BLOCKED]** — "Anthropic 클라우드 인프라에서 connection origination, 사용자 PC가 아닌 Anthropic 서버에서 발신" (sunpeak 문서 인용). **SaaS-FLAG**
- **근거**:
  1. https://code.claude.com/docs/en/mcp — transport 종류, MCP_TIMEOUT, MAX_MCP_OUTPUT_TOKENS, alwaysLoad 5s cap, ENABLE_CLAUDEAI_MCP_SERVERS flag, reconnect policy.
  2. https://sunpeak.ai/blogs/what-are-claude-connectors/ (search 결과) — "Anthropic's cloud infrastructure, rather than from your local device".
  3. 본 세션 ToolSearch 결과 — `mcp__claude_ai_*` prefix를 가진 도구들이 Figma/Gmail/Google Calendar/Notion 모두 SaaS 서비스로 식별.

---

## G. Context window 관리 & Compaction

- **작동 원리**:
  - **Auto-compaction**: hardcoded **~150K token threshold (server-side)** — 200K 윈도우에선 75%, 1M 윈도우에선 15%. 트리거 시 conversation을 structured summary로 치환, system prompt / CLAUDE.md / 메모리 / 스킬 일부만 보존.
  - **MicroCompact**: warning threshold 초과 시 매 turn마다 자동 실행, **LLM 없이** redundant tool output 제거.
  - **`/compact`**: 사용자 명시 compaction, focus argument 지정 가능 (`/compact focus on the API changes`).
  - **`/clear`**: 전체 conversation history 삭제, 새 session으로 fresh start.
  - **세션 영속**: `~/.claude/projects/<project>/<session_id>/conversation.jsonl` (plaintext JSONL). 모든 message/tool use/result append. `--resume` / `--continue` / `--fork-session` 지원. session ID는 UUID. project path는 git repo root 기반 (worktree들이 공유).
- **전제 조건**: cleanupPeriodDays 설정 (default 미공개)로 자동 삭제 정책 적용 가능.
- **트레이드오프**:
  - Branch 1.1: PreCompact hook으로 자동매매 중 critical state(미체결 주문, current position)를 디스크에 dump 후 compact. session resume으로 24/7 연속 운영.
  - Branch 1.2: **150K threshold가 1M 컨텍스트와 맞지 않음** (GitHub #34202). path-scoped rules / nested CLAUDE.md는 **compact 후 lost** (해당 파일 재read 시까지). Skill body는 5K/25K cap으로 truncate. 즉 long session 1회로 처리하기보다 task당 fresh session이 안전.
- **한계**:
  - Compaction 임계 변경 불가 (Issue #41818 — configurable threshold 요청 open).
  - "Thrashing error" — 단일 파일/output이 너무 커서 compact 직후 즉시 다시 채우면 auto-compact 중단.
  - `/microcompact` 자체는 CLI command이 아닌 자동 메커니즘 — 사용자 호출 불가 ([추측], 공식 docs에 명시 안 됨).
- **반증/실패 사례**: oldeucryptoboi.com 블로그 — compaction summary가 코드 패턴은 잘 보존하지만 **"detailed instructions from early in the conversation may be lost"** 공식 인정.
- **로컬 실행 태그**: **[LOCAL-OK]** — 압축 로직은 클라이언트, 단 LLM 요약 호출은 Anthropic API 경유. 1M 컨텍스트는 API tier 의존 (`SaaS-FLAG` 부분적).
- **근거**:
  1. https://code.claude.com/docs/en/how-claude-code-works — session persistence, fork/resume, /compact focus.
  2. https://code.claude.com/docs/en/context-window — what survives compaction table.
  3. github.com/anthropics/claude-code/issues/34202 — 150K hardcoded threshold.
  4. https://www.morphllm.com/claude-code-auto-compact (search 결과) — microcompact 정의.

---

## H. Permission 모델 & Sandbox

- **작동 원리**:
  - Permission modes: `default` / `acceptEdits` / `plan` / `auto`(research preview) / `dontAsk` / `bypassPermissions`. `Shift+Tab`로 cycle.
  - Rule syntax: `Tool` / `Tool(specifier)`. Evaluation order: **deny → ask → allow** (first match wins). Deny가 절대 우선.
  - Bash 패턴: glob `*` 지원 + process wrapper strip (`timeout`, `nice`, `nohup`, `time`, `stdbuf`, bare `xargs`). Compound command (`&&`, `||`, `;`, `|`)는 각 subcommand가 독립 매칭.
  - Read/Edit는 gitignore-style, `//abs`, `~/home`, `/project-rel`, `./cwd-rel` 4종 anchor.
  - **Sandbox**: bwrap (Linux) / sandbox-exec (macOS) 기반 OS-level Bash 격리. `sandbox.filesystem.{allowWrite,denyWrite,denyRead,allowRead}` + `sandbox.network.{allowedDomains,deniedDomains,allowLocalBinding,...}`.
  - **`dangerouslyDisableSandbox`**: Bash tool의 per-invocation boolean parameter — sandbox를 해당 호출만 우회. PowerShell tool도 동일 지원. 다른 tool은 지원 안 함.
- **전제 조건**:
  - Sandbox: Linux는 bubblewrap (`bwrap`) 또는 `sandbox.bwrapPath` 지정 필요. macOS는 sandbox-exec 기본 내장. Windows는 sandboxing 제한적 ([추측] WSL 권장).
- **트레이드오프**:
  - Branch 1.1: `permissions.deny`에 `Bash(rm -rf *)`, `Edit(/.git/**)`, `Read(./.env)` 등 layered defense. sandbox `allowedDomains: ["api.kis.com", "api.alpaca.markets"]`로 화이트리스트. project settings + `--dangerously-skip-permissions` 결합으로 무인 자동매매 가능.
  - Branch 1.2: `bypassPermissions`는 `.git`·`.claude`·`.vscode`·`.idea`·`.husky` 보호 안 함. Bash 패턴은 **fragile** — `curl http://github.com/ *`로 막아도 환경변수·redirect로 우회 가능 (공식 경고). Permission rule이 model decision은 강제 못함 (CLAUDE.md와 마찬가지).
- **한계**:
  - **`bypassPermissions`도 `rm -rf /`·`rm -rf ~`는 prompt** — circuit breaker. 진짜 무인은 disableBypassPermissionsMode를 disable하지 않고 hook으로 게이트.
  - WebFetch 차단은 Bash가 열려 있으면 의미 없음 (curl/wget 직접 사용 가능).
  - Read/Edit deny rule은 **Python/Node 스크립트가 직접 파일 open**하는 경우 무력 — OS sandbox 필요.
  - Sandbox는 Bash tool에만 적용. MCP server나 Edit tool은 sandbox 우회.
  - `bwrap` 미설치 시 `sandbox.failIfUnavailable: true`로 강제 가능, 아니면 sandbox 무력.
- **반증/실패 사례**: 공식 문서 명시: "Read and Edit deny rules apply to Claude's built-in file tools and to file commands Claude Code recognizes in Bash, such as `cat`, `head`, `tail`, `sed`. They do not apply to arbitrary subprocesses." → 자동매매 파이썬 스크립트가 secrets 파일을 직접 열면 permission deny 우회.
- **로컬 실행 태그**:
  - Permission rules: **[LOCAL-OK]**
  - Sandbox (bwrap/sandbox-exec): **[LOCAL-OK]** on Linux/macOS, **[LOCAL-PARTIAL]** on Windows ([추측] — Windows native sandbox 미문서화).
- **근거**:
  1. https://code.claude.com/docs/en/permissions — modes, syntax, sandbox interaction.
  2. https://code.claude.com/docs/en/sandboxing (참조).

---

## 추가 발견 — 1차 조사 미커버 항목

### Channel 시스템 (push-into-session MCP)
- MCP server가 `claude/channel` capability + `--channels` 플래그로 실행되면 외부 이벤트(Telegram, Discord, webhook)가 세션에 push됨.
- 자동매매 시스템에서 **가격 알람 / 주문 체결 / 리스크 이벤트 push** 채널로 활용 가능.
- [LOCAL-PARTIAL] — channel plugin 자체는 외부 서비스 polling.

### Plugin marketplace
- `claude-plugins-official`, custom marketplace 지원. `strictKnownMarketplaces` / `blockedMarketplaces` (managed) 통제 가능.
- 자동매매용 사내 marketplace 구축으로 strategy skill bundle 배포 가능.

### Output styles & `--append-system-prompt`
- `outputStyle: "Explanatory"` 등으로 응답 톤 조절. `--append-system-prompt`는 system prompt level injection (CLAUDE.md보다 강함, 단 invocation마다 전달 필요).

### `/init` interactive 모드
- `CLAUDE_CODE_NEW_INIT=1`로 multi-phase init: CLAUDE.md / skills / hooks 자동 제안.

---

## 자기 점검

### 1층위 사실확인 — Platform-Internals 범위 일치성
- A~H 8개 항목 모두 Platform-Internals 범위 일치. **단 (G) compaction의 1M 컨텍스트 issue와 (F)의 SaaS-FLAG는 T4(Networking/Cloud) 경계와 중첩** — 다른 팀원과 sync 권장.
- 어긋남 없음. 단 "Channel 시스템"은 T2(MCP ecosystem) 영역과 겹칠 가능성. 메인 답변에서는 추가 발견 섹션으로만 다뤘음.

### 2층위 구조분석 — PRD [기술 아키텍처] 가장 먼저 무너지는 지점
1. **1M 컨텍스트 vs 150K compaction threshold** — 한국+미국 양대 시장 데이터를 한 세션에 올리면 15% 이용률에서 compact 발화. 세션 분할 전략(시장별, 전략별 fresh session + 결과 disk persist + 새 세션 resume)이 PRD 첫 페이지에 들어가야 함.
2. **`mcp__claude_ai_*` SaaS-FLAG** — 사용자가 Figma/Gmail/Notion connector를 켜놓은 상태로 자동매매 세션 시작하면 매 toolcall이 Anthropic 클라우드 경유. PRD에서 `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 + project-scope `.mcp.json`만 사용하는 정책 명문화 필요. 로컬 PC 자동매매 시스템에서 본인의 시장 데이터 / 주문 데이터가 Anthropic 서버로 흘러가는 위험.
3. **stdio MCP 재연결 미지원** — 24/7 trading 중 KIS/Alpaca stdio MCP server가 crash하면 사용자 개입까지 데드락. Hook 기반 health check + auto-respawn 메커니즘 (Stop hook + supervisor process) 설계 필요.
4. **Subagent의 부모 history 미상속** — "포지션 점검 후 매수 시그널 발생 시" 같은 stateful 워크플로우를 subagent로 격리하면 컨텍스트 유실. Trading state는 disk(JSONL / SQLite)에 영속화 → 세션마다 SessionStart hook에서 reload하는 패턴 필수.
5. **`bypassPermissions` 보호 사각** — `.git` / `.claude` 보호 안 함. CLAUDE.md / settings.json 자체가 변조될 위험. **자동매매 시스템은 VM 격리 + read-only mount 권장**.

### 3층위 역방향 — 다루지 못한 Platform-Internals 항목
- **세션 checkpoint / rewind 메커니즘 내부** — 어떤 데이터를 snapshot하는지, 다중 worktree에서 rewind 충돌, snapshot retention.
- **Plugin sandbox 정확한 격리 수준** — `hooks` / `mcpServers` / `permissionMode` 무시는 알지만 plugin이 spawn한 process의 권한.
- **Channel plugin 인증·토큰 갱신 메커니즘** — Telegram bot token, OAuth refresh 흐름.
- **`/doctor` 진단 출력 spec** — 토큰 budget overflow / 스킬 dropping을 정확히 어떻게 보고하는지.
- **`apiKeyHelper` / `awsCredentialExport` / `headersHelper` 보안 면적** — 외부 shell command가 자동 실행되는 채널들의 sandbox 적용 여부.
- **`CLAUDE_CODE_REMOTE=true` 환경** (Claude Code on Web) vs 로컬 동작 차이.
- **Effort level (`low`/`medium`/`high`/`xhigh`/`max`)이 model 호출에 정확히 어떻게 매핑**되는지 — 토큰 cost·latency·reasoning depth와의 관계.
- **`anthropic/maxResultSizeChars` annotation의 하드 ceiling 500,000 chars**와 image content 예외 — 큰 backtest 결과 처리 시 핵심.
- **`tool_reference` block beta header**의 vertex AI / proxy 호환성 — Anthropic API 외 제공처 사용 시 ENABLE_TOOL_SEARCH 동작.

이상 항목은 후속 round에서 보완 권장. 특히 `apiKeyHelper`·`headersHelper`·`CLAUDE_CODE_REMOTE`는 trading credentials 보안과 직결.

---

**최종 LOCAL-OK 매트릭스 (PRD용)**

| 컴포넌트 | 태그 | 메모 |
|---|---|---|
| Hooks (command/http) | LOCAL-OK / LOCAL-PARTIAL | http hook은 외부 endpoint |
| Subagent | LOCAL-OK | |
| Agent teams | LOCAL-OK | experimental flag |
| Worktree | LOCAL-OK | git 필요 |
| CLAUDE.md hierarchy | LOCAL-OK | |
| `.claude/` settings | LOCAL-OK | |
| Skill system | LOCAL-OK | |
| Stdio MCP | LOCAL-OK | |
| HTTP/SSE MCP | LOCAL-PARTIAL | self-host로 LOCAL-OK 가능 |
| `mcp__claude_ai_*` connectors | **LOCAL-BLOCKED** + **SaaS-FLAG** | Anthropic cloud 발신 |
| Channel plugins | LOCAL-PARTIAL | 외부 서비스 polling |
| Auto-compaction logic | LOCAL-OK | 요약 호출은 Anthropic API |
| Permission rules | LOCAL-OK | |
| Sandbox (bwrap/sandbox-exec) | LOCAL-OK (Linux/macOS), LOCAL-PARTIAL (Windows) | |
| Model inference 자체 | LOCAL-BLOCKED + SaaS-FLAG | Anthropic API 필수 |
