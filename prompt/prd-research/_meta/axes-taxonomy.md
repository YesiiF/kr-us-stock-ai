# 조사 축 분류 체계 (Axes Taxonomy)

각 조사 차수는 자체 축 ID(A1, A2, …)를 사용하나, **차수 간 비교를 위해 canonical 축 매핑**을 둔다.
새 조사가 들어올 때 frontmatter의 `canonical_axis` 필드를 이 표에서 선택한다.

## Canonical Axes (전 차수 공통, 확장 가능)

### 운영·아키텍처 (round-01에서 도입)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `local-architecture` | 로컬 실행 아키텍처 | orchestration·런타임·실행 경계 |
| `orchestration` | 에이전트 오케스트레이션 | sub-agent·skill·command·hook 조합 |
| `pipeline-unit` | 파이프라인 기본 단위 | 태스크 / 세션 / 프롬프트 체인 |
| `branching-recovery` | 분기·반복·실패 복구 | 결정성 분기·재시도·롤백 |
| `data-persistence-sot` | 데이터·SOT 영속 | SQLite / DuckDB+Parquet / YAML 분리 |
| `claudemd-hierarchy` | CLAUDE.md 계층 | 단일 vs 계층 분할·import 패턴 |
| `hooks-mapping` | Hook 이벤트 매핑 | SessionStart/PreToolUse 등 도메인 매핑 |
| `multi-teammate` | 멀티 sub-agent 격리·통합 | 컨텍스트 격리·결과 통합·동시 쓰기 |
| `auto-trigger` | 자동 트리거·스케줄 | loop/schedule skill + OS 스케줄러 |
| `llm-api-choices` | LLM·외부 API 선택지 | Opus/Sonnet/Haiku·로컬 LLM·외부 데이터 API |
| `external-data-infra` | 외부 데이터 인프라 | 가격·뉴스·공시 소스, 캐시·스토리지 |
| `alternative-tools` | 대안 도구 비교 | backtrader·vectorbt·zipline·Lean·Nautilus 등 |
| `scenario-landscape` | 시나리오 지형도 | 자동화 대상 작업 유형·복잡도 |
| `scenario-card` | 시나리오 카드 | 단일 시나리오의 입·처리·산·게이트 |
| `requirements` | 시나리오 요구사항 | 공통·충돌·시점 의존성 |
| `persona` | 사용자 페르소나 | 파워 유저 / 일반 사용자 |
| `user-journey` | 사용자 여정·마찰 | 설치~확장 단계별 이탈 위험 |
| `complexity-tolerance` | 수용 가능 복잡도 | CLAUDE.md 편집·Hook 작성 등 수용 한계 |
| `component-mapping` | 표면 / 내부 매핑 | 사용자 인지 표면 vs 내부 구성 |
| `safety-gates` | 안전 게이트·L 레벨 | L0~L4 자동화 신뢰 모델, 인간 승인 |
| `auditability` | 감사 가능성 | trace_id·rationale·decision log |
| `permissions-security` | 권한·시크릿 | 키체인·`.env`·시크릿 필터 Hook |
| `failure-recovery` | 실패 복구·서킷브레이커 | 폴백·재시도 예산·heartbeat·panic |
| `observability` | 관찰가능성 | 메트릭·로그·대시보드·자동 리포트 |
| `cost-tokens` | 토큰·비용 | 일일 소비 견적·캐싱·모델 라우팅 |
| `maintenance` | 유지보수 부담 | 업데이트 영향·비대화·디버깅 |
| `scaling-limits` | 확장 한계·병목 | 종목 수·빈도·동시성 |
| `cc-limits` | Claude Code 실제 한계 | context window·hook·MCP·/fork 사양 |
| `legal-regulatory` | 법·세무·규제 | 자본시장법·SEC·자동매매 등록 의무 |
| `disaster-recovery` | 재해 복구·이전성 | PC 교체·백업·복구 |

