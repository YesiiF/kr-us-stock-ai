---
id: final-research
round: integration
teammate: X
axis_id: X
axis_name: Final integration of rounds 01-04 (광범위 / 기술·이론 / 코딩·구현 / 외부 연동)
canonical_axis: scenario-landscape
kind: integration
inventory_type: final-research
covers_teammates: [WA, SE, OA, SS, PI, LM, AT, AR, EM, WS, OC, SH, VQ, SR, BI, DI, LI, AI, OI]
item_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-01 (광범위) + Round-02 (기술·이론) + Round-03 (코딩·구현) + Round-04 (외부 연동)
  의 모든 산출을 PRD 입력으로 사용할 단일 통합 문서로 무손실·추적가능·태그유지·상충보존
  원칙에 따라 통합. 본 문서가 PRD 제작의 최종 조사 결과 진입점.
sources:
  - prompt/prd-research/INDEX.md
  - prompt/prd-research/_meta/axes-taxonomy.md
  - prompt/prd-research/round-01/**
  - prompt/prd-research/round-02/**
  - prompt/prd-research/round-03/**
  - prompt/prd-research/round-04/**
linked:
  - R01-X-saas-flag-inventory
  - R01-X-assumptions-needed
  - R01-X-unverified-facts
  - R01-X-parking-lot-merged
  - R02-X-anchor-check
  - R02-X-saas-flag-inventory
  - R02-X-local-execution-matrix
  - R02-X-cross-round-fact-verification
  - R02-X-new-research-candidates
  - R03-X-anchor-check
  - R03-X-saas-flag-inventory
  - R03-X-local-execution-matrix
  - R03-X-axes-introduced
  - R03-X-phase234-synthesis
  - R04-X-anchor-check
  - R04-X-saas-flag-inventory
  - R04-X-local-execution-matrix
  - R04-X-axes-introduced
  - R04-X-phase234-synthesis
saas_flag: true
notes: |
  통합 원칙: (a) 무손실 — 각 차수·축의 핵심 선택지·근거·트레이드오프·반증 보존
  (b) 추적 가능 — 본문 인용에 원본 파일 경로 표기
  (c) 태그 유지 — 모든 선택지에 LOCAL-OK / LOCAL-PARTIAL / LOCAL-BLOCKED /
      LOCAL-BLOCKED-POLICY / LOCAL-HARDWARE / LOCAL-MEMORY-ONLY / LOCAL-OS 태그 유지
  (d) 상충 보존 — 차수·축 간 상충은 "해결된 척" 금지, 상충 블럭에 명시
  anchor ③ 정신 유지: 결론을 단정적으로 확정하지 않음. "권장 / default 후보"는
  사용자 승인 전에는 결정 아님.
---

# Final Research — PRD 제작 입력 통합 문서

> 한국 + 미국 주식 AI 투자 시스템 (로컬 Claude Code 기반 agentic workflow automation) 의
> PRD 제작을 위한 사전 조사 통합 문서. Round-01~04 의 모든 산출을 단일 진입점으로 통합.

## §0. 메타 — 통합 범위 + 원본 파일 + 작성 시점

### §0.1 통합 범위

| 차수 | 종류 | teammate | digest | crosscut | raw | meta |
|---|---|---|---|---|---|---|
| Round-01 | 광범위 (PRD 방향 도출용) | 4 (WA/SE/OA/SS) | 23 | 7 | 4 | 1 |
| Round-02 | 기술·이론 축 | 5 (PI/LM/AT/AR/EM) | 41 | 5 | 5 | 1 |
| Round-03 | 코딩·구현 기술 축 | 5 (WS/OC/SH/VQ/SR) | 37 | 5 | 5 | 1 |
| Round-04 | 외부 연동 기술 축 | 5 (BI/DI/LI/AI/OI) | 34 | 5 | 5 | 1 |
| `_meta/` | 공통 | — | — | 3 | — | — |
| `INDEX.md` | 진입점 | — | — | 1 | — | — |
| **합계** | | **19** | **135** | **26** | **19** | **4 + INDEX + 3** |

**총 파일**: 184 (digest 135 + crosscut 26 + raw 19 + meta yaml 4 + _meta/* 3 + INDEX.md 1 + 본 파일 1 후 = 185).

### §0.2 작성 시점

`2026-05-19` (round-04 적재 직후 통합).

### §0.3 원본 파일 목록 (요지)

상세 목록은 `INDEX.md` + 각 round `_round-meta.yaml` 참조. 본 통합에서 인용되는 핵심 진입점:

- **Round-01**: `R01-{WA,SE,OA,SS}-full.md` + `R01-X-{anchor-check, saas-flag-inventory, unverified-facts, assumptions-needed, parking-lot-merged}.md`
- **Round-02**: `R02-{PI,LM,AT,AR,EM}-full.md` + `R02-X-{anchor-check, saas-flag-inventory, local-execution-matrix, cross-round-fact-verification, new-research-candidates}.md`
- **Round-03**: `R03-{WS,OC,SH,VQ,SR}-full.md` + `R03-X-{anchor-check, saas-flag-inventory, local-execution-matrix, axes-introduced, phase234-synthesis}.md`
- **Round-04**: `R04-{BI,DI,LI,AI,OI}-full.md` + `R04-X-{anchor-check, saas-flag-inventory, local-execution-matrix, axes-introduced, phase234-synthesis}.md`

본문은 위 파일 경로를 인용할 때 `[R01-WA-A1]` 등 ID 표기로 줄여 사용한다.

### §0.4 ABSOLUTE ANCHOR 적용 종합

| Anchor | 상태 | 출처 |
|---|---|---|
| ① 품질 절대우선 | 4/4 라운드 위반 0건 | `R01-X-anchor-check`, `R02-X-anchor-check`, `R03-X-anchor-check`, `R04-X-anchor-check` |
| ② 로컬 실행 불변 | 4/4 위반 0건. 누적 16 SaaS-FLAG 차단 + 신규 `[LOCAL-BLOCKED-POLICY]` 카테고리 도입 (Gemini ToS) | 동상 |
| ③ 승인 후 산출 | 4/4 PRD.md 본문 미작성. 본 final-research.md 가 통합 진입점 (PRD 본문 아님) | 동상 |

### §0.5 통합 원칙

- **무손실**: 각 차수·축의 선택지·근거·트레이드오프·반증을 모두 반영 (요약 시 핵심 정량값 보존).
- **추적 가능**: 모든 통합 항목에 원본 ID 또는 파일 경로 인용.
- **태그 유지**: 모든 선택지에 LOCAL-* 태그 보존 (round-04 신규 `[LOCAL-BLOCKED-POLICY]` 포함).
- **상충 보존**: 차수·축 간 상충은 §4 에 명시 — "해결된 척" 금지.
- **anchor ③ 정신**: 결론을 단정적으로 확정하지 않는다. "권장 default" 표기는 사용자 승인 전이라는 점 분명.

---

## §1. 시스템 개요 (조사 기반)

### §1.1 만들 시스템

- **도메인**: 한국 (KOSPI / KOSDAQ / KONEX) + 미국 (NYSE / NASDAQ) 주식 AI 투자 시스템.
- **실행 환경**: 사용자의 **로컬 컴퓨터** 단일 PC (Windows 11 default 가정, macOS / Linux 호환 고려) — anchor ② 불변.
- **호스트**: AgenticWorkflow (Claude Code 기반 agentic workflow automation system) 의 **자식 시스템** — `soul.md §0` DNA 유전.
- **자율성**: L0 (Observe) → L1 (Suggest) → L2 (Approve) → L3 (Execute under HITL) ramp. **HITL 3대 절대 (주문 / 손절 / 사이즈) L3에서도 양보 불가** [`R02-AT-A8`, `R03-VQ-A5`].
- **워크플로우**: Research → Planning → Implementation 3단계 골격 (AgenticWorkflow 부모 표준).

### §1.2 핵심 아키텍처 후보 (4-Layer Hybrid)

`R03-OC-A7-hybrid-4layer.md` + `R03-SH-A7-hybrid-4layer.md`:

```
L1. Daemon layer       (NSSM/launchd/systemd 24/7) — 시장 모니터, idempotent 주문, 스케줄
L2. Orchestrator       (Centralized — workflow.md 단일 SOT writer)
L3. Specialist subagents (격리된 context, 결과 summary만 회수)
L4. /fork-session      (시나리오 분기, 결과 파일 회수 모더레이터)
```

근거: `R02-PI-A2` (subagent 격리), `R02-AR-A2` (process persistence), `R02-AT-A3` (Swarm 거부 — Centralized 4/5 합의).

### §1.3 SOT (Single Source of Truth)

`R03-SR-A8-hybrid-control-data.md`:

- **Control plane**: FSM (`transitions.yaml` + `state.yaml`) — Orchestrator/Team Lead 만 쓰기.
- **Data plane**: File (`outputs/`, `checkpoints/`, `journal/`, `tick-cache/`, `dlq/`, `dedup.sqlite`).
- **KIS dedup SQLite WAL 5초 윈도우** + deterministic key = `sha256(broker|workflow_id|task_id|attempt)` — NULL response = `InFlightUnknown` → HITL escalation [`R03-SR-A7`].

### §1.4 시나리오 후보 3종 (Balanced default 권장)

`R03-X-phase234-synthesis` + `R04-X-phase234-synthesis` 통합:

| 시나리오 | 코드량 | 기간 | 토큰 | 적합 조건 | LOCAL 운영 |
|---|---|---|---|---|---|
| **Full-Defensive** (3.A) | ~7500줄 | 8-12주 | +150-250% | 자본 ≥ ₩50M, 24/7, NUC obs 서버 보유 | 모든 self-host 풀스택 |
| **Balanced** (3.B) **권장 default** | ~4000줄 | 4-6주 | +30-50% | **자본 ₩10-50M, 1인 운영, 16-32GB RAM PC, KR+US EOD** | minimal stack + Prom light |
| **Rapid-Prototype** (3.C) | ~1400줄 | 1-2주 | +0-15% | 검증 / paper / 자본 < ₩10M | file-based only |

**참고**: 본 문서가 "Balanced default 권장" 표기를 유지하나, 이는 5 teammate 합의 (Phase 2 4관점 매트릭스 4/4) 결과의 정리이며 사용자 최종 결정은 PRD 진입 시 별도 승인 필요.

---

## §2. 축별 종합

### §2.1 광범위 축 (Round-01 일반)

`R01-{WA,SE,OA,SS}-full` 통합. 자세한 digest: `R01-WA-A1~A7`, `R01-SE-A1~A5`, `R01-OA-A1~A5`, `R01-SS-A1~A6`.

#### §2.1.1 WA (Workflow Architect) 핵심 선택지

| 축 | 선택지 (Branch A / Branch B / Hybrid) | 핵심 근거 | LOCAL 태그 |
|---|---|---|---|
| Pipeline 단위 [`R01-WA-A1`] | Workflow per ticker vs Workflow per phase vs Hybrid | per phase 추적성 ↑, per ticker 격리성 ↑ | [LOCAL-OK] |
| Branching · 복구 [`R01-WA-A2`] | retry-only / saga / FSM | retry는 비결정성 누적, FSM 의도 명시 | [LOCAL-OK] |
| SOT 영속 [`R01-WA-A3`] | File / SQLite / Hybrid (file control + SQLite data) | 가시성 (file) vs 트랜잭션 (SQLite) — round-03 SR 가 Hybrid 권장 | [LOCAL-OK] |
| CLAUDE.md 계층 [`R01-WA-A4`] | flat / nested 5-hop import | nested 가 토큰 효율 ↑, 메인 200 lines 미만 권장 [`R02-PI-A3`] | [LOCAL-OK] |
| Hooks 매핑 [`R01-WA-A5`] | command / http / mcp_tool | command default, exit-code 의미 검증됨 (1차 #5 verified) [`R02-PI-A1`] | [LOCAL-OK] |
| Multi-teammate [`R01-WA-A6`] | Single agent / 부모-자식 / Teammate (EXPERIMENTAL) | Teammate lead SPOF + EXPERIMENTAL → 24/7 backbone 금지 [`R02-PI-A2`] | [LOCAL-OK] (운영 backbone X) |
| CC 한계 [`R01-WA-A7`] | 1차 미해결 9개 → round-02 검증 5건 verified, 2건 partial, 2건 round-03+ | `R01-X-unverified-facts` (round-02 cross-update 완료) | — |

#### §2.1.2 SE (Scenario Explorer) — 5 시나리오 카드

`R01-SE-A4-scenario-cards.md`:
1. KOSPI 스윙 (3-30일)
2. US 옵션 만기 위주 (deferred — 본 PRD scope 외)
3. 한국 + 미국 종목 dual-screen EOD
4. 페이퍼 90일 검증 후 단계적 자율
5. 알람만 (L1 Suggest) — 신뢰 형성 단계

대안 도구 [`R01-SE-A2`]: QuantConnect cloud (BLOCKED, Lean CLI 로컬 OK), Hummingbot / OctoBot (도메인 외), n8n / Prefect (Prefect 로컬 self-host OK).

#### §2.1.3 OA (Operator Analyst) — 페르소나 + 안전 게이트

`R01-OA-A1`: 파워 유저 페르소나 (코딩·CLI 능숙).
`R01-OA-A2`: 일반 투자자 페르소나 (UI 마법사 필요).
`R01-OA-A3`: 사용자 journey (Stage 1 install → Stage 2 broker → Stage 3 paper → Stage 4 alarm-only → Stage 5 partial auto).
`R01-OA-A5`: 안전 게이트 — HITL / kill-switch / paper 90일 통과 / 일일 손실 한도.

#### §2.1.4 SS (Sustainability Strategist) — 운영·확장·관측

`R01-SS-A1-token-efficiency` / `A2-maintenance` / `A3-scaling-bottlenecks` / `A4-observability` / `A5-failure-recovery` / `A6-anti-patterns`:
- 일일 토큰 추측 Branch A 500k-1.2M / Branch B 200k-500k → round-02 LM A6 시나리오로 정정 ($21.55 Opus / $5.50 3-tier / $1.62 Local-heavy).
- 종목 수 100+ 시 컨텍스트 설계 부족 (round-02 PI-A5 listing budget 1% 검증으로 보강).
- SaaS 차단 카탈로그 11개 (QuantConnect / OctoBot Cloud / Hummingbot Cloud / Heroku / n8n Cloud / Pinecone / MotherDuck / Supabase / Grafana Cloud / GitHub Actions cron / `mcp__claude_ai_*`) — `R01-X-saas-flag-inventory`.

#### §2.1.5 1차 사용자 입력 필요 12항 [`R01-X-assumptions-needed`]

PRD 진입 전 자가진단 (Anthropic 플랜 / OS / PC 24h 가용성 / 브로커 / 빈도 / 종목 수 / 자본 규모 / 자율성 / 코딩 능력 / 시장 / LLM 병행 / 보관 기간). 미확보 시 default 가정 사용 + PRD §1 명시 의무.

### §2.2 기술·이론 축 (Round-02)

`R02-{PI,LM,AT,AR,EM}-full` 통합. digest 41개.

#### §2.2.1 PI (Platform-Internals) — Claude Code 사양

`R02-PI-A1~A8`:
- **A1 Hooks**: command/http/mcp_tool default **600s** timeout, prompt 30s, agent 60s. exit 0=JSON 파싱, **exit 1=silent ignore (Unix 반대 함정)**, **exit 2=blocking + stderr 피드백**. [LOCAL-OK].
- **A2 Subagent/Fork/Worktree**: 부모 history 미상속, 결과 summary만 회신. `/fork-session`=transcript 복제 + 새 session ID. EnterWorktree=git FS 격리. [LOCAL-OK].
- **A3 CLAUDE.md hierarchy**: 5-hop import, 메인 200 lines 미만 권장. [LOCAL-OK].
- **A4 Settings precedence**: `.claude/settings.json` 계층 merge. [LOCAL-OK].
- **A5 Skill system**: budget 1%, body 5K tokens/skill, 25K total cap. `paths:` 스코핑 강제. [LOCAL-OK].
- **A6 MCP transport**: 4 transport (stdio / streamable-HTTP / SSE deprecated / WebSocket). HTTP/SSE 자동 재연결 5회, **stdio 재연결 없음** [round-04 BI 가 supervisor 보완]. `MAX_MCP_OUTPUT_TOKENS` default 25000. [LOCAL-OK / HTTP·SSE LOCAL-PARTIAL].
- **A7 Context compaction**: auto-compact + PreCompact hook. 다세션 (KST EOD + EST EOD) 영향 — nested CLAUDE.md + skill body 손실 가능 → AgenticWorkflow `_context_lib.py` Knowledge Archive 패턴 권장. [LOCAL-OK].
- **A8 Sandbox**: bwrap (Linux) / sandbox-exec (macOS deprecated 주의) / Windows 미문서화. Python subprocess 우회 위험 — `block_destructive_commands.py` 확장 필수. [LOCAL-OK / Windows LOCAL-PARTIAL].

#### §2.2.2 LM (LLM Stack) — 모델·라우팅·캐시

`R02-LM-A1~A8`:
- **A1 Claude pricing**: Opus $5/$25, Sonnet $3/$15, Haiku $1/$5 per MTok (다수 출처 합의, partial verified — 공식 page 직접 검증 권고). Cache write 1.25×, cache read 0.10× (5분 TTL ephemeral, 1시간 옵션 2.0× write). [LOCAL-BLOCKED + SaaS-FLAG, 불가피].
- **A2 Local LLM inference**: vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM. [LOCAL-OK].
- **A3 Local LLM models**: Qwen3-32B (24GB VRAM 가능), Llama 3.3 70B (Q4 직렬화), Gemma 3 / Mistral Large. 405B / DeepSeek-V3 / GLM 4.5 large = [LOCAL-BLOCKED] 다중 H100급.
- **A4 Tool calling paradigms**: Anthropic parallel tool use 5-15% 실패율 → retry 필수. [LOCAL-BLOCKED + SaaS-FLAG].
- **A5 Structured output**: vLLM + XGrammar / llama.cpp + GBNF / Outlines / Instructor / BAML — [LOCAL-OK].
- **A6 Model routing**: LiteLLM / RouteLLM [LOCAL-OK self-host], Martian [LOCAL-BLOCKED + SaaS], Portkey [LOCAL-PARTIAL]. 시나리오 견적 4종 ($21.55 Opus / $5.50 3-tier / $1.62 Local-heavy / Hybrid).
- **A7 Prompt caching**: 5분 TTL, 90% 할인. round-04 OI 가 운영 메트릭 inventory 에 cache hit rate 포함.
- **A8 Embedding/RAG**: BGE-M3 / Nomic / E5 / Qwen3-embedding 8B / mxbai / NV-Embed-v2 [LOCAL-OK]. Voyage [LOCAL-BLOCKED]. Qdrant / Chroma / LanceDB / pgvector / FAISS [LOCAL-OK].

#### §2.2.3 AT (Agent Theory) — 오케스트레이션·메모리·안전

`R02-AT-A1~A8`:
- **A1 Paradigms**: ReAct / CoT / Plan-and-Execute / Voyager skill / Reflexion / Self-Verification — [LOCAL-OK]. ToT / GoT / LATS = [LOCAL-PARTIAL] 비용·사례 부족. AutoGPT / BabyAGI = [LOCAL-PARTIAL] 의미 결과 못 냄.
- **A2 Planning · Reflection**: Reflexion lesson decay 필수 (regime tag + 90일 decay + outcome-based weighting). [LOCAL-OK].
- **A3 Multi-agent patterns**: Centralized 4/5 합의. Swarm 거부 (4/5 reject). MetaGPT SOP / Generative Agents. [LOCAL-OK].
- **A4 Memory architecture**: episodic / semantic / procedural triad. SQLite append + decay. **LLM 직접 표·CSV/JSON raw dump 해석 금지** — pre-summarization 권장. [LOCAL-OK].
- **A5 Tool learning theory**: Toolformer fine-tuning [LOCAL-BLOCKED 사용자 불가]. tool ICL 권장.
- **A6 Determinism**: LLM seed 결정성 가정 금지. Effect idempotency만 보장, result idempotency 포기. [기본 LOCAL-OK 패턴].
- **A7 Classical principles**: FSM / Idempotency / Saga / Event Sourcing / Hexagonal / Bulkhead-CB. [LOCAL-OK].
- **A8 Safety alignment**: HITL 3대 절대 + kill-switch + circuit breaker. Reward hacking 방지. Self-Refine 매매 판단 금지 (Huang 2024 ICLR — oracle 없으면 정확도 하락). [LOCAL-OK].

#### §2.2.4 AR (Automation Runtime) — 스케줄·복구·관측

`R02-AR-A1~A8`:
- **A1 Scheduling**: Windows Task Scheduler / launchd / systemd timer / cron + `pandas-market-calendars` + `exchange_calendars` [LOCAL-OK]. Claude Code `/loop` [LOCAL-OK 세션 의존]. **`/schedule` skill [LOCAL-BLOCKED + SaaS-FLAG] remote agent — read-only 만 [LOCAL-PARTIAL]**.
- **A2 Process persistence**: NSSM / LaunchDaemon / systemd service [LOCAL-OK]. Single CC session 24h+ 금지 — task 당 fresh session.
- **A3 Sandbox**: firejail / bubblewrap / gVisor [LOCAL-OK Linux]. Docker Desktop [LOCAL-OK Mac/Win 라이선스 주의]. Hyper-V / VMware / Parallels [LOCAL-OK]. Python venv [LOCAL-OK].
- **A4 File locking**: filelock / portalocker / SQLite WAL / DuckDB [LOCAL-OK]. **Cloud sync 폴더 (OneDrive/iCloud) 내 SOT 금지** — lock 무시 + -wal 미동기화.
- **A5 Failure recovery**: tenacity / pybreaker [LOCAL-OK]. KIS dedup SQLite 5초 윈도우 + deterministic key (round-04 SR-A7 정량화).
- **A6 Observability**: structlog / loguru / OpenTelemetry GenAI semantic conventions (spec experimental) [LOCAL-OK]. Langfuse self-host / Phoenix / Helicone self-host [LOCAL-OK]. **LangSmith / Datadog [LOCAL-BLOCKED + SaaS-FLAG]**.
- **A7 Notification alerts**: Telegram bot [LOCAL-PARTIAL 외부 fault domain]. Pushover [LOCAL-PARTIAL + SaaS-FLAG $5 one-time]. ntfy self-host / Apprise / 로컬 SMTP postfix / BurntToast / osascript / notify-send [LOCAL-OK]. Gmail SMTP [LOCAL-PARTIAL 2024-02 SPF/DKIM 강화].
- **A8 Disaster recovery**: sops + age + YubiKey [LOCAL-OK]. 1Password CLI [LOCAL-PARTIAL + SaaS-FLAG]. Win Credential Manager / macOS Keychain / libsecret [LOCAL-OS]. RPO 5m / RTO 30m + 분기 1회 mock drill (round-04 AI 가 정량 보강).

#### §2.2.5 EM (Evaluation Methodology) — 평가·승급 게이트·회귀

`R02-EM-A1~A9`:
- **A1 Agent benchmarks**: AgentBench / GAIA / SWE-bench / WebArena / GPQA / MMLU-Pro / **τ-bench Sierra 2024** [LOCAL-OK].
- **A2 Eval frameworks**: DeepEval / Promptfoo / Ragas / Giskard [LOCAL-OK]. OpenAI Evals [LOCAL-PARTIAL]. Langfuse eval [LOCAL-OK]. **LangSmith eval [LOCAL-BLOCKED + SaaS]**.
- **A3 LLM judge**: G-Eval (logprob — Ollama 가능 [LOCAL-PARTIAL]). Multi-judge [LOCAL-PARTIAL 다중 API 비용].
- **A4 Trading stat foundations**: mlfinlab / empyrical / pyfolio [LOCAL-OK].
- **A5 Trading performance metrics**: Sharpe / Sortino / Calmar / MAR / Drawdown / Turnover / Capacity / CVaR.
- **A6 Paper-to-live**: A/B (broker paper API) [LOCAL-OK]. paper-backtest gap ≤0.5, live-paper divergence ≤25% 권장.
- **A7 Regression test**: 4 시나리오 replay (2008-09 GFC / 2020-02 COVID / 2022-01 bear / 2024-08-05 JPY carry) — round-04 DI A5 sourcing 정량화.
- **A8 User trust metrics**: HRV / click pattern / log-in time / consecutive rejection. ECE > 0.15 (4주) 또는 사용자 3회 연속 거부 → 자동 강등.
- **A9 Meta cost**: 검증 자체 KPI화 금지 — Goodhart 함정. outcome (PnL, Brier) 과 cross-validate.

#### §2.2.6 Round-02 LOCAL 매트릭스 종합 [`R02-X-local-execution-matrix`]

- [LOCAL-OK] 약 110개
- [LOCAL-PARTIAL] 약 18개
- [LOCAL-BLOCKED] 약 12개 (모두 SaaS-FLAG)

### §2.3 코딩·구현 축 (Round-03)

`R03-{WS,OC,SH,VQ,SR}-full` 통합. digest 37개.

#### §2.3.1 WS (Workflow Script Architect) — workflow.md 스타일

`R03-WS-A1~A7`:
- **A1 Style**: Declarative (1.1) vs Procedural (1.2). 표현·안정·유지 4관점에서 Procedural 4/4 합의. Declarative pocket 보조.
- **A2 Task definition**: agent / input / output / verification / on_failure 명시 + Saga compensation per step.
- **A3 Exit criteria**: schema·properties·rules + judge rubric (strict 권장 BR-5/4).
- **A4 Orchestrator/CLAUDE.md split**: 정책 = CLAUDE.md, 실행 = workflow.md.
- **A5 Implementation complexity**: 시나리오 별 코드량 (Full ~7500 / Balanced ~4000 / Rapid ~1400).
- **A6 Counter-examples**: 1.1 fail (LLM 직접 결정 점프) / 1.2 fail (template 폭주).
- **A7 Hybrid Pattern H-1**: **Procedural backbone + Declarative pocket** — 5/5 영역에서 안정 우선 시 default.

#### §2.3.2 OC (Orchestration) — 4-Layer 패턴

`R03-OC-A1~A7`:
- **A1 Pattern**: Centralized vs Distributed. 격리 제약 (R02-PI-A2) + Anthropic parallel tool use 5-15% 실패율 (R02-LM-A4) → Centralized default.
- **A2 Subagent isolation**: 부모 history 미상속, 결과 summary 만 회수. Worker-to-worker direct messaging 금지.
- **A3 Task graph runner**: DAG + topological sort, Saga compensation.
- **A4 Fork session scenario**: 시나리오 분기 + 결과 파일 회수 모더레이터. 3개 동시 호출 신뢰 금지 (5-15% 실패율).
- **A5 Agent Teams limits**: EXPERIMENTAL + lead SPOF → 24/7 backbone 금지.
- **A6 SOT writer policy**: Orchestrator 단일 쓰기. 병렬 subagent 동일 파일 동시 수정 금지.
- **A7 Hybrid 4-Layer**: daemon (L1) + orchestrator (L2) + specialist subagents (L3) + /fork-session (L4).

#### §2.3.3 SH (Skills & Hooks) — 4-Layer + 카탈로그

`R03-SH-A1~A7`:
- **A1 Catalog strategy**: General-purpose L2 (9개) + Domain-specific L3 (24개 후보).
- **A2 Frontmatter**: `description` + `paths:` 스코핑 + `disable-model-invocation: true` (kr/us-order-router).
- **A3 Listing budget 1%**: skill 20+ 시 paths 스코핑 없으면 누락. body 5K/skill, 25K total cap.
- **A4 Hook event mapping**: 13 event 매핑.
- **A5 Hook chain**: PreCompact + SessionStart + PostToolUse 9개 도구.
- **A6 Slash commands**: 14개 commands 카탈로그.
- **A7 Hybrid 4-Layer**: L1 hooks (~18 mixed) + L2 general skills (9) + L3 domain-specific (~12 우선) + L4 commands (~14).

#### §2.3.4 VQ (Verification & Quality) — 5계층 V0-V5 + BR-1-5

`R03-VQ-A1~A8`:
- **A1 Verification layers**: V0 (lint) / V1 (schema) / V2 (rule) / V3 (smoke) / V4 (LLM judge) / V5 (HITL).
- **A2 Blast-radius**: BR-1 (read) / BR-2 (notify) / BR-3 (paper) / BR-4 (small live) / BR-5 (large live / irreversible).
- **A3 Strict policy**: 모든 BR 에 V0-V5 적용. 토큰 +150-250%.
- **A4 Selective policy**: BR-5/4 strict + HITL, BR-3 V0/V1, BR-2/1 V0. 토큰 1/3.
- **A5 HITL / circuit / kill-switch**: 신규 주문 / 손절 변경 / 사이즈 증액 = HITL 절대. circuit breaker (broker / data API). kill-switch (일일 PnL ≤ -2%, ECE > 0.15, κ < 0.4, 사용자 3회 연속 거부).
- **A6 Judge bias controls**: LLM judge family 분리 — 다른 family (Anthropic main + Qwen3-32B local + Llama 3.1 multi-judge). round-04 LI A3/A5 가 매핑.
- **A7 Workflow regression**: 4 시나리오 replay 의무. schema rate ≥99%, paper-backtest gap ≤0.5, live-paper ≤25%.
- **A8 Risk-proportional hybrid**: **BR-5/4 strict + BR-3 sampling 0.20 + BR-2/1 light** — Balanced default. drift 자동 escalation.

#### §2.3.5 SR (State & Recovery) — SOT + FSM hybrid

`R03-SR-A1~A8`:
- **A1 SOT schema**: state.yaml + outputs/ + checkpoints/ + transitions.yaml + journal/ + tick-cache/ + dlq/ + dedup.sqlite.
- **A2 3-media separation**: control (yaml) + data (parquet) + log (jsonl).
- **A3 File-based state (5.1)**: yaml + atomic rename.
- **A4 FSM transitions (5.2)**: forbidden transitions 명시 (예: PENDING → COMPLETED 불가 — 반드시 ORDERED / FILLED 거쳐야 함).
- **A5 Resume from disk**: PreCompact dump + SessionStart restore. AgenticWorkflow `_context_lib.py` Knowledge Archive 패턴.
- **A6 Saga compensation**: 슬리피지 한계 (완전 복구 가정 금지).
- **A7 KIS dedup SQLite**: WAL 5초 윈도우 + `sha256(broker|workflow_id|task_id|attempt)`. NULL response = InFlightUnknown → HITL.
- **A8 Hybrid control+data**: FSM control plane (ORDERED / COMPENSATING / HALTED 만) + File data plane (나머지) — **Balanced default**.

#### §2.3.6 Round-03 LOCAL 매트릭스 [`R03-X-local-execution-matrix`]

코딩·구현 layer 6 카테고리 (A-F). 신규 BLOCKED 13건 통합 (Single session 24h+ / Cloud sync SOT / Agent Teams 24/7 / Worker-to-worker direct / LLM seed / mcp__claude_ai__\* / API key 직접 / WebFetch 시세 / LLM raw dump / Self-Refine 매매 / LATS GoT 트레이딩 / 자동 live order without HITL / Toolformer fine-tune).

### §2.4 외부 연동 축 (Round-04)

`R04-{BI,DI,LI,AI,OI}-full` 통합. digest 34개.

#### §2.4.1 BI (Broker Integration) — 6 broker × MCP vs vendor lib

`R04-BI-A1~A7`:
- **A1 Survey**: KIS (한투) / 키움 OpenAPI+ + REST / LS / Alpaca / IBKR / (LS) — 6 broker × LOCAL 매트릭스. `mcp__claude_ai_*` BLOCKED.
- **A2 stdio MCP wrapper (Branch 1.1)** — **4/4 합의 default**. KIS+Alpaca P0, 나머지 P2-3.
- **A3 Vendor library direct (Branch 1.2)** — 3/4 (단일 broker only).
- **A4 Idempotency matrix**: Alpaca native client_order_id / KIS·키움·LS·IBKR 클라이언트 dedup 필수.
- **A5 Brackets / OCO / stop-loss matrix**: Alpaca / IBKR native vs KIS · 키움 · LS 클라이언트 시뮬 의무.
- **A6 MCP supervisor**: stdio 재연결 없음 (R02-PI-A6) → NSSM/launchd supervisor + KIS 24h refresh / IBKR daily restart / LS 익일 07:00 / Alpaca none.
- **A7 HITL broker integration**: R02-AT-A8 + R03-VQ-A5 broker layer 매핑. Knight Capital 2012 회피 (kill-switch + idempotency).

LOCAL 태그: broker endpoint = [LOCAL-OK] (broker = trading party). stdio MCP wrapper / vendor lib = [LOCAL-OK]. `mcp__claude_ai_*` = [LOCAL-BLOCKED + SaaS-FLAG]. HTTP/SSE MCP (vendor cloud) = [LOCAL-PARTIAL].

#### §2.4.2 DI (Data Integration) — 30+ source × heavy cache vs on-demand

`R04-DI-A1~A5`:
- **A1 Source matrix**: KR (DART / KRX 직접 다운로드 / KRX Open API / PyKRX / BOK ECOS / KIS 시세) + US (SEC EDGAR / FMP / Polygon / Finnhub / Alpha Vantage / yfinance / Tiingo / Stooq) + Macro (FRED / ALFRED / BOK / USD/KRW).
- **A2 Heavy cache (2.1)** — **4/4 default**. Parquet + SQLite WAL + filings raw blob. 초기 bulk 80-150GB, 24-72h wallclock.
- **A3 On-demand (2.2)** — 3/4 live whitelist. SEC EDGAR ban 회피 (10/s).
- **A4 Rate / cost matrix**: SEC EDGAR 10/sec / FRED 2/sec / Polygon Starter unlimited / Finnhub Free 60/min / Alpha Vantage Free 25/day (2.2 incompatible). FMP $0/$22/$50/mo. Polygon $0/$29/$79/$199-399/mo.
- **A5 Replay sourcing**: 4 시나리오 (GFC 2008-09 / COVID 2020-02 / 2022-01 bear / 2024-08-05 JPY carry) 데이터 sourcing.

LOCAL 태그: endpoint cloud / key local = [LOCAL-PARTIAL]. PyKRX [LOCAL-OK] but ToS gray. yfinance [LOCAL-PARTIAL + fragility flag] (2026-05 rate clamp). Cache 저장 [LOCAL-OK]. Cloud sync 폴더 내 cache [LOCAL-BLOCKED].

#### §2.4.3 LI (LLM Integration) — Multi-LLM CLI 우회 vs Anthropic + 로컬

`R04-LI-A1~A5`:
- **A1 Subscription CLI catalog**: Anthropic Claude Code (호스트) / **OpenAI Codex CLI `codex-plugin-cc` 2026-03 공식** / Gemini CLI / aider 등.
- **A2 Multi-LLM CLI bypass (Branch 3.1)** — 3/4 (OpenAI 정책 변경 위험).
- **A3 Anthropic + 로컬 LLM (Branch 3.2)** — **4/4 default**. Qwen3-32B local (24GB VRAM) / Llama 3.1 70B Q4 / Mixtral 8x22B / vLLM + XGrammar / llama.cpp + GBNF.
- **A4 Gemini ToS escalation** — **Google 2026-04 ToS enforcement**: third-party CLI oauth-personal 재사용 = 계정 정지 위험. **사용자 escalation → 옵션 A 채택**: Codex add-on, Gemini 차단, round-05 Vertex AI API key 의지 변경 검토.
- **A5 LLM role mapping**: Anthropic main / Codex review (옵션 A 채택 시) / Qwen3 judge / Llama multi-judge.

LOCAL 태그: Anthropic Claude Code OAuth [LOCAL-PARTIAL + SaaS-FLAG, 본 시스템 호스트]. Claude API [LOCAL-BLOCKED + SaaS-FLAG, 불가피]. **OpenAI Codex CLI 우회 (codex-plugin-cc) [LOCAL-PARTIAL] — 옵션 A 채택**. OpenAI API key 직접 [LOCAL-BLOCKED] 사용자 의지. **Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY] 신규** Google ToS 위반. Gemini Vertex AI API key [LOCAL-BLOCKED] 사용자 의지. Qwen3 / Llama / Mixtral local [LOCAL-OK].

#### §2.4.4 AI (Auth & Security) — sops + age + YubiKey vs OS keyring

`R04-AI-A1~A8`:
- **A1 Secret inventory**: 8 시크릿 — KIS appkey/secret / Alpaca k/s / IBKR u/p / 키움 OpenAPI 키 / LS 인증 / Anthropic Claude Code OAuth / Codex refresh / Telegram bot token.
- **A2 sops + age + YubiKey 2부 (T1)** — **4/4 default**. T1 정적·고가치 = secrets.sops.yaml + YubiKey #1 + #2 + software fallback 3중.
- **A3 OS keychain cross-platform (T2/T3)** — Win Credential Manager / macOS Keychain / libsecret. KIS access_token (24h auto) / OAuth refresh.
- **A4 Hybrid (sops T1 / keyring T2-3)** — **4/4 default**.
- **A5 Token rotation matrix**: KIS 24h auto / Alpaca manual quarter / OAuth 30d sliding / Telegram annual.
- **A6 Emergency revoke runbook 5분**: 0-30s alert → 30s-2min revoke → 3-4min sops/keyring → 5min smoke test.
- **A7 output_secret_filter.py 확장**: entropy gate + 25+ → 33+ 패턴 (8 broker 패턴 추가).
- **A8 DR RPO 5m / RTO 30m**: OS+sops 5m → YubiKey 5m → git clone 5m → keyring 5m → smoke 5m → kill switch 5m. 분기 1회 mock drill 의무.

LOCAL 태그: sops + age [LOCAL-OK]. YubiKey PIV [LOCAL-HARDWARE]. secrets.sops.yaml 암호문 [LOCAL-OK + remote OK 암호문]. **sops 평문 디코딩 결과 [LOCAL-MEMORY-ONLY]** 디스크 금지. OS keyring [LOCAL-OS]. Cloud sync 폴더 내 평문 시크릿 [LOCAL-BLOCKED]. AWS/GCP/Azure secret manager [LOCAL-BLOCKED].

#### §2.4.5 OI (Observability & Notification) — Langfuse self-host vs minimal

`R04-OI-A1~A9`:
- **A1 36 metric inventory**: LLM cost / cache hit / latency p50-99 / hallucination rate / schema pass rate / pACS / Daily PnL / Drawdown / Kill-switch / Open positions / Broker error rate / Idempotency dedup hits / Saga compensation / Active phase / Retry by reason / HITL escalation / Judge κ / Trust level / CPU / Memory / Disk / Container memory / Clickhouse growth 등.
- **A2 Langfuse v3 self-host (Branch 5.1 Full)**: 6 컨테이너 (Postgres+Clickhouse+Redis+MinIO+app+worker). **~14GB RAM peak**. **16GB RAM PC 부적합**.
- **A3 Prometheus + Grafana + node-exporter + cadvisor + Alertmanager**: ~600MB.
- **A4 Loki + Promtail**: log aggregation, run_id/task_id/agent label 검색.
- **A5 SQLite + jinja2 + matplotlib HTML (Branch 5.2 Minimal)**: <100MB, 30분 셋업, 컨테이너 0.
- **A6 python-telegram-bot v21 standalone (MCP 우회)**: HITL 2nd channel. inline keyboard /approve /reject.
- **A7 Desktop notification (win11toast / pync / osascript / notify-send)**: HITL 3rd channel. P0 severity = looping alarm.
- **A8 HITL multi-channel 4단계**: ① Claude Code permission prompt (in-session) + ② Telegram bot (mobile push) + ③ win11toast actionable + ④ SMTP email (P0 백업). Fault domain 분리.
- **A9 Stack comparison + Hybrid**: **5.2 baseline + Prom light (~1.2GB, 5 컨테이너) — 1인 16-32GB PC default**. 5.1 full = NUC mini-PC 별도 또는 한시 활성화.

LOCAL 태그: **Langfuse self-host** [LOCAL-OK MIT]. LangSmith / Datadog [LOCAL-BLOCKED + SaaS-FLAG]. Helicone self-host [LOCAL-PARTIAL] / cloud [LOCAL-BLOCKED]. Phoenix self-host [LOCAL-OK]. Prometheus / Grafana OSS / Loki / Alertmanager / node-exporter / Postgres / Clickhouse / Redis / MinIO [LOCAL-OK]. Telegram Bot API [LOCAL-PARTIAL + SaaS-FLAG]. ntfy self-host [LOCAL-OK]. Pushover [LOCAL-PARTIAL + SaaS-FLAG]. win11toast / pync / notify-send [LOCAL-OK]. OTel cloud backends [LOCAL-BLOCKED].

---

## §3. 선택지 매트릭스 (LOCAL-* 태그 포함)

본 §3 는 핵심 선택지의 정량 비교 매트릭스. 각 선택지의 LOCAL 태그 보존. 출처 ID 표기.

### §3.1 워크플로우 스크립트 스타일

| 선택지 | 표현 | 안정 | 속도 | 유지 | LOCAL | 출처 |
|---|---|---|---|---|---|---|
| 1.1 Declarative | ✓ | △ | ✓ | ✓ | [LOCAL-OK] | `R03-WS-A1` |
| 1.2 Procedural | ✓ | ✓ | △ | ✓ | [LOCAL-OK] | 동상 |
| **Hybrid H-1 (backbone + pocket)** ★ | ✓ | ✓ | ✓ | ✓ | [LOCAL-OK] | `R03-WS-A7` |

### §3.2 오케스트레이션 패턴

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| Centralized | 4/4 | [LOCAL-OK] | `R03-OC-A1` |
| Distributed daemons (24/7 보조) | 4/4 보조 | [LOCAL-OK] | `R03-OC-A1`, `R02-AR-A2` |
| Teammate (Agent Teams 24/7 backbone) | 0/4 | [LOCAL-OK 단 EXPERIMENTAL + lead SPOF] | `R02-PI-A2` |
| Swarm | 0/5 (reject) | [LOCAL-OK 패턴 자체] | `R02-AT-A3` |
| **4-Layer hybrid (daemon + orch + sub + /fork)** ★ | 4/4 | [LOCAL-OK] | `R03-OC-A7` |

### §3.3 Skills & Hooks 카탈로그

| 선택지 | LOCAL | 출처 |
|---|---|---|
| General L2 (9개) — sot-writer / journal-committer / secret-scanner / position-sizer 등 | [LOCAL-OK] | `R03-SH-A1` |
| Domain L3 (~24 후보 → 12 우선) | [LOCAL-OK] | 동상 |
| Listing budget 1% + paths 스코핑 | [LOCAL-OK 강제] | `R02-PI-A5`, `R03-SH-A3` |
| body 5K / total 25K cap | [LOCAL-OK 강제] | 동상 |
| `disable-model-invocation: true` (kr/us-order-router) | [LOCAL-OK] | `R03-SH-A2` |
| Hook event 13개 매핑 | [LOCAL-OK] | `R03-SH-A4` |

### §3.4 Verification 정책 (Risk-proportional)

| 강도 | 적용 BR | 토큰 | LOCAL | 출처 |
|---|---|---|---|---|
| Strict | 모든 BR | +150-250% | [LOCAL-OK] | `R03-VQ-A3` |
| Selective | BR-5/4 strict + HITL, 나머지 light | +0-15% | [LOCAL-OK] | `R03-VQ-A4` |
| **Risk-proportional ★** | BR-5/4 strict + BR-3 sampling 0.20 + BR-2/1 light + drift escalation | +30-50% | [LOCAL-OK] | `R03-VQ-A8` |
| HITL 3대 절대 (주문 / 손절 / 사이즈) | 모든 강도에서 불변 | — | [LOCAL-OK] | `R02-AT-A8`, `R03-VQ-A5` |

### §3.5 State & Recovery (SOT)

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| 5.1 File-based only | 보조 | [LOCAL-OK] | `R03-SR-A3` |
| 5.2 FSM only | 부분 | [LOCAL-OK] | `R03-SR-A4` |
| **Hybrid 5.1 + 5.2 (control plane FSM + data plane file)** ★ | 4/4 | [LOCAL-OK] | `R03-SR-A8` |
| KIS dedup SQLite WAL 5초 윈도우 | 4/4 | [LOCAL-OK] | `R03-SR-A7` |
| Per-symbol FSM | 후보 (round-06) | [LOCAL-OK 검토] | `R03-SR` 파킹 |

### §3.6 Broker Integration

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| **stdio MCP wrapper (Branch 1.1)** ★ | 4/4 | [LOCAL-OK] | `R04-BI-A2` |
| Vendor library direct (Branch 1.2) | 3/4 (단일 broker) | [LOCAL-OK] | `R04-BI-A3` |
| `mcp__claude_ai_*` connectors | 0/5 | [LOCAL-BLOCKED + SaaS-FLAG] | `R02-PI-A6`, `R04-BI-A1` |
| HTTP/SSE MCP (vendor cloud) | 보조 | [LOCAL-PARTIAL] | `R02-PI-A6` |
| KIS / 키움 / LS / Alpaca / IBKR endpoint | trading party | [LOCAL-OK] | `R04-BI-A1` |
| Native idempotency (Alpaca client_order_id) | 4/4 | [LOCAL-OK] | `R04-BI-A4` |
| Client-side dedup (KIS / 키움 / LS / IBKR) | 4/4 (의무) | [LOCAL-OK + SQLite WAL] | `R04-BI-A4`, `R03-SR-A7` |
| Native brackets / OCO (Alpaca / IBKR) | 4/4 | [LOCAL-OK] | `R04-BI-A5` |
| Bracket simulation (KIS / 키움 / LS) | 4/4 (의무) | [LOCAL-OK] | `R04-BI-A5` |
| NSSM / launchd MCP supervisor | 4/4 | [LOCAL-OK] | `R04-BI-A6` |

### §3.7 Data Integration

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| **Heavy cache (Branch 2.1, Parquet + SQLite WAL)** ★ | 4/4 | [LOCAL-OK 캐시 자체] | `R04-DI-A2` |
| On-demand (Branch 2.2, live whitelist) | 3/4 보조 | [LOCAL-PARTIAL] | `R04-DI-A3` |
| DART / KRX / KIS / BOK ECOS / FRED / FMP / Polygon / Finnhub | 핵심 | [LOCAL-PARTIAL] endpoint cloud / key local | `R04-DI-A1` |
| Alpha Vantage Free (25/day) | 2.2 incompatible | [LOCAL-PARTIAL] | `R04-DI-A4` |
| **yfinance** | fragility flag | [LOCAL-PARTIAL + fragility] 2026-05 rate clamp + ToS gray | `R04-DI-A1` |
| SEC EDGAR 10/sec ban risk | 4/4 헤더 의무 | [LOCAL-PARTIAL] | `R04-DI-A4` |
| PyKRX | scrape ToS gray | [LOCAL-OK lib / ToS gray] | `R04-DI-A1` |
| QuantConnect cloud backtest | 0/5 | [LOCAL-BLOCKED] | `R01-X-saas-flag`, `R04-X-saas-flag` |
| Lean CLI local | OK | [LOCAL-OK] | 동상 |

### §3.8 LLM Integration

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| Anthropic Claude Code (OAuth) | 호스트 | [LOCAL-PARTIAL + SaaS-FLAG] 불가피 | `R04-LI-A1`, `R02-LM-A1` |
| Claude API (Opus / Sonnet / Haiku) | 불가피 | [LOCAL-BLOCKED + SaaS-FLAG] | 동상 |
| **OpenAI Codex CLI `codex-plugin-cc` (ChatGPT 구독)** ★옵션 A | 3/4 | [LOCAL-PARTIAL] | `R04-LI-A1`, `R04-LI-A4` |
| OpenAI API key 직접 | 0 사용자 의지 | [LOCAL-BLOCKED] | 동상 |
| **Gemini CLI oauth-personal 우회** | **0/5** | **[LOCAL-BLOCKED-POLICY]** (신규) | **`R04-LI-A4` Google 2026-04 ToS** |
| Gemini Vertex AI API key | 0 사용자 의지 (round-05 검토) | [LOCAL-BLOCKED] | 동상 |
| **Qwen3-32B local (Ollama / vLLM, 24GB VRAM)** ★ | 4/4 | [LOCAL-OK] | `R04-LI-A3`, `R02-LM-A3` |
| Llama 3.1 70B local (Q4) | 4/4 | [LOCAL-OK] | 동상 |
| Mixtral 8x22B local | 보조 | [LOCAL-OK] | 동상 |
| vLLM + XGrammar (structured output) | 4/4 | [LOCAL-OK] | `R02-LM-A5` |
| LLM seed 결정성 가정 | 0 (금지) | — | `R02-AT-A6` |

### §3.9 Auth & Security

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| **sops + age + YubiKey 2부 (T1)** ★ | 4/4 | [LOCAL-OK + LOCAL-HARDWARE] | `R04-AI-A2` |
| **OS keyring (T2/T3)** ★ | 4/4 | [LOCAL-OS] | `R04-AI-A3` |
| **Hybrid (T1 sops / T2-3 keyring)** ★ | 4/4 | [LOCAL-OK 조합] | `R04-AI-A4` |
| secrets.sops.yaml 암호문 (git/cloud 백업) | OK | [LOCAL-OK + remote OK 암호문] | `R04-AI-A2` |
| **sops 평문 디코딩 결과** | 메모리 한정 | **[LOCAL-MEMORY-ONLY]** 디스크 금지 | 동상 |
| 1Password CLI | 보조 | [LOCAL-PARTIAL + SaaS-FLAG] | `R02-AR-A8` |
| AWS Secrets Manager / GCP KMS / Azure Key Vault | 0 | [LOCAL-BLOCKED] | `R04-AI-A4` |
| Cloud sync 폴더 내 평문 시크릿 | 0 | [LOCAL-BLOCKED] leak | `R04-AI-A4` |
| Token rotation: KIS 24h auto / Alpaca quarter / OAuth 30d / Telegram annual | 4/4 | — | `R04-AI-A5` |
| 5분 응급 revoke runbook | 4/4 | [LOCAL-OK] | `R04-AI-A6` |
| DR RPO 5m / RTO 30m + 분기 mock drill | 4/4 | [LOCAL-OK] | `R04-AI-A8` |
| output_secret_filter.py 확장 (25 → 33 패턴) | 4/4 | [LOCAL-OK] | `R04-AI-A7` |

### §3.10 Observability & Notification

| 선택지 | 합의 | LOCAL | 출처 |
|---|---|---|---|
| Langfuse v3 self-host (6 컨테이너, ~14GB RAM peak) | 1인 PC 부적합 | [LOCAL-OK MIT] | `R04-OI-A2` |
| Langfuse cloud | 0 | [LOCAL-BLOCKED] | 동상 |
| LangSmith | 0 | [LOCAL-BLOCKED + SaaS-FLAG] | `R02-AR-A6` |
| Datadog | 0 | [LOCAL-BLOCKED + SaaS-FLAG] | 동상 |
| Prometheus + Grafana OSS | 4/4 light | [LOCAL-OK] | `R04-OI-A3` |
| Loki + Promtail (log aggregation) | 보조 | [LOCAL-OK] | `R04-OI-A4` |
| SQLite + jinja2 + matplotlib HTML (5.2 Minimal) | 4/4 baseline | [LOCAL-OK] | `R04-OI-A5` |
| **Hybrid 5.2 baseline + Prom light + Telegram bot** ★ 1인 16-32GB PC default | 4/4 | [LOCAL-OK 조합] | `R04-OI-A9` |
| python-telegram-bot v21 standalone | 4/4 | [LOCAL-OK + Telegram API LOCAL-PARTIAL] | `R04-OI-A6` |
| win11toast / pync / notify-send | 4/4 | [LOCAL-OK] | `R04-OI-A7` |
| HITL 4단계 (CC permission + Telegram + Desktop + SMTP) | 4/4 | 조합 | `R04-OI-A8` |
| 외부 dead-man receiver (Pushover/Pagerduty cloud) | 0 | [LOCAL-BLOCKED] (Pushover만 LOCAL-PARTIAL + SaaS-FLAG) | `R04-OI-A8` |

### §3.11 운영·평가

| 항목 | 값 | 출처 |
|---|---|---|
| L0~L3 자율성 ramp | Observe → Suggest → Approve → Execute under HITL | `R01-OA-A5`, `R02-EM-A8` |
| HITL 3대 절대 | 주문 / 손절 / 사이즈 — L3 양보 불가 | `R02-AT-A8`, `R03-VQ-A5` |
| Kill-switch 트리거 | PnL ≤ -2% / ECE > 0.15 (4주) / κ < 0.4 / 사용자 3회 연속 거부 | `R03-VQ-A5`, `R02-EM-A8` |
| 재시도 예산 | 글로벌 50회/run, task 당 max 3 (BR-5/4 max 2) | `R02-AR-A5` + ULW I-3 |
| Schema rate | ≥99% | `R02-EM-A6` |
| Paper-backtest gap | ≤0.5 | 동상 |
| Live-paper divergence | ≤25% | 동상 |
| RPO | 5분 | `R02-AR-A8`, `R04-AI-A8` |
| RTO | 30분 | 동상 |
| 분기 mock drill | 1회 의무 | 동상 |
| Skill body cap | 5K tokens/skill, 25K total | `R02-PI-A5` |
| CLAUDE.md | 메인 200 lines 미만, 정책 @import | `R02-PI-A3` |
| 컨텍스트 | task 당 fresh session, 24h+ 금지, PreCompact dump | `R02-PI-A7` |
| 4 시나리오 replay | GFC 2008-09 / COVID 2020-02 / 2022-01 / 2024-08-05 | `R02-EM-A7`, `R04-DI-A5` |
| Claude API 단가 | Opus $5/$25, Sonnet $3/$15, Haiku $1/$5 per MTok (partial verified) | `R02-LM-A1` |
| Cache | write 1.25× input, read 0.10× (90% 할인, 5분 TTL) | `R02-LM-A7` |

### §3.12 LOCAL 태그 분포 종합

| 태그 | 의미 | 누적 수 (4 라운드) |
|---|---|---|
| `[LOCAL-OK]` | 완전 로컬 또는 trading party 만 | 대다수 (수백) |
| `[LOCAL-PARTIAL]` | endpoint cloud + key/lib local 또는 보조 | 30+ |
| `[LOCAL-BLOCKED]` | 기술적 SaaS 또는 anchor ② 위반 | 17 (BLOCKED 누적 명시 목록) |
| `[LOCAL-BLOCKED-POLICY]` (신규 round-04) | vendor ToS 위반 | 1 (Gemini CLI 우회) |
| `[LOCAL-HARDWARE]` | 물리 토큰 (YubiKey) | 1 |
| `[LOCAL-MEMORY-ONLY]` | 디스크 저장 금지 | sops 평문, OAuth 평문 |
| `[LOCAL-OS]` | OS-bound credential store | OS keyring |
| `SaaS-FLAG` (누적) | round-01 (6) + round-02 (9) + round-03 (0) + round-04 (1) = **16** | `R04-X-saas-flag-inventory` |

---

## §4. 축 간 상충·미해결 지점

> 본 §4 는 anchor ③ "결론 단정 금지" 정신에 따라, **차수·축 간 상충을 해결하지 않고 명시**한다.

### §4.1 차수 간 상충 (해결되지 않은 채 PRD 입력)

| # | 상충 | round-01 | round-02 | round-03 | round-04 | 해결 위치 |
|---|---|---|---|---|---|---|
| C1 | **Pushover** 차단 강도 | 차단 | [LOCAL-PARTIAL + SaaS-FLAG] | (미언급) | [LOCAL-PARTIAL] 보조 | PRD §16 사용자 결정 |
| C2 | **Telegram bot** SaaS 경계 | "보조 허용" | [LOCAL-PARTIAL] | (미언급) | [LOCAL-PARTIAL + SaaS-FLAG] 의무 backup | PRD §10.5 |
| C3 | **Notion 저널 사본** | (미언급) | `mcp__claude_ai_Notion__*` [LOCAL-BLOCKED] | (미언급) | "사본 동기화만 [LOCAL-PARTIAL]" | 사용자 옵션 — 결정 SOT 로컬 보존 |
| C4 | **Gmail SMTP** | (미언급) | [LOCAL-PARTIAL] 2024-02 SPF/DKIM | (미언급) | [LOCAL-PARTIAL + SaaS-FLAG] | PRD §10.5 |
| C5 | **WebFetch / WebSearch** 사용 빈도 | "트레이딩 핵심 경로 금지" | (미직접) | [LOCAL-BLOCKED] 시세 fetch | (미언급) | PRD §16 명시: 시세 fetch 금지 / research 단계만 |
| C6 | **`/schedule` cloud routine** | (미언급) | [LOCAL-BLOCKED + SaaS-FLAG] | (미언급) | [LOCAL-PARTIAL] read-only 만 | PRD §10.5 read-only 강제 |
| C7 | **Claude Code Max 한도 정량** | "확인 필요" | partial verified (weekly Opus 24-40h 3rd party) | (미언급) | (미언급) | **공식 page 직접 검증 미수행** — PRD §1 검증 의무 |
| C8 | **Claude API 단가 정량** | "확인 필요" | partial verified ($5/$25 등) | (미언급) | (미언급) | 동상 |

### §4.2 축 간 상충 (동일 차수 내부 또는 cross-축)

| # | 상충 축 | 내용 | 출처 |
|---|---|---|---|
| X1 | OC 4-Layer vs SR Hybrid | OC L1 daemon vs SR FSM control plane — daemon 이 SOT 쓰기 가능? | 결정: L1 daemon = 트리거 + idempotent 주문만, FSM 쓰기는 L2 Orchestrator 단독 |
| X2 | SH L3 specific vs PI listing budget 1% | L3 24개 후보 / budget 강제 → paths 스코핑 없으면 누락 | 결정: `paths:` 스코핑 + cache TTL 운영 의무 |
| X3 | LM Anthropic main vs LI 로컬 LLM | judge family 분리 의무 (VQ A6) vs main 비용 | 결정: BR-5/4 만 main (Anthropic), BR-3 sampling 시 Qwen3 local |
| X4 | AR `/schedule` BLOCKED vs OI `/schedule` PARTIAL | round-02 BLOCKED (SaaS) vs round-04 PARTIAL (read-only 한정) | 결정: read-only 만 PARTIAL, SOT 쓰기 BLOCKED |
| X5 | EM eval cost vs LM cost | LangSmith / Datadog cloud BLOCKED → Langfuse self-host 만 — 1인 PC 14GB RAM 부적합 | 결정: Hybrid 5.2 baseline + Langfuse 한시 활성화 (paper-live divergence 디버깅 시) |
| X6 | BI Knight Capital 회피 vs SR Saga 완전 복구 가정 금지 | 자동 복구 신뢰 vs 슬리피지 한계 | 결정: Saga compensation 명시 + HITL escalation 의무 (BR-5/4) |
| X7 | DI Heavy cache (80-150GB) vs SS 16GB RAM PC 시나리오 | 디스크 256-512GB SSD 가정 충돌 | 결정: PRD §1 자가진단에 "디스크 용량" 추가 — 미달 시 Rapid-Prototype |
| X8 | AI sops + age vs OS sandbox | macOS LaunchDaemon user keychain 접근 불가 → LaunchAgent 의무 | 결정: PRD §10.4 OS 별 분기 SOP |
| X9 | LI Codex 옵션 A vs Anthropic Claude Code 호환성 | OpenAI ↔ Anthropic 정책 변경 위험 (round-02b 후보 02b-27) | 결정: 운영 1개월 retrospective + 정책 모니터링 |
| X10 | OI Langfuse 14GB peak vs trading PC | Clickhouse OOM swap → 주문 지연 | 결정: Langfuse 별도 NUC 또는 한시 |

### §4.3 미해결 사실 (round-02 cross-update 후 잔여 + round-03/04 추가)

| # | 항목 | 우선순위 | 상태 | 후속 round |
|---|---|---|---|---|
| F1 | Claude Code Max weekly Opus 한도 (공식 page 직접 검증) | 매우 높음 | partial verified | PRD 진입 전 |
| F2 | Anthropic API 단가 (공식 page 직접 검증) | 매우 높음 | partial verified | 동상 |
| F3 | 키움 OpenAPI+ REST 정확 idempotency/bracket 사양 (개발자 콘솔 인증 후) | 높음 | round-04 부분 | round-04b |
| F4 | KIS WebSocket H0STCNI0 protocol 정확 사양 | 중간 | round-04 부분 | round-04b |
| F5 | LS REST IP 고정 등록 정책 | 중간 | round-04 부분 | round-04b |
| F6 | IBKR 일요일 01:00 ET 보안토큰 reset 자동화 가능성 | 중간 | round-04 부분 | round-04b |
| F7 | BOK ECOS 정확 rate limit (support ticket) | 낮음 | round-04 부분 | round-04b |
| F8 | KRX 직접 다운로드 OTP 세션 lifetime 정확 측정 | 낮음 | round-04 부분 | round-04b |
| F9 | yfinance 대체 마이그레이션 절차 (Tiingo+Stooq+FMP 삼각) | 중간 | round-04 부분 | round-04b |
| F10 | Polygon vs Finnhub WS 정량 비교 (latency / completeness) | 낮음 | round-04 부분 | round-04b |
| F11 | Lean CLI KRX 공식 데이터셋 지원 | 낮음 | (round-03 후보) | round-04b 또는 별도 |

### §4.4 1차 자가진단 12항 미답 시 default 사용 (round-02/03/04 영향)

`R01-X-assumptions-needed` 12항 중 미답 시 default 가정이 다음 결정에 영향:

- Anthropic 플랜 default = Max 20× → 비용 모델 오차
- OS default = Windows 11 → macOS / Linux 분기 코드 양산
- PC 가용성 default = trading-hours만 → 미국장 자동화 제한
- 거래 빈도 default = swing → Branch A 가능 가정
- 종목 수 default = <50 → 100+ 시 컨텍스트 설계 부족
- 자율성 default = L1 Suggest → L3+ 원하면 게이트 재설계
- 페르소나 default = A 파워 유저 → B 페르소나 가까우면 시스템 모순

### §4.5 anchor ② 추가 제약 위반 시나리오 (PRD 진입 전 명시)

`R04-X-anchor-check` + `R04-X-saas-flag-inventory`:

- 옵션 A (Codex add-on, Gemini 차단) 채택 — 사용자 결정.
- 옵션 C (Gemini Vertex AI API key 의지 변경) — round-05 검토 보존.
- **Gemini CLI 호출 패턴 detect 시 차단** — `block_destructive_commands.py` 확장 권장.

---

## §5. PRD 방향 조언 (골격 수준)

> anchor ③: 본 §5 는 **PRD.md 본문이 아닌 골격·관점에 대한 조언**. 사용자 승인 전 결정 아님.

### §5.1 PRD §골격 권장 (round-03 + round-04 결과 반영)

| PRD 섹션 | 관점 | 본 통합 결과 반영 |
|---|---|---|
| §1 시스템 개요 | 1인 운영자 + 한국+미국 EOD AI 투자, 로컬 Claude Code, 자식 시스템 (soul.md §0 DNA 유전) | `R01-SE-A4` 시나리오 + `R03-OC-A7` 4-Layer + `R04-X-phase234-synthesis` Balanced default |
| §2 자가진단 + 사용자 입력 | 12항 필수 답변 + default 가정 표 | `R01-X-assumptions-needed` |
| §3 절대 기준·DNA 유전 | CLAUDE.md 절대 기준 1/2/3 + soul.md §0 + R02-AT-A7 §5 | round-04 새로 도입 `[LOCAL-BLOCKED-POLICY]` 카테고리 추가 |
| §4 시나리오 선택 (Balanced default 권장) | Full-Defensive / Balanced / Rapid-Prototype 비교 + 단계적 강화 로드맵 | `R03-X-phase234-synthesis`, `R04-X-phase234-synthesis` |
| §5 Workflow Script | WS Pattern H-1 (Procedural backbone + Declarative pocket) | `R03-WS-A7` |
| §6 에이전트 오케스트레이션 | OC 4-Layer (daemon + Centralized orchestrator + specialist subagents + /fork) | `R03-OC-A7` |
| §7 Skills & Hooks 카탈로그 | SH 4-Layer (L2 9개 + L3 ~12개 + L1 hooks ~18 + L4 commands ~14) | `R03-SH-A7` |
| §8 검증 (Verification) | VQ Risk-proportional + contract.yaml per task + V0-V5 5계층 + drift 자동 escalation | `R03-VQ-A8` |
| §9 상태·복구 | SR Hybrid (FSM control + File data) + AgenticWorkflow `_context_lib.py` 90% 재사용 | `R03-SR-A8` |
| **§10 외부 연동** | 본 round-04 입력 (BI / DI / LI / AI / OI) | `R04-X-phase234-synthesis` §10.1-§10.8 골격 |
| §10.1 Broker | BI 6 broker 매트릭스 + stdio MCP wrapper P0 KIS+Alpaca + Idempotency + Bracket 시뮬 | `R04-BI-A1~A7` |
| §10.2 Data | DI 30+ source + Heavy cache 2.1 default + live whitelist 2.2 + 4 시나리오 replay | `R04-DI-A1~A5` |
| §10.3 LLM | LI Anthropic + 로컬 default + Codex 옵션 A + **Gemini 차단** + LLM 역할 매핑 | `R04-LI-A1~A5` |
| §10.4 Auth & Secret | AI Hybrid + 8 시크릿 inventory + Token rotation + 5분 revoke + filter 확장 | `R04-AI-A1~A8` |
| §10.5 Observability & Notification | OI 5.2 baseline + Prom light + Telegram + 36 metric + Dashboard 4종 + HITL 4-channel | `R04-OI-A1~A9` |
| §10.6 LOCAL 정책 통합 | round-02/03/04 매트릭스 통합. 누적 16 SaaS-FLAG 차단 + 신규 [LOCAL-BLOCKED-POLICY] | `R0{1,2,3,4}-X-local-execution-matrix` + `saas-flag-inventory` |
| §10.7 실패 모드 + 복구 | 각 영역 failure matrix + 5분 revoke + 30분 DR + circuit breaker | `R04-AI-A6/A8` + `R04-BI-A6` |
| §10.8 운영 SOP | KIS 24h refresh + IBKR 일요일 01:00 ET + 분기 mock drill + 분기 secret rotation + Langfuse 한시 | `R04-BI-A6` + `R04-AI-A5` |
| §11 안전 게이트·HITL | R02-AT-A8 3대 절대 + kill-switch + circuit breaker + HITL 4-channel (CC permission + Telegram + Desktop + SMTP) | `R02-AT-A8` + `R03-VQ-A5` + `R04-OI-A8` |
| §12 자율성 ramp | L0-L3 + 자동 강등 트리거 (ECE > 0.15 / κ < 0.4 / 거부 3회 연속) | `R02-EM-A8` |
| §15 디렉토리 구조 | state.yaml + outputs/ + checkpoints/ + transitions.yaml + journal/ + tick-cache/ + dlq/ + dedup.sqlite | `R03-SR-A1` |
| §16 LOCAL 정책 | round-02/03/04 매트릭스 통합 + LOCAL 카테고리 7종 정의 | `R04-X-local-execution-matrix` §G |
| §17 회귀·승급 게이트 | 4 시나리오 replay (2008-09/2020-02/2022-01/2024-08), schema rate ≥99%, paper-backtest gap ≤0.5, live-paper ≤25% | `R02-EM-A6/A7` + `R04-DI-A5` |
| §18 점진적 강화 로드맵 | Phase 1 (1-2주 Rapid) → Phase 2 (4-6주 Balanced) → Phase 3 (8-12주 Full-Defensive) | `R03-X-phase234-synthesis` |
| §19 비용 모델 | Anthropic + Codex burn rate + Telegram free + Prom OSS + 로컬 LLM HW 1회 | `R04-LI-A1` + `R04-OI-A9` |
| §20 향후 round 발주 | round-05 (법·세·규제) / round-04b (broker/data 보조) / round-02b (Claude Code 미해소) / round-06 (이론 보충) | `R04-X-axes-introduced` §C-F |

### §5.2 PRD 가 반드시 명시해야 할 정량 임계

`R03-X-phase234-synthesis` + `R04-X-phase234-synthesis` 합집합:

- L0~L3 ramp + 강등 트리거: schema rate, ECE, live-paper divergence, 사용자 거부 횟수. [`R02-EM-A8`]
- 재시도 예산: 글로벌 50회/run, task 당 max 3 (BR-5/4 max 2). [`R02-AR-A5` + ULW I-3]
- HITL 3대 절대: 신규 주문, 손절 변경, 사이즈 증액 — L3 양보 불가. [`R02-AT-A8`]
- 회귀: schema rate ≥99%, paper-backtest gap ≤0.5, live-paper divergence ≤25%. [`R02-EM-A6/A7`]
- 재해 복구: RPO 5분, RTO 30분, 분기 1회 mock drill. [`R02-AR-A8` + `R04-AI-A8`]
- 컨텍스트: task 당 fresh session, 24h+ 금지, PreCompact dump. [`R02-PI-A7`]
- Kill-switch: 일일 PnL ≤ -2%, ECE > 0.15 (4주), κ < 0.4, 사용자 3회 연속 거부.
- KIS dedup: SQLite WAL 5초 윈도우, deterministic key. NULL = InFlightUnknown → HITL. [`R03-SR-A7` + `R04-BI-A4`]
- Skill body cap: 5K tokens/skill, 25K total, paths 스코핑 강제. [`R02-PI-A5`]
- CLAUDE.md: 메인 200 lines 미만, 정책 @import. [`R02-PI-A3`]
- Broker circuit breaker: consecutive_failures ≥ 3 OR error_rate_5m > 30% → OPEN + order block. [`R04-BI-A6`]
- KIS access_token refresh: 만료 1h 전 자동 또는 401 응답 시, 3회 재시도 (5/15/60s) → Telegram alert. [`R04-BI-A6`]
- Data rate limit budgets: SEC EDGAR 10/sec / FRED 2/sec / Polygon Starter unlimited / Finnhub Free 60/min / Alpha Vantage Free 25/day (2.2 incompatible). [`R04-DI-A4`]
- Bulk-cache job 초기: 80-150GB 디스크, 24-72h wallclock. [`R04-DI-A2`]
- Langfuse v3 시스템 요구: Clickhouse 2 vCPU + 4-8GB RAM 최소 + 100GB+ 디스크. **16GB RAM PC 부적합**. [`R04-OI-A2`]
- Telegram bot 운영: 토큰 + `TELEGRAM_ALLOWED_USERS` whitelist + 2FA + outgoing message secret filter. [`R04-OI-A6` + `R04-AI-A7`]

### §5.3 PRD 가 피해야 할 함정 (반증 사례 기반)

`R03-X-phase234-synthesis` + `R04-X-phase234-synthesis` 합집합 (중복 제거):

1. **Verification 자체를 KPI화 금지** — Goodhart 함정. outcome (PnL, Brier) 과 cross-validate. [`R02-EM-A9`]
2. **Self-Refine 매매 판단 적용 금지** — Huang 2024 ICLR oracle 없으면 정확도 하락. [`R02-AT-A8`]
3. **Single session 24h+ 금지** — 환각 + compaction. [`R02-PI-A7`, `R02-AR-A2`]
4. **Cloud sync 폴더 SOT 금지** — OneDrive/iCloud lock 무시 + -wal 미동기화. [`R02-AR-A2/A4`]
5. **Agent Teams 24/7 backbone 금지** — EXPERIMENTAL + lead SPOF. [`R02-PI-A2`]
6. **LLM seed 기반 결정성 가정 금지**. [`R02-AT-A6`]
7. **Worker-to-worker direct messaging 금지**. [`R02-PI-A2`]
8. **`/fork-session` 3개 동시 호출 신뢰 금지** — 5-15% 실패율. [`R02-LM-A4`]
9. **Reflexion lesson 무비판 누적 금지** — regime tag + 90일 decay + outcome-based weighting. [`R02-AT-A2`]
10. **Saga compensation 완전 복구 가정 금지** — 슬리피지 한계. [`R02-AT-A6/R02-AR-A5`]
11. **Gemini CLI oauth-personal 우회 강행 금지** — Google 2026-04 ToS, 계정 정지. [`R04-LI-A4`]
12. **Cloud sync 폴더 내 secrets.sops.yaml 평문 디코딩 금지** — 암호문 OK, 평문 [LOCAL-MEMORY-ONLY]. [`R04-AI-A4`]
13. **macOS LaunchDaemon user keychain 접근 가정 금지** — LaunchAgent 의무. [`R04-AI-A3`]
14. **KIS dedup row 작성 ↔ broker call 사이 process 죽음 → cached NULL response 오해 금지** — NULL = "in-flight unknown" HITL. [`R03-SR-A7` + `R04-BI-A4`]
15. **Langfuse 풀스택 16GB RAM 트레이딩 PC 공존 금지** — Clickhouse OOM swap → 주문 지연. [`R04-OI-A2/A9`]
16. **yfinance 장기 의존 금지** — 2026-05 rate clamp + ToS gray. Tiingo+Stooq+FMP 마이그레이션. [`R04-DI-A1`]
17. **KIS access_token 을 sops 평문 저장 금지** — 24h 자동 회전, OS keyring 만. [`R04-AI-A2/A3`]
18. **단일 YubiKey 운영 금지** — #1 + #2 + software fallback 3중 의무. [`R04-AI-A2`]
19. **IBKR daily restart 무시 금지** — Auto Restart + IBC + 일요일 alert. [`R04-BI-A6`]
20. **Telegram 메시지에 raw response/prompt 포함 금지** — output_secret_filter outgoing 적용. [`R04-AI-A7` + `R04-OI-A6`]

### §5.4 PRD 작성 시 anchor ② 추가 제약 명시

`R04-X-anchor-check`:
- OpenAI Codex 우회 호출 **옵션 A 채택** — codex-plugin-cc 2026-03 공식, ChatGPT 구독.
- OpenAI API key 직접 호출 **금지** — 사용자 의지.
- Gemini CLI oauth-personal 우회 **차단** — Google ToS 위반 [LOCAL-BLOCKED-POLICY].
- Gemini Vertex AI API key **금지** — 사용자 의지. round-05 의지 변경 검토 보존.

---

## §6. 남은 공백 (추가 조사가 필요한 영역)

> 본 통합이 **다루지 않은 축**의 목록. PRD §20 "향후 round 발주" 입력.

### §6.1 Round-05 (법·세·규제) 전달 사항 [10항]

`R04-X-axes-introduced.md §C`:

| ID | 항목 | 우선순위 |
|---|---|---|
| 05-1 | Gemini Vertex AI API key 합법 경로 비용 모델 (사용자 의지 변경 시) | High |
| 05-2 | 자본시장법 audit trail 5년 보존 의무 | High |
| 05-3 | 개인정보 국외이전 (Telegram 자동매매 메타데이터) | Med |
| 05-4 | KR 양도세 + ISA + 연금계좌 분기 자동 적용 | Med |
| 05-5 | US qualified dividend + REIT/BDC + W-8BEN 자동 분류 | Med |
| 05-6 | 자동매매 등록 의무 (개인 vs 법인) | High |
| 05-7 | 변호사 자문 시점 결정 (자본 규모별) | Med |
| 05-8 | OpenAI Codex burn rate 실측 + ChatGPT 구독 한도 운영 | Med |
| 05-9 | broker IP allowlist + 동적 IP/DDNS 자동화 (KIS 법인) | Low (개인 우선 무관) |
| 05-10 | 다중 PC 동기화 시 시크릿 매니지먼트 | Med |

추가 round-05 후보 (round-02 누적): causal inference / bandit / adversarial / training cutoff leakage / false negative cost / behavioral metrics / world models / counterfactual planning / mechanistic interpretability — round-06 로 이전.

### §6.2 Round-04b (broker / data 보조 미해결) [10항]

`R04-X-axes-introduced.md §D`:

KIS WebSocket H0STCNI0 protocol / 키움 REST 정확 idempotency / LS REST IP 고정 / IBKR 일요일 01:00 ET 자동화 / IBKR KRX market data fee / Multi-account dedup namespace / BOK ECOS 정확 rate limit / KRX OTP 세션 lifetime 측정 / yfinance 대체 마이그레이션 / Polygon vs Finnhub WS 정량 비교.

### §6.3 Round-02b (Claude Code · LLM 미해소 사양) [30항]

`R02-X-new-research-candidates.md` + `R04-X-axes-introduced.md §E`:

apiKeyHelper 보안 / CLAUDE_CODE_REMOTE / Effort level / maxResultSizeChars / batch API / 한국어 금융 fine-tune / MCP local model tool use / speculative decoding / 1차 추측 minor 업데이트 호환성 / Plugin marketplace SaaS 면적 / Claude Code OTel export / codex-plugin-cc Anthropic 차단 가능성 / Console API key usage endpoint 폴링 / PostToolUseFailure semantics / disableSkillShellExecution 등.

### §6.4 Round-06 (이론 보충) [8항]

`R04-X-axes-introduced.md §F`:

causal inference / multi-armed bandit / adversarial robustness / training cutoff leakage / false negative cost / Langfuse v3→v4 migration / Per-symbol FSM ROI / Guard DSL.

### §6.5 본 통합이 다루지 않은 면적 (3층위 역방향 점검)

`R04-X-anchor-check.md §3층위`:

1. 자본시장법 audit trail 보존 (자동주문 5년) — round-05
2. 개인정보 국외이전 (Telegram 트레이딩 메타데이터) — round-05
3. KR 양도세 + W-8BEN + qualified dividend 자동화 — round-05
4. 다중 PC 동기화 (노트북 + 데스크탑) 환경별 시크릿 매니지먼트 — round-04b
5. NUC/N100 mini-PC obs 서버 비용·전력 ROI — 미정량
6. OpenAI Codex 사용량 ChatGPT 구독 한도 — 실측 미실시
7. broker IP allowlist + 동적 IP/DDNS 자동화 — 한국 broker 정책 정독 필요
8. 멀티 account (개인 + ISA + 법인) dedup namespace 확장
9. Gemini Vertex AI API key 합법 경로 비용 모델 — 사용자 의지 변경 시

`R02-X-new-research-candidates.md §3층위`:

10. **사용자 신뢰 형성의 정성적 면** — 메트릭으로 환원 안 됨 (예: "이 시스템을 믿어도 되는가") — round-04 운영성 (별도)
11. **시스템 evolution roadmap** — 1년 후 / 3년 후 비전 (별도 PRD)
12. **하드웨어 evolution** — NVIDIA Blackwell / Apple M5 등 가정용 LLM HW 향후 3년 변화

### §6.6 R01-X-assumptions-needed 12항 (PRD 진입 전 자가진단 의무)

`R01-X-assumptions-needed.md`:

Anthropic 플랜 / OS / PC 24h 가용성 / 브로커 / 빈도 / 종목 수 / 자본 규모 / 자율성 / 코딩 능력 / 시장 / LLM 병행 / 보관 기간. **미답 시 default 가정 사용 + PRD §1 에 명시 의무**.

---

## §7. 통합 자기 점검

### §7.1 1층위 — 통합 누락 점검

| 차수 | 통합된 raw | 통합된 digest | 통합된 crosscut | 누락 |
|---|---|---|---|---|
| Round-01 | 4/4 | 23/23 (§2.1) | 7/7 (anchor / saas / unverified / assumptions / parking / parking-merged 인용) | 없음 |
| Round-02 | 5/5 | 41/41 (§2.2 8+8+8+8+9) | 5/5 (anchor / saas / local / cross-fact / new-candidates 인용) | 없음 |
| Round-03 | 5/5 | 37/37 (§2.3 7+7+7+8+8) | 5/5 (anchor / saas / local / axes / phase234) | 없음 |
| Round-04 | 5/5 | 34/34 (§2.4 7+5+5+8+9) | 5/5 (anchor / saas / local / axes / phase234) | 없음 |
| `_meta/` | n/a | n/a | 3/3 (schema / naming / axes-taxonomy 인용 — `_meta/axes-taxonomy.md` 직접 본문 미인용, INDEX 경유) | 직접 인용 없음 (단, axes-taxonomy 의 canonical 매핑은 §2/§3 에 흡수됨) |

→ **통합 누락 0건**.

### §7.2 2층위 — final-research.md 를 PRD 입력으로 쓸 때 무너지는 지점

1. **C7/C8 (Anthropic Max 한도 + API 단가)**: partial verified 만 됨. PRD §1 에서 비용 모델 작성 시 공식 page 검증 의무.
2. **C5 (WebFetch / WebSearch 사용 빈도)**: round-01 ↔ round-03 ↔ round-04 사이 강도 불일치 — PRD §16 명시 의무.
3. **X3 (LM Anthropic main vs LI 로컬 LLM 비용)**: BR-5/4 만 main 결정은 본 문서가 명시. PRD §10.3 + §8 에서 BR 별 매핑 명확화 의무.
4. **X7 (DI Heavy cache 80-150GB vs 16GB PC)**: 디스크 가정 충돌. PRD §1 자가진단 12 → 13 항 (디스크 용량 추가) 의무.
5. **F1-F11**: 미해결 사실 11개. PRD 진입 전 F1/F2 검증, F3-F10 round-04b 발주.
6. **Round-04 raw BI/OI compressed**: 압축 verbatim — 원본 누락 없으나 일부 정량값 소실 가능. 본 문서 §2.4.1/§2.4.5 의 정량은 digest 기반.

### §7.3 3층위 — 본 통합이 "다루지 않은 것"

§6.5 + §6.6 에 명시. 핵심 누락:
- 법·세·규제 (round-05 미실행)
- 사용자 신뢰 형성 정성적 면
- 시스템 evolution roadmap (1-3년)
- 하드웨어 evolution

이들은 PRD §20 의 "본 PRD 다루지 않음 / 후속 round" 절에 명시 의무.

---

## §8. 사용 안내

1. **PRD 작성자 진입점**: 본 문서 §0 → §1 (시스템 개요) → §5 (골격 권장) 순.
2. **상세 데이터 필요 시**: §2 (축별 종합) → 본문 인용 ID (`R02-PI-A1` 등) → `prompt/prd-research/round-XX/digest/*.md` 직접 참조.
3. **선택지 비교**: §3 매트릭스 + LOCAL 태그.
4. **위험 회피**: §5.3 함정 20개.
5. **사용자 결정 의무**: §4.1 C7/C8, §4.4 자가진단 12항, §6.1 round-05.
6. **후속 round 발주**: §6 + `R04-X-axes-introduced.md` §C-F.

본 문서는 PRD 진입 시 단일 입력으로 사용 가능. PRD §골격은 §5.1 표 그대로 사용 권장. 단정적 결론은 §5.1 의 "권장 default" 표기에 한정되며, 사용자 최종 결정은 PRD 진입 후 별도 승인.

---

**End of Final Research Integration Document.**
