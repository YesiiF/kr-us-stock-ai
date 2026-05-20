# CLAUDE — KR + US Stock AI Investment (Child System)

> 자식 시스템 전용 Claude Code 지시서. 본 시스템에서 작업 시 본 파일을 반드시 읽고 적용.
> 부모 시스템 지시는 `/CLAUDE.md` (AgenticWorkflow 일반 정책).

## 시스템 정체성

- **이름**: KR + US Stock AI Investment Automation System
- **부모**: AgenticWorkflow (DNA 유전 — `soul.md §0`)
- **목적**: 한국+미국 주식 AI 투자. **대시보드에서 현재 Claude 에 있는 투자관련 스킬 구현할 수 있도록 해.**
- **실행**: 사용자 로컬 PC 전용 (Windows 11 default). SaaS·클라우드 호스팅 금지.

## 절대 기준 (자식 — 부모 절대 기준 1/2/3 상속 + 추가 제약)

### Anchor ① 품질 절대우선
속도·토큰 비용·작업량·분량 완전 무시. 297 tests / coverage 93.63% / ruff clean / 14 ADR 유지.

### Anchor ② 로컬 실행 불변 + LLM 정책

**LLM 접근 (ADR-012)**:
- ✅ Anthropic Claude Code (host OAuth)
- ✅ OpenAI Codex via `codex-plugin-cc` (ChatGPT 구독)
- ✅ 로컬 LLM (Qwen3-32B / Llama 3.1 70B)
- ❌ **Gemini CLI oauth-personal 우회** = `[LOCAL-BLOCKED-POLICY]` (Google 2026-04 ToS)
- ❌ 어떤 형태의 API key 환경변수 직접 사용

**자동 차단 hooks (이미 활성)**:
- `block_gemini_cli.py` — Gemini CLI 호출 차단
- `block_api_key_envvars.py` — API key envvar 차단
- `block_cloud_sync_sot.py` — Cloud sync 폴더 + SOT 파일 조합 차단

### Anchor ③ 승인 후 산출
- 코드/문서 수정 전 항상 사용자 승인.
- HITL 3대 절대 (신규 주문 / 손절 변경 / 사이즈 증액) L3 자율 단계에서도 양보 불가.

## SOT + RLM 불변

- **단일 writer**: `state.yaml` = agentic-orchestrator only (engine.state_manager.StateManager).
- **append-only**: `journal/*.jsonl` / `rlm/pointers/*.yaml` 절대 modify·delete 금지.
- **lock 계층** (ADR-008): state.yaml > dedup.sqlite > journal > outputs > hitl > rlm.

## 5-Layer 아키텍처 (ADR-011)

```
L0 Dashboard      Streamlit (Phase 1) → NiceGUI (Phase 2-3, ADR-003)
L1 Daemon         trigger_watcher + health_monitor (24/7)
L2 Orchestrator   Centralized (ADR-001, Swarm reject) — state.yaml 단독 writer
L3 Subagents      24 agents — 격리 context, summary 회수만
L4 /fork-session  scenario branching (max 2 concurrent)
```

## 주요 invariant (위반 금지)

1. **agent .md `disable-model-invocation: true`** — kr-order-router / us-order-router 는 LLM 자동 호출 차단.
2. **KIS dedup `InFlightUnknown`** — NULL response 시 자동 retry 금지 (Knight Capital 회피, ADR-002). 즉시 HITL escalation.
3. **circuit OPEN** — consecutive ≥ 3 OR error_rate_5m > 30% 시 broker 호출 차단.
4. **5채널 HITL first-responder-wins** — dashboard / cc-permission / Telegram / win11toast / SMTP. per-request SingleWriterLock (ADR-006).
5. **Cloud sync 폴더 내 SOT 금지** — OneDrive / iCloud / Dropbox / GoogleDrive.
6. **Anthropic Max 한도 / API 단가** — F1/F2 partial verified (PRD §13). 공식 page 검증 의무.

## 언어 정책 (ADR-004)