### 플랫폼·기술 (round-02에서 도입)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `skill-system` | Skill 시스템 내부 | SKILL.md frontmatter·invocation·budget·lifecycle |
| `mcp-transport` | MCP transport·timeout·streaming | stdio / HTTP / SSE / WebSocket, 재연결 정책 |
| `context-compaction` | Context window·compaction·세션 영속 | auto-compaction 임계·microcompact·`/compact` focus·세션 resume |
| `sandbox-permissions` | Sandbox·OS-level 격리 | bwrap / sandbox-exec / AppContainer / Job Object / firejail |
| `model-pricing` | Anthropic 단가·한도·cache 할인 | Opus/Sonnet/Haiku 단가, Max 한도, 1M context 조건 |
| `local-llm-inference` | 로컬 LLM 추론 엔진 | vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM |
| `local-llm-models` | 로컬 LLM 후보 모델 SOTA | Llama / Qwen / DeepSeek / GLM / Mistral / Gemma 비교 |
| `model-quantization` | 양자화 정확도·VRAM | Q4/Q5/Q8/AWQ/GPTQ 영향 |
| `tool-calling-paradigms` | 도구·함수호출 패러다임 | Anthropic tool_use / OpenAI function calling / Gemini / strict JSON |
| `structured-output` | 구조화 출력 안정성 | JSON mode·schema strict·constrained decoding·Pydantic/Instructor/BAML |
| `model-routing` | 모델 라우팅 정책 | RouteLLM / LiteLLM / Portkey / Martian, 3-tier mix |
| `prompt-caching` | Prompt caching 전략 | Anthropic ephemeral cache·TTL·hit ratio 최적화 |
| `embedding-rag` | 임베딩·RAG 스택 (로컬) | 임베딩 모델 + 벡터 DB 단일 PC 적합성 |

### 에이전트 이론 (round-02에서 도입)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `agent-paradigms` | 에이전트 추론 패러다임 | ReAct·CoT·ToT·GoT·LATS·Self-Consistency·Self-Refine·Self-Verification |
| `planning-reflection` | 플래닝·리플렉션 | Plan-and-Execute·Reflexion·Voyager skill library·AutoGPT/BabyAGI 회고 |
| `multi-agent-patterns` | 멀티에이전트 협업 패턴 | CAMEL·Debate·AutoGen·MetaGPT·SoM·CAI·Swarm vs Hierarchical |
| `memory-architecture` | 메모리 architectures | Working/Episodic/Semantic 구분·MemGPT/Letta·Generative Agents·RAG vs SQL vs in-context·Hierarchical Summarization |
| `tool-learning-theory` | 도구 학습·발견 이론 | Toolformer·Gorilla·ToolLLM·도구 stage framing |
| `determinism-reproducibility` | 결정성·재현성 이론 | LLM 비결정성 source·Idempotency·Structured layer·Saga compensation |
| `classical-automation-principles` | 자동화 고전 원칙 | Unix philosophy·FSM·Bulkhead·Circuit Breaker·Event Sourcing/CQRS·Hexagonal |
| `safety-alignment-theory` | 안전·정렬 이론 | Constitutional AI·Process supervision·HITL·Reward hacking/Goodhart |

### 자동화 런타임 (round-02에서 도입)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `scheduling-trigger` | 트리거·스케줄링 | Windows Task Scheduler·launchd·systemd timer·`/loop`·`/schedule`·시장 시간 인식 |
| `process-persistence` | 프로세스·영속 실행 | 세션 영속·background·daemon/service·PID lock·휴면 복구 |
| `file-locking-concurrency` | 파일 락·동시성 | filelock·portalocker·SQLite WAL/DuckDB·SOT 단일 쓰기·atomic write |
| `notification-alerts` | 알림·모니터링 채널 | Telegram·Pushover·ntfy self-host·Apprise·SMTP·TTS·우선순위·dedup·muting |

### 평가·검증 (round-02에서 도입)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `agent-benchmarks` | 에이전트 벤치마크 | AgentBench·GAIA·SWE-bench Verified·τ-bench·WebArena·GPQA/MMLU-Pro·contamination |
| `llm-eval-frameworks` | LLM 출력 평가 프레임워크 | DeepEval·Promptfoo·Ragas·Giskard·OpenAI Evals·LangSmith/Langfuse |
| `llm-as-judge` | LLM-as-Judge 방법론 | G-Eval·Pairwise·Self-calibration(pACS)·Judge bias·Multi-judge Cohen's κ |
| `trading-stat-foundations` | 트레이딩 통계 기초 | IS/OOS·Walk-forward·Purged K-Fold·CPCV·DSR·PSR·SPA |
| `trading-performance-metrics` | 트레이딩 성과 메트릭 | Sharpe/Sortino/Calmar·MaxDD/Ulcer·CVaR/EVT·MAE/MFE·turnover·regime별 |
| `paper-to-live-validation` | Paper-to-Live 정합성 | Slippage 모델·Latency·Fill prob·A/B 병행·PnL attribution·게이트 정량화 |
| `system-regression-test` | 시스템 회귀 테스트 | unit/integration/scenario/reproducibility/property/mutation/schema rate |
| `user-trust-metrics` | 사용자 신뢰 메트릭 | L 레벨 승급 게이트·Brier·calibration·개입률·anomaly detection |
| `evaluation-meta-cost` | 평가 메타 (비용·시간) | Judge 토큰 비용·휴먼 라벨링 시간·평가 데이터 신선도 |

