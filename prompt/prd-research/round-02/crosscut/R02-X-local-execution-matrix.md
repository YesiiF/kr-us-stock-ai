---
id: R02-X-local-execution-matrix
round: 2
teammate: X
axis_id: X
axis_name: Round-02 종합 LOCAL 실행 매트릭스 (모든 항목 LOCAL-OK/PARTIAL/BLOCKED)
canonical_axis: local-architecture
kind: crosscut
inventory_type: local-execution-matrix  # 신규 slug
covers_teammates: [PI, LM, AT, AR, EM]
item_count: 0  # 매트릭스 형태이므로 N/A, 행 수는 본문 참조
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  Round-02 5 teammate가 식별한 모든 선택지의 LOCAL 태그 종합. PRD 진입 시 한 눈에 보는 매트릭스.
  anchor ② 정책 적용을 위한 단일 진입점.
sources: []
linked:
  - R02-X-anchor-check
  - R02-X-saas-flag-inventory
  - R02-PI-full
  - R02-LM-full
  - R02-AT-full
  - R02-AR-full
  - R02-EM-full
saas_flag: true
notes: |
  신규 crosscut slug "local-execution-matrix" — naming-convention.md의 "권장 어휘"에는 없으나 권장 외 자유 slug 허용.
  본 매트릭스는 PRD 진입 시 §2 기술 아키텍처의 LOCAL 정책 입력으로 사용.
---

# R02-X-local-execution-matrix: 종합 LOCAL 매트릭스

## 카테고리별 (각 raw·digest로부터 통합)

### A. Claude Code Platform (PI)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Hooks (command) | [LOCAL-OK] | exit 2가 정책 강제 |
| Hooks (http) | [LOCAL-PARTIAL] | http endpoint |
| Subagent | [LOCAL-OK] | 부모 history 미상속 |
| Agent teams | [LOCAL-OK] | experimental |
| Worktree | [LOCAL-OK] | git 필요 |
| `/fork-session` | [LOCAL-OK] | transcript 복제 |
| CLAUDE.md hierarchy | [LOCAL-OK] | import 5 hops |
| `.claude/` settings | [LOCAL-OK] | precedence merge |
| Skill system | [LOCAL-OK] | budget 1%, body 5K/25K cap |
| stdio MCP server | [LOCAL-OK] | 재연결 없음 |
| HTTP/SSE MCP | [LOCAL-PARTIAL] | self-host로 [LOCAL-OK] |
| WebSocket MCP | [LOCAL-PARTIAL] | 실험적 (docs 빈약) |
| **`mcp__claude_ai_*` connectors** | **[LOCAL-BLOCKED] + SaaS-FLAG** | Anthropic cloud |
| Channel plugins | [LOCAL-PARTIAL] | 외부 서비스 polling |
| `mcp__ide__*` | [LOCAL-PARTIAL] | IDE 로컬, 모델 SaaS |
| Auto-compaction | [LOCAL-OK] | 요약 호출은 API |
| Permission rules | [LOCAL-OK] | Python subprocess 우회 위험 |
| Sandbox bwrap (Linux) | [LOCAL-OK] | |
| Sandbox sandbox-exec (macOS) | [LOCAL-OK] | Apple deprecated 주의 |
| Sandbox Windows | [LOCAL-PARTIAL] | 미문서화 |

