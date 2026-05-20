---
id: R03-X-local-execution-matrix
round: 3
teammate: X
axis_id: X
axis_name: Round-03 종합 LOCAL 실행 매트릭스 — 코딩·구현 도구 전체
canonical_axis: local-architecture
kind: crosscut
inventory_type: local-execution-matrix
covers_teammates: [WS, OC, SH, VQ, SR]
item_count: 0  # 매트릭스 형태이므로 N/A
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-03 5 teammate 가 식별한 모든 코딩·구현 도구/패턴의 LOCAL 태그 종합.
  PRD §16 LOCAL 정책의 코딩·구현 layer 단일 진입점.
sources: []
linked:
  - R02-X-local-execution-matrix
  - R03-X-saas-flag-inventory
  - R03-WS-full
  - R03-OC-full
  - R03-SH-full
  - R03-VQ-full
  - R03-SR-full
saas_flag: true
notes: |
  Round-02 매트릭스(플랫폼·LLM·이론·런타임·평가)는 그대로 유효. 본 매트릭스는
  코딩·구현 layer 의 도구/패턴에 한정. 중복 항목은 round-02 인용으로 단축.
---

# R03-X-local-execution-matrix: 종합 LOCAL 매트릭스 (코딩·구현 layer)

## A. Workflow Script (WS)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| `workflow.md` 자체 (디스크 파일) | [LOCAL-OK] | 일반 텍스트 |
| Orchestrator agent (Claude Code subagent / main thread) | [LOCAL-PARTIAL] | 프로세스 로컬, 모델 호출은 Anthropic API |
| Subagent dispatch (Task tool) | [LOCAL-PARTIAL] | 동일 |
| Subagent `context: fork` (R02-PI-A5) | [LOCAL-PARTIAL] | 동일 |
| Schema validation (Pydantic V2/JSON Schema strict) | [LOCAL-OK] | 완전 로컬 |
| Exit-criteria predicate evaluator (Python) | [LOCAL-OK] | 완전 로컬, AST whitelist |
| SOT `state.yaml` (PyYAML I/O) | [LOCAL-OK] | 디스크 파일 |
| Idempotency log SQLite (R02-AT-A6) | [LOCAL-OK] | 완전 로컬 |
| Capability registry (subagent frontmatter scan) | [LOCAL-OK] | 디스크 스캔 |
| PreCompact dump (R02-PI-A7) | [LOCAL-PARTIAL] | hook 로컬, compaction 트리거는 API |
| `@translator` 호출 | [LOCAL-PARTIAL] | 모델 호출 API |
| WebFetch / WebSearch | [LOCAL-BLOCKED] | 외부 네트워크. 시세 fetch는 로컬 라이브러리(PyKRX, yfinance) 대체. |
| Agent Teammate (24/7 backbone) | [LOCAL-BLOCKED] | R02-PI-A2 EXPERIMENTAL, lead SPOF |
| Agent Teammate (EOD 분석 한정) | [LOCAL-PARTIAL] | 단일 세션 30분 미만 권장 |
| Long single session 24h+ | [LOCAL-BLOCKED] | R02-PI-A7 ~150K threshold + R02-AR-A2 환각 |
| LLM seed-based determinism | [LOCAL-BLOCKED] | R02-AT-A6 Claude API seed 미지원 |