### 코딩·구현 (round-03에서 도입)

#### Workflow Script layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `workflow-script-style` | workflow.md 스타일 spectrum | Declarative (intent + exit) vs Procedural (step + agent + I/O + verification) |
| `task-definition-format` | Task 정의 포맷 | goal-manifest vs ordered-step + 의존성 표현 + fork/join marker |
| `exit-criteria-evaluation` | Exit criteria 평가 | predicate vocabulary (produced/covers/quantitatively/consistent_with/human_attested) + Pydantic/Python evaluator |
| `workflow-orchestrator-split` | Orchestrator–workflow split rule | CLAUDE.md (정책) vs workflow.md (목표) 경계, autonomy bounds |

#### Orchestration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `orchestration-pattern` | 오케스트레이션 패턴 (Claude Code 제약 기준) | Centralized (R02-AT-A3 5/5) vs file-mediated swarm — direct agent messaging 불가 |
| `subagent-isolation-strategy` | Subagent 격리 전략 | `isolation: worktree` vs `context: fork` + nested 불가 + 단방향 회신 |
| `task-graph-runner` | Task graph 실행기 | claim-based pull + dependency resolution + 3-source completion verification |
| `fork-session-usage` | `/fork-session` 사용 패턴 | 시나리오 분기 + 결과 회수 (file polling) + parent 불변 |

#### Skills & Hooks layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `skill-catalog-strategy` | Skill 카탈로그 전략 | General-purpose vs Workflow-specific + 4-Layer hybrid |
| `skill-listing-budget` | Skill listing budget 관리 | 1% (~2K @200K context) 한계 + `paths:` 스코핑 + description 1,536 char cap |
| `hook-event-mapping-domain` | Hook event domain 매핑 | 트레이딩 도메인 hook 17개 매핑 + exit 2 강제 + 30s timeout |
| `slash-command-design` | Slash command 디자인 | command-as-workflow-entry + argument-hint + allowed-tools 좁히기 |

#### Verification layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `verification-layer` | 5계층 검증 분류 | V0 Existence / V1 Schema / V2 Property / V3 Semantic / V4 Judge / V5 Regression |
| `blast-radius-classification` | Blast-radius 분류 | BR-5 (실주문) / BR-4 (decision) / BR-3 (screener) / BR-2 (summary) / BR-1 (cache) |
| `judge-bias-controls` | Judge bias 통제 | self-preference / position / verbosity / multi-judge κ 회피 |

#### State & Recovery layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `state-file-schema` | SOT 파일 스키마 | state.yaml + outputs/ + checkpoints/ + JSONL journal + Parquet tick-cache + dedup.sqlite |
| `fsm-transitions-declaration` | FSM transition 선언 | transitions.yaml + guards + forbidden + Saga compensation |
| `saga-compensation-trading` | 트레이딩 Saga 보상 | 부분 복구 수용 + 슬리피지 한계 인정 + HITL escalation |
| `client-side-idempotency-dedup` | 클라이언트 측 idempotency | broker idempotency 미지원 → SQLite WAL 5초 윈도우 + deterministic key |

#### 메타 패턴 (5 영역 공통)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `hybrid-layered-architecture` | 4-Layer 하이브리드 메타 패턴 | "검증된 인프라 (고전 5 패턴) 위에 modern agentic" — R02-AT-A7 §5. WS/OC/SH/VQ/SR 5 영역 모두 독립 재발견 |

### 외부 연동 (round-04에서 도입)