### B. LLM Stack (LM)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Claude Opus 4.7 / Sonnet 4.6 / Haiku 4.5 | [LOCAL-BLOCKED] + SaaS-FLAG | Anthropic 인프라 |
| Claude Code Max 5x/20x | [LOCAL-BLOCKED] + SaaS-FLAG | OAuth + cloud |
| 1M context | [LOCAL-BLOCKED] | API tier 의존 |
| Prompt caching | [LOCAL-BLOCKED] | Anthropic 기능 |
| vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM | [LOCAL-OK] | 가정용 HW |
| Llama 3.3 70B / Qwen 2.5 72B / Qwen3 32B / Gemma 3 / Mistral Large | [LOCAL-OK] | 24~64GB HW |
| Llama 3.1 405B / DeepSeek-V3 / GLM 4.5 large | [LOCAL-BLOCKED] | 다중 H100급 |
| Anthropic / OpenAI / Gemini tool_use API | [LOCAL-BLOCKED] | API |
| vLLM + XGrammar + Qwen3 | [LOCAL-OK] | constrained decoding |
| llama.cpp + GBNF grammar | [LOCAL-OK] | |
| Outlines / Instructor / BAML | [LOCAL-OK] | wrapper |
| LiteLLM / RouteLLM | [LOCAL-OK] | self-host |
| Martian | [LOCAL-BLOCKED] + SaaS-FLAG | SaaS only |
| Portkey | [LOCAL-PARTIAL] | OSS self-host 일부 |
| BGE-M3 / Nomic / E5 / Qwen3-embedding 8B / mxbai / NV-Embed-v2 | [LOCAL-OK] | 가중치 공개 |
| Voyage voyage-3-large | [LOCAL-BLOCKED] | API only |
| Qdrant / Chroma / LanceDB / pgvector / FAISS | [LOCAL-OK] | self-host |

### C. Agent Theory (AT)

| 항목 | LOCAL 태그 | 비고 |
|---|---|---|
| ReAct / CoT / Plan-and-Execute / Voyager skill / MetaGPT SOP / Memory triad / FSM / Idempotency / Saga / Event Sourcing / Hexagonal / Bulkhead-CB / HITL / Reward hacking 방지 | [LOCAL-OK] | 모두 패턴 |
| Reflexion (lesson decay 필수) | [LOCAL-OK] | SQLite append |
| Self-Verification | [LOCAL-OK] | 백테스트 결합 |
| ToT / GoT / LATS | [LOCAL-PARTIAL] | 비용/사례 부족 |
| AutoGPT / BabyAGI | [LOCAL-PARTIAL] | 의미 결과 못 냄 |
| Constitutional AI runtime self-critique | [LOCAL-OK] (prompt) | Huang 2024 한계 |
| Toolformer fine-tuning | [LOCAL-BLOCKED] | 사용자 불가 |

### D. Automation Runtime (AR)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Windows Task Scheduler / launchd / systemd timer | [LOCAL-OK] | |
| Claude Code `/loop` skill | [LOCAL-OK] | 세션 의존 |
| **Claude Code `/schedule` skill** | **[LOCAL-BLOCKED] + SaaS-FLAG** | remote agent |
| cron + pandas-market-calendars / exchange_calendars | [LOCAL-OK] | |
| Watchdog / FSEvents / inotify | [LOCAL-OK] | |
| Wake-on-LAN / powercfg / pmset | [LOCAL-OK] | |
| NSSM / LaunchDaemon / systemd service | [LOCAL-OK] | |
| filelock / portalocker / SQLite WAL / DuckDB | [LOCAL-OK] | |
| tenacity / pybreaker | [LOCAL-OK] | |
| structlog / loguru | [LOCAL-OK] | |
| OpenTelemetry GenAI semantic conventions | [LOCAL-OK] | spec experimental |
| Langfuse self-host | [LOCAL-OK] | MIT |
| Phoenix (Arize) self-host | [LOCAL-OK] | OTel 네이티브 |
| Helicone self-host | [LOCAL-OK] | proxy |
| **LangSmith** | **[LOCAL-BLOCKED] + SaaS-FLAG** | cloud lock-in |
| Prometheus + Grafana | [LOCAL-OK] | |
| **Datadog** | **[LOCAL-BLOCKED] + SaaS-FLAG** | agent + SaaS |
| Telegram bot | [LOCAL-PARTIAL] | 외부 서버 |
| Pushover | [LOCAL-PARTIAL] + SaaS-FLAG | 상용 |
| ntfy self-host | [LOCAL-OK] | |
| Apprise (라이브러리) | [LOCAL-OK] | 80+ 채널 추상화 |
| Gmail SMTP | [LOCAL-PARTIAL] | 2024-02 SPF/DKIM 강화 |
| 로컬 SMTP (postfix) | [LOCAL-OK] | |
| BurntToast / osascript / notify-send | [LOCAL-OK] | |
| sops + age | [LOCAL-OK] | YubiKey master |
| 1Password CLI | [LOCAL-PARTIAL] + SaaS-FLAG | vault SaaS |
| Windows Credential Manager / macOS Keychain / libsecret | [LOCAL-OK] | |
| age | [LOCAL-OK] | |
| firejail / bubblewrap / gVisor | [LOCAL-OK] | Linux |
| Job Object (Windows) | [LOCAL-PARTIAL] | CC 통합 미문서화 |
| Docker Desktop | [LOCAL-OK] | 라이선스 |
| Hyper-V / VMware / Parallels | [LOCAL-OK] | |
| Python venv | [LOCAL-OK] | |