## B. Agent Orchestration (OC)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Centralized orchestrator main session | [LOCAL-OK] | Claude Code 셸 child process (R02-AR-A2) |
| Subagent spawn (`.claude/agents/*.md` + Agent tool) | [LOCAL-OK] (모델 호출 API) | R02-PI-A2 |
| Subagent isolation (`isolation: worktree`) | [LOCAL-OK] | R02-PI-A2 |
| Task graph (TaskCreate/TaskUpdate + SQLite WAL) | [LOCAL-OK] | R02-AR-A4 |
| SOT atomic write (`os.replace` + fsync) | [LOCAL-OK] | R02-AR-A4 |
| File locking (filelock / portalocker) | [LOCAL-OK] | R02-AR-A4 |
| Persistent daemon (NSSM Win / launchd / systemd) | [LOCAL-OK] | R02-AR-A2 4.B |
| `/fork-session` 시나리오 분기 | [LOCAL-OK] (모델 호출 API) | R02-PI-A2 |
| Agent Teams (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`) | [LOCAL-OK, EXPERIMENTAL] | R02-PI-A2 |
| Agent Teams 24/7 production backbone | [LOCAL-BLOCKED] | lead 죽으면 붕괴 |
| Worker-to-worker direct messaging | [LOCAL-BLOCKED] | R02-PI-A2 격리 제약 |
| Self-built KIS/Alpaca MCP (Python stdio) | [LOCAL-OK] | R01-WA-A6 |
| `mcp__claude_ai_*` SaaS connectors (트레이딩 결정 경로) | [LOCAL-BLOCKED] | R02-PI-A6 |
| Anthropic API parallel tool use | [LOCAL-PARTIAL] | 5-15% 실패율 (R02-LM-A4) → retry |

## C. Skills & Hooks (SH)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| `~/.claude/skills/*` markdown bodies | [LOCAL-OK] | 디스크 파일 |
| `scripts/*.py` inside skills | [LOCAL-OK] | 로컬 Python |
| Hook scripts (`.claude/hooks/scripts/*.py`) | [LOCAL-OK] | 로컬 Python |
| Hook `exit 2` blocking (R02-PI-A1) | [LOCAL-OK] | 정책 강제 |
| Skill `disable-model-invocation: true` (예: `*-order-router`) | [LOCAL-OK] | R02-PI-A5 |
| Skill `paths:` scoping | [LOCAL-OK] | listing budget 1% 관리 |
| Skill body 5K / total 25K cap | [LOCAL-OK] | R02-PI-A5 post-compaction |
| Prompt caching (cache_control) | [LOCAL-BLOCKED] + [SaaS-FLAG] | Anthropic only (R02-LM-A7) |
| stdio MCP (자체 구현) | [LOCAL-OK] | R02-PI-A6 (자동 reconnect 없음 — supervisor 필요) |
| HTTP/SSE MCP (self-host) | [LOCAL-OK] (self-host) | R02-PI-A6 |
| HTTP/SSE MCP (vendor cloud) | [LOCAL-BLOCKED] | |
| WebSocket MCP | [LOCAL-PARTIAL] | 실험적, docs 빈약 |
| Local LLM router (Ollama/vLLM/LM Studio) | [LOCAL-OK] | R02-LM-A2 |
| `git commit` 자동화 (journal-committer skill) | [LOCAL-OK] | 로컬 git |
| Telegram bot notification (선택) | [LOCAL-PARTIAL] + [SaaS-FLAG] | outbound only |
| Desktop notification (Win toast / macOS NC) | [LOCAL-OK] | OS-native |

## D. Verification (VQ)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| V0 file size check (Python builtin) | [LOCAL-OK] | 결정적 |
| V1 Pydantic V2 strict | [LOCAL-OK] | 순 로컬 |
| V1 JSON Schema (OpenAI strict mode) | [LOCAL-BLOCKED] | cloud API |
| V1 XGrammar + Qwen3 local | [LOCAL-OK] | R02-LM-A5 &lt;40μs/token |
| V2 Hypothesis property test | [LOCAL-OK] | pip install hypothesis |
| V3 RULE_REGISTRY (Python) | [LOCAL-OK] | |
| V4 LLM-as-judge (Claude API) | [LOCAL-BLOCKED] + [SaaS-FLAG] | cloud 의존 |
| V4 LLM-as-judge (Qwen3-32B local) | [LOCAL-OK] | Ollama / vLLM self-host |
| V4 multi-judge (Qwen3 + Llama3.1) | [LOCAL-PARTIAL] | VRAM 한계, 직렬화 |
| V5 pytest + hypothesis 회귀 | [LOCAL-OK] | |
| Promptfoo (PR 단위) | [LOCAL-OK] | MIT, sqlite |
| DeepEval (pytest 회귀) | [LOCAL-OK] | Apache 2.0 — Confident.AI dashboard만 cloud (생략) |
| Langfuse trace (self-host docker) | [LOCAL-OK] | MIT, Postgres+Clickhouse |
| LangSmith | [LOCAL-BLOCKED] + [SaaS-FLAG] | cloud lock-in |
| HITL channel — Claude Code permission prompt | [LOCAL-OK] | 내장 1차 |
| HITL channel 2 — Telegram | [LOCAL-PARTIAL] | 외부 fault domain |
| Kill-switch (file existence `.control/KILL`) | [LOCAL-OK] | R02-AR-A5 매 iteration |
| Circuit breaker (pybreaker / tenacity) | [LOCAL-OK] | |
| Idempotency dedup (SQLite WAL 5초 윈도우) | [LOCAL-OK] | R02-AR-A5 |
| Anomaly detection (Isolation Forest / CUSUM / EWMA) | [LOCAL-OK] | scikit-learn 로컬 |

## E. State & Recovery (SR)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| `pyyaml` (state.yaml + transitions.yaml) | [LOCAL-OK] | |
| `filelock` (tox-dev) cross-platform advisory | [LOCAL-OK] | R02-AR-A4 |
| `portalocker` (Windows mandatory lock 필요 시) | [LOCAL-OK] | R02-AR-A4 |
| `jsonschema` | [LOCAL-OK] | |
| SQLite WAL (호가 시계열·dedup·journal) | [LOCAL-OK] | R02-AR-A4 |
| `os.replace` atomic rename | [LOCAL-OK] | POSIX 표준 |
| `robocopy /MON` (Win) NAS 미러링 | [LOCAL-OK] | R02-AR-A8 RPO 5m |
| `rsync` (macOS/Linux) | [LOCAL-OK] | 동등 |
| `sops + age` 시크릿 백업 | [LOCAL-OK] | R02-AR-A8 (YubiKey 2부) |
| `python-statemachine` / `transitions` / 자체 구현 | [LOCAL-OK] | 순수 Python |
| Mermaid stateDiagram (FSM 시각화) | [LOCAL-OK] | 텍스트 출력 |
| Knowledge Archive (이미 존재 `.claude/context-snapshots/`) | [LOCAL-OK] | AgenticWorkflow 재사용 |
| PreCompact hook critical state dump | [LOCAL-OK] | R02-PI-A7 활용 |
| External BPMN engine (Camunda 등) | [LOCAL-PARTIAL] | 로컬 deploy 가능하나 JVM 의존, 무거움 |
| Cloud sync 폴더 (OneDrive/iCloud) 내 SOT | [LOCAL-BLOCKED] | R02-AR-A2/A4 반증: lock 무시 + -wal 미동기화 |

## F. 공통 LOCAL-BLOCKED 명시 목록 (재확인)

본 차수에서 5 teammate 가 모두 합의한 BLOCKED 항목 (재인용):

1. Single Claude Code session 24h+ 운영 — R02-PI-A7 ~150K threshold + R02-AR-A2 환각 회귀.
2. Cloud sync 폴더 내 SOT — R02-AR-A2/A4 lock 무시 + -wal 미동기화.
3. Agent Teams 24/7 production backbone — R02-PI-A2 EXPERIMENTAL + lead SPOF.
4. Worker-to-worker direct messaging — R02-PI-A2 격리 제약.
5. LLM seed-based determinism — R02-AT-A6 Claude API seed 미지원.
6. `mcp__claude_ai_*` connectors (트레이딩 결정 경로) — SaaS proxy.
7. OpenAI/Gemini API key 직접 호출 — 사용자 합의: CLI 내부 구독 호출만 (round-04에서 본격).
8. Anthropic batch API 50% (현재 미적용) — 운영 통합 미검증 (round-02b 후보).
9. WebFetch/WebSearch for 시세 fetch — 외부 네트워크 의존, 로컬 라이브러리 대체.
10. LLM 직접 표·CSV/JSON raw dump 해석 — R02-AT-A4 환각 hard rule.
11. Self-Refine 매매 판단 적용 — Huang 2024 oracle 없으면 정확도 하락.
12. LATS/GoT (트레이딩) — R02-AT-A1 운영 사례 부재.
13. Submission of live orders to KIS/Alpaca 자동 (HITL 없이) — R02-AT-A8 3대 절대.

## G. PRD §16 LOCAL 정책 진입점

본 매트릭스를 그대로 PRD §16 LOCAL 정책의 "코딩·구현 layer" 절로 흘려 사용 권장.
round-02 매트릭스와 함께 PRD 진입 시 단일 진입점.