#### Broker Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `broker-mcp-vs-vendor-lib` | Broker 통합 방식 | stdio MCP wrapper vs vendor library direct import. 6 broker 표준 ABI |
| `broker-idempotency-matrix` | Broker idempotency 매트릭스 | Native (Alpaca) vs 클라이언트 dedup (KIS/키움/LS/IBKR) — R03-SR-A7 |
| `broker-brackets-oco-matrix` | Brackets/OCO/stop-loss 매트릭스 | Alpaca/IBKR native vs KIS/키움/LS 클라이언트 시뮬 (R03-SR-A6 Saga) |
| `broker-token-refresh` | Broker 인증·토큰 갱신 | KIS 24h / Alpaca none / IBKR daily restart / LS 익일 07:00 |
| `mcp-supervisor` | Stdio MCP 재연결 supervisor | R02-PI-A6 no auto-reconnect 보완 |
| `hitl-broker-integration` | HITL 3대 절대 + broker integration | R02-AT-A8 + R03-VQ-A5 broker layer 매핑 |

#### Data Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `data-source-survey` | 시장 데이터 source matrix | 30+ source (KR DART/KRX/PyKRX/ECOS + US SEC/FMP/Polygon/Finnhub/yfinance + FRED 등) |
| `data-caching-strategy` | Heavy cache vs On-demand | Parquet/SQLite 영속 vs API live call |
| `data-rate-limit-budget` | Rate limit budget 매트릭스 | SEC 10/s ban / FRED 2/s / AV 25/day / Polygon unlimited |
| `data-replay-sourcing` | 4 시나리오 replay sourcing | GFC/COVID/2022/2024-08 데이터 sourcing |

#### LLM Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `subscription-cli-catalog` | Subscription CLI catalog | Anthropic Claude Code / OpenAI Codex CLI / Gemini CLI / aider |
| `multi-llm-cli-bypass` | Multi-LLM CLI 우회 호출 | Claude Code → 외부 CLI Bash subprocess / MCP / 공식 plugin (codex-plugin-cc) |
| `local-llm-judge-role` | 로컬 LLM judge 역할 | Qwen3-32B / Llama 3.1 70B local — R03-VQ-A6 family 분리 |
| `llm-role-mapping-domain` | LLM 역할 매핑 (per task per BR) | Anthropic main / Codex review / Qwen3 judge / Llama multi-judge |
| `gemini-tos-escalation` | Gemini ToS 위반 escalation | Google 2026-04 enforcement → 옵션 A 차단 결정 |

#### Auth & Security layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `secret-inventory` | 8 시크릿 inventory | KIS / Alpaca / IBKR / OAuth × 2 / Anthropic / Telegram (T1-T3 등급) |
| `sops-age-yubikey` | sops + age + YubiKey 2부 (T1) | 정적·고가치 시크릿 중앙화 + DR 우수 |
| `os-keychain-cross-platform` | OS keyring (Win/macOS/Linux) | T2/T3 동적·저가치 분산 |
| `hybrid-secret-storage` | Hybrid secret storage | T1 sops + T2/T3 keyring (1인 운영자 최적) |
| `token-rotation-matrix` | Token rotation 매트릭스 | KIS 24h auto / Alpaca manual quarter / OAuth 30d sliding |
| `emergency-revoke-runbook` | 5분 응급 revoke runbook | leak 감지 → kill switch → revoke → 새 키 → smoke test |
| `output-secret-filter-extension` | output_secret_filter.py 확장 | +8 broker 패턴, entropy gate, 25+ → 33+ |
| `dr-rpo-rto-secret` | DR RPO 5m / RTO 30m (시크릿) | YubiKey #2 + sops + 분기 mock drill |

#### Observability & Notification layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `metric-inventory-trading` | 36 metric inventory | LLM(10) + Workflow(8) + Trading(10) + Infra(8) |
| `langfuse-self-host` | Langfuse v3 self-host (6 컨테이너) | Postgres+Clickhouse+Redis+MinIO ~14GB RAM peak |
| `prometheus-grafana-self-host` | Prometheus + Grafana + Alertmanager | OSS, ~600MB light |
| `loki-log-aggregation` | Loki + Promtail JSONL 통합 검색 | run_id/task_id/agent label |
| `telegram-bot-standalone` | python-telegram-bot v21 standalone | MCP 우회, HITL 2nd channel |
| `desktop-notification-cross-platform` | win11toast / pync / notify-send | HITL 3rd channel |
| `sqlite-html-dashboard` | SQLite + jinja2 + matplotlib HTML | 1인 PC minimal |
| `hitl-multi-channel` | HITL channel 4단계 다중화 | Claude permission + Telegram + Desktop + SMTP |
| `obs-stack-comparison` | Full vs Minimal vs Hybrid 비교 | 1인 16-32GB PC 적합 평가 |