### E. Evaluation (EM)

| 도구 | LOCAL 태그 | 비고 |
|---|---|---|
| AgentBench / GAIA / SWE-bench / WebArena / GPQA / MMLU-Pro | [LOCAL-OK] dataset / [LOCAL-PARTIAL] LLM API | |
| **τ-bench** (Sierra 2024) | [LOCAL-OK] | MIT, fork 권장 |
| DeepEval (core) | [LOCAL-OK] | dashboard [LOCAL-PARTIAL] |
| Promptfoo | [LOCAL-OK] | MIT, sqlite |
| Ragas | [LOCAL-OK] | Apache 2.0 |
| Giskard | [LOCAL-OK] | Apache 2.0 |
| OpenAI Evals | [LOCAL-PARTIAL] | registry local, API 호출 |
| Langfuse eval | [LOCAL-OK] | self-host |
| **LangSmith eval** | **[LOCAL-BLOCKED] + SaaS-FLAG** | cloud |
| G-Eval (logprob) | [LOCAL-PARTIAL] | Ollama logprob 가능 |
| Multi-judge | [LOCAL-PARTIAL] | 다중 API 비용 |
| mlfinlab / empyrical / pyfolio | [LOCAL-OK] | |
| Hypothesis (property test) | [LOCAL-OK] | |
| mutmut (mutation) | [LOCAL-OK] | |
| isolation forest / CUSUM | [LOCAL-OK] | sklearn |
| Slippage Tier 1-2 | [LOCAL-OK] | |
| Slippage Tier 3 (L2 book) | [LOCAL-PARTIAL] | 데이터 비쌈 |
| Latency 시뮬레이션 / Fill prob | [LOCAL-OK] | |
| Paper vs Live A/B | [LOCAL-OK] | broker paper API |

## 종합 분포

- [LOCAL-OK]: 약 110개
- [LOCAL-PARTIAL]: 약 18개
- [LOCAL-BLOCKED]: 약 12개 (모두 SaaS-FLAG)

## 자기 점검

### 1층위 — 모든 raw 항목 LOCAL 태그 부여 여부
- PI raw §A~H 8 영역 모두 LOCAL 태그 명시.
- LM raw §A~H 8 영역 모두 LOCAL 태그.
- AT raw 40+ 이론 항목 모두 LOCAL 태그.
- AR raw §A~H 8 영역 모두 LOCAL 태그.
- EM raw §A~I 9 영역 모두 LOCAL 태그.
- **누락 0건 확인**.

### 2층위 — PRD §2 기술 아키텍처 작성 시 적용 함의
1. [LOCAL-BLOCKED] 12개 모두 SaaS-FLAG 정책으로 차단 또는 read-only 한정.
2. [LOCAL-PARTIAL] 18개는 사용 시 노출 범위 명시 + 사용자 동의 + fallback 정책.
3. [LOCAL-OK] 110개가 시스템 backbone — 진입 시 첫 선택지.

### 3층위 — 매트릭스에서 빠뜨린 면적
- 시장 데이터 API (FMP, Polygon, Finnhub) LOCAL 태그 — round-03 (외부 연동) 후보.
- 브로커 API (KIS, 키움, Alpaca, IBKR) LOCAL 태그 — round-03 후보.
- 한국 자본시장법·SEC 자율 매매 신고·세무 자동화 — round-04 후보.
- Plugin marketplace 외부 의존 — round-02b 후보.