- **내부 영어**: `engine/*.py`, `.claude/agents/*.md`, `.claude/skills/**/SKILL.md`, `.claude/hooks/scripts/*.py`, `tests/**/*.py`, 3 quality docs, `pyproject.toml`, `step-registry.yaml`, `agent-dispatch-map.yaml`.
- **한국어 사용자 대면**: `engine/dashboard/**/*.py` (Streamlit UI strings), `STATUS.md`, `PRD.md`, `workflow.md`, `workflow-coding.md` (사용자 결정 — 01-3 타협 승인).
- **번역 SOT**: `translations/glossary.yaml` (101 entries — 부모 26 + 자식 75). `@translator` subagent 가 모든 사용자 노출 deliverable 의 번역 담당.

## TDD 의무 (ADR-010)

- 모든 public function: red-green-refactor + Hypothesis property test + mutmut 70%+.
- 신규 코드 PR: ruff clean / mypy strict / pytest 90%+ coverage.

## 코드 위치

| 카테고리 | 경로 |
|---|---|
| Execution engine | `engine/` (29 모듈) |
| Subagents | `.claude/agents/` (24 자식 + 3 부모 = 27) |
| Skills | `.claude/skills/` (21 자식 + 2 부모 = 23) |
| Hooks | `.claude/hooks/scripts/` (5 자식 + 13 부모 = 18) |
| Slash commands | `.claude/commands/` (부모 + 자식 신규) |
| Tests | `tests/unit/` + `tests/property/` (24 files, 297 tests) |
| Quality docs | `code-convention.md` + `architectural-decision-records.md` + `code-quality-guide.md` |
| Config | `pyproject.toml` + `step-registry.yaml` + `agent-dispatch-map.yaml` + `.streamlit/config.toml` |
| Runtime SOT | `.workflow/` (gitignored) |
| Glossary | `translations/glossary.yaml` |

## CLI 진입점

```bash
# Workflow engine (deterministic spine)
python -m engine.workflow_engine next-step
python -m engine.workflow_engine get-dispatch <step_id>
python -m engine.workflow_engine transition --to <STATE>
python -m engine.workflow_engine initialize --workflow-id <id> --workflow-kind <kind>
python -m engine.workflow_engine current-state

# Dashboard (Streamlit, localhost only)
streamlit run engine/dashboard/streamlit_app.py
# → http://localhost:8501

# Tests
python -m pytest --cov=engine -q
python -m ruff check engine tests
python -m mypy engine
```

## 코드 변경 프로토콜 (부모 CCP 상속)

새 모듈 / 변경 전 반드시:
1. **의도**: 변경 목적 1문장.
2. **영향**: 직접 의존 / 호출자 / 데이터 모델 / 테스트 / 설정 / 문서.
3. **설계**: 단계별 계획 + 결합도↓·응집도↑ 검토 + ADR 추가 여부.

분량 제한: function ≤ 50 lines, module ≤ 500 lines, cyclomatic ≤ 10 (`code-quality-guide.md`).

## 게이트 체크리스트 (PR 머지 전)

1. `ruff check engine tests` — clean
2. `ruff format --check engine tests` — clean
3. `mypy engine` — strict pass
4. `pytest -q --cov=engine --cov-fail-under=90`
5. SOT invariant 위반 0 (test_concurrency 통과)
6. 신규 ADR 가 있다면 `architectural-decision-records.md` 등재
7. 신규 public API 의 docstring 완비

## 관련 문서

- 부모: `/CLAUDE.md`, `/AGENTS.md`, `/soul.md`
- 자식 PRD / 설계: `/PRD.md`, `/prompt/workflow.md`, `/prompt/workflow-coding.md`
- ADR: `/architectural-decision-records.md` (14 ADR)
- 진행 상황: `/prompts/STATUS.md`
- 통합 조사: `/prompt/prd-research/final-research.md`

---

> 본 파일은 자식 시스템 작업 시 의무 참조. 갱신 권한: 사용자 명시 승인 후만.