#### 메타 (round-04 신규)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `local-blocked-policy` | LOCAL-BLOCKED-POLICY (신규 카테고리) | vendor ToS 위반 → 정책 차단 (Gemini CLI oauth-personal 2026-04 Google) |

## round-01 축 ID → canonical 매핑

| teammate | round-01 ID | round-01 이름 | canonical_axis |
|---|---|---|---|
| WA | A1 | 파이프라인 기본 단위 | `pipeline-unit` |
| WA | A2 | 분기·반복·실패 복구 | `branching-recovery` |
| WA | A3 | SOT·상태 저장 | `data-persistence-sot` |
| WA | A4 | CLAUDE.md 계층 | `claudemd-hierarchy` |
| WA | A5 | Hooks 매핑 | `hooks-mapping` |
| WA | A6 | 멀티 Teammate 실행 | `multi-teammate` |
| WA | A7 | Claude Code 실제 한계 | `cc-limits` |
| SE | A1 | 시나리오 지형도 (A/B) | `scenario-landscape` |
| SE | A2 | 대안 도구 비교 | `alternative-tools` |
| SE | A3 | 외부 데이터 인프라 | `external-data-infra` |
| SE | A4 | 시나리오 카드 | `scenario-card` |
| SE | A5 | 공통·충돌 요구사항 | `requirements` |
| OA | A1 | 페르소나 (파워 유저) | `persona` |
| OA | A2 | 페르소나 (일반 사용자) | `persona` |
| OA | A3 | 사용자 여정·마찰·수용 복잡도 | `user-journey` / `complexity-tolerance` |
| OA | A4 | 표면/내부 매핑 | `component-mapping` |
| OA | A5 | 안전 게이트·감사 | `safety-gates` / `auditability` |
| SS | A1 | 토큰·비용 | `cost-tokens` |
| SS | A2 | 유지보수 부담 | `maintenance` |
| SS | A3 | 확장 한계 | `scaling-limits` |
| SS | A4 | 관찰가능성 | `observability` |
| SS | A5 | 실패 복구 | `failure-recovery` |
| SS | A6 | Anti-pattern | (메타) `safety-gates` / `auditability` 등 다축 |

## round-02 축 ID → canonical 매핑

round-02는 기술·이론 축 심층조사. 5 teammate × 8~9 axis. 각 teammate는 내부에서 상충하는 2개 branch를 동시 실행한 산출이다.

| teammate | round-02 ID | round-02 이름 | canonical_axis |
|---|---|---|---|
| PI | A1 | Hooks 시스템 (29종 카탈로그) | `hooks-mapping` |
| PI | A2 | Sub-agent / Teammate / `/fork` / Worktree 격리 | `multi-teammate` |
| PI | A3 | CLAUDE.md 계층 + import (5 hop) | `claudemd-hierarchy` |
| PI | A4 | `.claude/` settings 우선순위·permissions | `permissions-security` |
| PI | A5 | Skill system (frontmatter·budget·lifecycle) | `skill-system` |
| PI | A6 | MCP 서버 통신 (4 transport·재연결·SaaS connector) | `mcp-transport` |
| PI | A7 | Context window·Compaction (150K threshold) | `context-compaction` |
| PI | A8 | Permission·Sandbox (OS-level) | `sandbox-permissions` |
| LM | A1 | Claude 모델군 단가·한도·1M context | `model-pricing` |
| LM | A2 | 로컬 LLM 추론 엔진 (vLLM/llama.cpp/Ollama/MLX) | `local-llm-inference` |
| LM | A3 | 로컬 LLM 후보 SOTA (Llama/Qwen/GLM/DeepSeek) | `local-llm-models` |
| LM | A4 | Tool calling 패러다임 + parallel 실패율 | `tool-calling-paradigms` |
| LM | A5 | Structured output 안정성 (XGrammar/Instructor/BAML) | `structured-output` |
| LM | A6 | 모델 라우팅 (RouteLLM/LiteLLM, 3-tier mix) | `model-routing` |
| LM | A7 | Prompt caching 전략 (5분 TTL) | `prompt-caching` |
| LM | A8 | Embedding·RAG 스택 (BGE-M3·LanceDB/Qdrant) | `embedding-rag` |
| AT | A1 | 에이전트 추론 패러다임 (ReAct/CoT/ToT/LATS) | `agent-paradigms` |
| AT | A2 | 플래닝·리플렉션 (Plan-Execute/Reflexion/Voyager) | `planning-reflection` |
| AT | A3 | 멀티에이전트 협업 (CAMEL/Debate/AutoGen/MetaGPT) | `multi-agent-patterns` |
| AT | A4 | 메모리 architectures (triad/MemGPT/RAG vs SQL) | `memory-architecture` |
| AT | A5 | 도구 학습·발견 이론 (Toolformer/Gorilla) | `tool-learning-theory` |
| AT | A6 | 결정성·재현성 (LLM 비결정성/Idempotency/Saga) | `determinism-reproducibility` |
| AT | A7 | 자동화 고전 원칙 (Unix/FSM/Bulkhead/ES/Hexagonal) | `classical-automation-principles` |
| AT | A8 | 안전·정렬 이론 (CAI/HITL/Reward hacking) | `safety-alignment-theory` |
| AR | A1 | 자동화 트리거·스케줄링 (Task Scheduler/launchd/`/loop`/`/schedule`) | `scheduling-trigger` |
| AR | A2 | 프로세스 모델·영속 실행 (daemon/service/PID lock) | `process-persistence` |
| AR | A3 | 샌드박싱·권한 (OS-level) | `sandbox-permissions` |
| AR | A4 | 파일 락·동시성 (filelock/portalocker/WAL) | `file-locking-concurrency` |
| AR | A5 | 실패 복구·서킷 브레이커 (tenacity/pybreaker/saga/DLQ/kill-switch) | `failure-recovery` |
| AR | A6 | 관측가능성 (structured log·OTel GenAI·Langfuse) | `observability` |
| AR | A7 | 모니터링·알림 채널 (Telegram/ntfy/Apprise) | `notification-alerts` |
| AR | A8 | 재해복구·이전성 (RPO 5m/RTO 30m·sops/age) | `disaster-recovery` |
| EM | A1 | 에이전트 벤치마크 (AgentBench/GAIA/SWE-bench/τ-bench) | `agent-benchmarks` |
| EM | A2 | LLM 출력 평가 프레임워크 (DeepEval/Promptfoo/Langfuse) | `llm-eval-frameworks` |
| EM | A3 | LLM-as-Judge (G-Eval/Pairwise/pACS/Judge bias) | `llm-as-judge` |
| EM | A4 | 트레이딩 통계 기초 (CPCV/DSR/PSR/SPA) | `trading-stat-foundations` |
| EM | A5 | 트레이딩 성과 메트릭 (Sharpe/CVaR/MAE-MFE/regime) | `trading-performance-metrics` |
| EM | A6 | Paper-to-Live 정합성 (slippage Tier/A/B/attribution) | `paper-to-live-validation` |
| EM | A7 | 시스템 회귀 테스트 (unit/integration/property/mutation/schema rate) | `system-regression-test` |
| EM | A8 | 사용자 신뢰 메트릭 (L0~L3 게이트·Brier·anomaly) | `user-trust-metrics` |
| EM | A9 | 평가 메타 (judge 비용·휴먼 라벨·신선도) | `evaluation-meta-cost` |

## round-03 축 ID → canonical 매핑

round-03 은 코딩·구현 기술 축 심층조사. 5 teammate × 7-8 axis. 각 teammate 는 상충하는 2개 branch (실행 접근) 동시 실행 산출.

| teammate | round-03 ID | round-03 이름 | canonical_axis |
|---|---|---|---|
| WS | A1 | Workflow.md 스타일 spectrum (Declarative vs Procedural) | `workflow-script-style` |
| WS | A2 | Task 정의·의존성·fork/join 표현 | `task-definition-format` |
| WS | A3 | Exit criteria + verification predicates | `exit-criteria-evaluation` |
| WS | A4 | Orchestrator role + CLAUDE.md/workflow.md split | `workflow-orchestrator-split` |
| WS | A5 | 구현 복잡도 비교 (1.1 vs 1.2) | `pipeline-unit` (다축) |
| WS | A6 | 한계·반증 사례 (silent failure modes) | `safety-gates` (다축) |
| WS | A7 | Hybrid 패턴 H-1/H-2/H-3 | `hybrid-layered-architecture` |
| OC | A1 | 오케스트레이션 패턴 (Centralized vs Distributed) | `orchestration-pattern` |
| OC | A2 | Subagent 디스패치·격리 전략 | `subagent-isolation-strategy` |
| OC | A3 | Task Management System (claim-pull / 3-source 검증) | `task-graph-runner` |
| OC | A4 | `/fork-session` 시나리오 분기 + 결과 회수 | `fork-session-usage` |
| OC | A5 | Agent Teams 활용 + EXPERIMENTAL 한계 | `multi-teammate` |
| OC | A6 | SOT writer 정책 + file-mediated handoff | `data-persistence-sot` (다축) |
| OC | A7 | 4-Layer 하이브리드 아키텍처 | `hybrid-layered-architecture` |
| SH | A1 | Skill 카탈로그 (general 20 vs specific 24) | `skill-catalog-strategy` |
| SH | A2 | SKILL.md frontmatter 디자인 | `skill-system` |
| SH | A3 | Listing budget 관리 | `skill-listing-budget` |
| SH | A4 | Hook event 매핑 + script sketch | `hook-event-mapping-domain` |
| SH | A5 | Hook chain 패턴 (in-script vs file-touch) | `hooks-mapping` (다축) |
| SH | A6 | Custom slash command 디자인 | `slash-command-design` |
| SH | A7 | 4-Layer hybrid + DNA inheritance | `hybrid-layered-architecture` |
| VQ | A1 | 5계층 검증 분류 (V0-V5) | `verification-layer` |
| VQ | A2 | Blast-radius 분류 (BR-1 to BR-5) | `blast-radius-classification` |
| VQ | A3 | Strict 정책 구현 | `verification-layer` (다축) |
| VQ | A4 | Selective 정책 + sampling judge | `verification-layer` (다축) |
| VQ | A5 | HITL + circuit breaker + kill-switch | `safety-alignment-theory` (다축) |
| VQ | A6 | Judge bias 통제 + 로컬 Qwen3 대안 | `judge-bias-controls` |
| VQ | A7 | Workflow-level + regression | `system-regression-test` |
| VQ | A8 | 비용·FP/FN + Risk-proportional hybrid | `hybrid-layered-architecture` |
| SR | A1 | SOT 스키마 (state.yaml + outputs + checkpoints) | `state-file-schema` |
| SR | A2 | 3-매체 분리 (file/SQLite/Parquet) | `data-persistence-sot` (다축) |
| SR | A3 | File-based state (5.1) | `state-file-schema` (다축) |
| SR | A4 | Structured FSM (5.2 + transitions.yaml) | `fsm-transitions-declaration` |
| SR | A5 | Resume from disk + integrity check | `failure-recovery` (다축) |
| SR | A6 | Saga compensation + idempotency | `saga-compensation-trading` |
| SR | A7 | KIS SQLite dedup + circuit breakers | `client-side-idempotency-dedup` |
| SR | A8 | Hybrid control/data plane + AgenticWorkflow inheritance | `hybrid-layered-architecture` |

## 차수 추가 시 규칙

1. 새 차수는 자체 축 ID(A1, A2, …)를 가질 수 있음.
2. 새 축이 canonical에 없으면 본 파일에 추가 후 round 폴더로 진행.
3. 동일 canonical을 다루는 새 차수 산출은 cross-round digest 가능(`_meta/cross-round/` 추후 추가).

## round-04 축 ID → canonical 매핑

round-04 는 외부 연동 기술 축 심층조사. 5 teammate × 5-9 axis = 34 digest.

| teammate | round-04 ID | round-04 이름 | canonical_axis |
|---|---|---|---|
| BI | A1 | 6 Broker Survey | `external-data-infra` (다축) |
| BI | A2 | Branch 1.1 stdio MCP wrapper | `broker-mcp-vs-vendor-lib` |
| BI | A3 | Branch 1.2 vendor library direct | `broker-mcp-vs-vendor-lib` (다축) |
| BI | A4 | Idempotency 매트릭스 + dedup integration | `broker-idempotency-matrix` |
| BI | A5 | Brackets/OCO/stop-loss 매트릭스 | `broker-brackets-oco-matrix` |
| BI | A6 | stdio MCP supervisor + 실패 복구 | `mcp-supervisor` + `failure-recovery` |
| BI | A7 | HITL broker integration | `hitl-broker-integration` |
| DI | A1 | Source matrix (30+ KR/US/macro) | `data-source-survey` |
| DI | A2 | Branch 2.1 Heavy cache | `data-caching-strategy` |
| DI | A3 | Branch 2.2 On-demand | `data-caching-strategy` (다축) |
| DI | A4 | Rate limit + 비용 매트릭스 | `data-rate-limit-budget` |
| DI | A5 | 4 시나리오 replay sourcing | `data-replay-sourcing` |
| LI | A1 | Subscription CLI catalog (2026-05) | `subscription-cli-catalog` |
| LI | A2 | Branch 3.1 Multi-LLM CLI 우회 | `multi-llm-cli-bypass` |
| LI | A3 | Branch 3.2 Anthropic + 로컬 LLM | `local-llm-judge-role` + `llm-role-mapping-domain` |
| LI | A4 | **Gemini ToS escalation (옵션 A 채택)** | **`gemini-tos-escalation`** + `local-blocked-policy` |
| LI | A5 | LLM 역할 매핑 | `llm-role-mapping-domain` |
| AI | A1 | 시크릿 inventory (8) | `secret-inventory` |
| AI | A2 | Branch 4.1 sops + age + YubiKey | `sops-age-yubikey` |
| AI | A3 | Branch 4.2 OS keychain | `os-keychain-cross-platform` |
| AI | A4 | Hybrid (T1 sops / T2-3 keyring) | `hybrid-secret-storage` |
| AI | A5 | Token rotation 매트릭스 | `token-rotation-matrix` |
| AI | A6 | 5분 응급 revoke runbook | `emergency-revoke-runbook` |
| AI | A7 | output_secret_filter.py 확장 | `output-secret-filter-extension` |
| AI | A8 | DR RPO 5m / RTO 30m | `dr-rpo-rto-secret` |
| OI | A1 | 36 metric inventory | `metric-inventory-trading` |
| OI | A2 | Branch 5.1 Langfuse self-host | `langfuse-self-host` |
| OI | A3 | Prometheus + Grafana + Alertmanager | `prometheus-grafana-self-host` |
| OI | A4 | Loki + Promtail | `loki-log-aggregation` |
| OI | A5 | Branch 5.2 Minimal (file + SQLite + HTML) | `sqlite-html-dashboard` |
| OI | A6 | Telegram bot standalone (MCP 우회) | `telegram-bot-standalone` |
| OI | A7 | Desktop notification cross-platform | `desktop-notification-cross-platform` |
| OI | A8 | HITL multi-channel 4단계 | `hitl-multi-channel` |
| OI | A9 | 5.1 vs 5.2 비교 + 1인 PC Hybrid | `obs-stack-comparison` |

## 변경 이력

- 2026-05-17: 초기 작성 (round-01 매핑 포함).
- 2026-05-17: round-02 매핑 추가. 신규 canonical 30개 도입 (플랫폼·기술 13 / 에이전트 이론 8 / 자동화 런타임 4 / 평가·검증 9 + `sandbox-permissions` 중복 1). round-01의 `permissions-security`와 round-02의 `sandbox-permissions`는 분리 유지 (전자는 시크릿·키체인, 후자는 OS-level 격리).
- 2026-05-19: round-03 매핑 추가. 신규 canonical 18개 도입 (코딩·구현 카테고리: Workflow Script 4 / Orchestration 4 / Skills & Hooks 4 / Verification 3 / State & Recovery 4 + 메타 hybrid-layered-architecture 1 — 5 영역 공통 재발견). 5 신규 teammate (WS/OC/SH/VQ/SR). round-03 = "코딩·구현 기술 축" 재정의 (사용자 슬래시 시퀀스 결정), round-04 = "외부 연동" 시프트.
- 2026-05-19: round-04 매핑 추가. 신규 canonical 20개 도입 (외부 연동 카테고리: Broker 6 / Data 4 / LLM 5 / Auth 8 / Observability 9 + 메타 `local-blocked-policy` 1 — vendor ToS 위반 신규 카테고리). 5 신규 teammate (BI/DI/LI/AI/OI). **사용자 escalation 결정 — Gemini CLI oauth-personal 우회 = Google 2026-04 ToS 위반 발견 → 옵션 A 채택 (Codex add-on, Gemini 차단, round-05 Vertex AI 의지 변경 검토)**.
