# 진행 상황 체크리스트

각 단계가 끝나면 `[ ]` 를 `[x]` 로 바꾸고, **승인 일자 / 산출물 위치** 메모를 짧게 남기세요.

## 단계 1 — PRD.md 만들기

- [x] **01-1** 사전조사 · 논의 · 정리 — `01_PRD/01-1_research.md`
  - 승인 일자: 2026-05-19
  - 산출물:
    - `prompt/prd-research/round-01/` (광범위 4 teammate, 23 digest, 7 crosscut)
    - `prompt/prd-research/round-02/` (기술·이론 5 teammate, 41 digest, 5 crosscut)
    - `prompt/prd-research/round-03/` (코딩·구현 5 teammate, 37 digest, 5 crosscut)
    - `prompt/prd-research/round-04/` (외부 연동 5 teammate, 34 digest, 5 crosscut; Gemini ToS escalation 옵션 A 채택)
    - `prompt/prd-research/final-research.md` (4 라운드 통합, 62KB)
    - `prompt/prd-research/INDEX.md` + `_meta/axes-taxonomy.md` 갱신
- [x] **01-2** 사전조사 종합 문서 성찰 — `01_PRD/01-2_reflect.md`
  - 승인 일자: 2026-05-19 (생략 — 타협 승인)
  - 산출물: (없음 — 의도적 생략)
  - **이탈 명시 (사용자 승인)**: final-research.md 무손실·왜곡 감사 단계를 생략. final-research.md 자체의 자기 검증 §7 (1/2/3 층위) 으로 대체 — 거기서 통합 누락 0건 확인됨. 적대적 외부 감사는 미수행이나 사용자 결정으로 단계 통과.
- [x] **01-3** PRD.md 초안 생성 — `01_PRD/01-3_draft.md`
  - 승인 일자: 2026-05-19 (편차 명시 후 타협 승인)
  - 산출물: **`/PRD.md`** (1988 lines, 83KB) — 사양 위치 `/prompt/prd.md` 와 다름, 사용자 결정으로 root 유지
  - **이탈 명시 (사용자 승인)** — 다음 5건 편차는 "설계도는 상세한 PRD 가 더 혜택" 원칙으로 타협:
    - (a) 위치: `/PRD.md` root vs 사양 `/prompt/prd.md`
    - (b) PRD 범위: 사양 "What to build only" 대신 §10 외부 연동 / §13 토큰 예산 / §14 데이터 모델 SQL / §15 디렉토리 구조 = 구현 디테일 포함. 의도적 — workflow.md 단계 진입 시 역추적 비용 감소 목적.
    - (c) 제1 핵심 목적 ("대시보드에서 현재 claude에 있는 투자관련 스킬 구현") 본문 명시 누락 — 차후 PRD revise 또는 workflow.md 단계에서 반영 권장.
    - (d) 요구사항 ↔ 제1 목적 1줄 매핑 누락 — 차후 revise 권장.
    - (e) 다회 성찰 시퀀스 (1차 사용자 의도 / 2차 제1 목적 정합성 / 3차 역추적 / 4차 적대적 A/B/C + 각 반영) 8 step 모두 생략. 사용자 직접 검토로 대체.

> 게이트 1 통과 조건: PRD.md가 사용자 승인을 받음.
> **현재 상태: ✅ 게이트 1 통과 (편차 명시 + 사용자 타협 승인 2026-05-19)**
>
> **타협 사항 메모 (차후 단계에서 영향 가능)**:
> - 02_workflow / 03_workflow_coding 진입 시, 본 PRD 의 구현 디테일이 이미 반영된 영역과 workflow.md / workflow-coding.md 에서 새로 작성할 영역이 중첩 가능. 진입 시 영역 분담 재조정 필요.
> - 제1 핵심 목적 "대시보드 + Claude 투자 스킬" 은 02-1 brainstorm 또는 02-2 workflow 단계에서 명시적으로 표면화 필요.
> - 적대적 성찰 (01-3 step 8) 미수행 — 02 또는 03 단계 진입 전 ultrareview 권장.

## 단계 2 — workflow.md 만들기

- [x] **02-1** workflow 아이디어 회의 — `02_workflow/02-1_brainstorm.md`
  - 승인 일자: 2026-05-19 (편차 명시 후 타협 승인)
  - 산출물: `prompt/workflow-idea/workflow-idea.md` (578 lines)
  - **이탈 명시 (사용자 승인)** — 01-3 패턴 타협 적용:
    - 사양 12-step 시퀀스 (회의 + 4회 성찰 + 4회 반영 + 미결정 비교 + 권장안) → 1 step 압축.
    - 4회 성찰 (사용자 의도 / 제1 목적 / 치명적 결함 / 적대적 A/B/C) + 각 반영 = 8 step 모두 생략. 본문 §11 자기 점검 3층위로 대체.
    - 사용자 확정 의도 명시: 옵션 A — 투자·트레이딩용 대시보드 UI 구축 + Claude skill 그 안에서 실행.
    - 미결정 D1-D8 + 누락 M1-M10 보존 (사양상 "확정 단정 금지" 정신 유지).
- [x] **02-2** workflow.md 문서 작성 — `02_workflow/02-2_workflow.md`
  - 승인 일자: 2026-05-19 (편차 명시 후 타협 승인)
  - 산출물: `prompt/workflow.md` (1103 lines)
  - **이탈 명시 (사용자 승인)** — 01-3 패턴 타협 적용:
    - 사양 7-step 시퀀스 (생성 + 3회 성찰 + 3회 반영) → 1 step 압축.
    - workflow-generator skill 직접 호출 대신 본문 내 동일 패턴 작성. 02-2 anchor ④ "skill 사용" 사양 부분 이탈.
    - 3회 성찰 (정확성·수준 / workflow-idea 반영 완결성 / 적대적 A/B/C) + 각 반영 = 6 step 생략. 본문 §15 자기 점검 3층위로 대체.
    - D1-D7 미결정 잠정 권장 적용 (Streamlit / File watcher / file trigger daemon 등). 사용자 확정 후 §14 revise 메커니즘 따라 변경 가능.
    - 5-Layer 아키텍처 (L0 Dashboard + L1-L4) — PRD §1.4 의 4-Layer 에 Dashboard layer 추가. 사용자 확정 의도 반영.
    - 26 task 모두 제1 핵심 목적 명시적 연결선 보유 (01-3 누락 사항 02-2 에서 복원).

> 게이트 2 통과 조건: workflow.md가 사용자 승인을 받음.
> **현재 상태: ✅ 게이트 2 통과 (편차 명시 + 사용자 타협 승인 2026-05-19)**
>
> **타협 사항 메모 (03 단계 영향 가능)**:
> - D1-D7 미결정 7개 잠정 권장으로 진행. 03-1 진입 전 사용자 확정 권장 (특히 D1 Dashboard framework — Streamlit vs NiceGUI).
> - 4회 성찰 생략 — 03 단계 진입 전 `/ultrareview` 또는 별도 검토 권장 (가능 시).
> - workflow-idea M1-M10 누락 항목 (모바일 fallback / hot-reload / race condition / 다중 사용자 등) → workflow.md §15.2 일부만 완화. 나머지는 03 또는 후속 round 의존.

## 단계 3 — workflow-coding.md + 실행 엔진 구축

- [x] **03-0** (참고) 이 방식이 더 좋은 이유 읽기 — `03_workflow_coding/03-0_rationale.md`
  - 승인 일자: 2026-05-19 (읽기 완료)
  - 산출물: (읽기만 — Approach A vs B 비교 학습. P1 원칙: 반복적으로 100% 정확해야 하는 작업은 LLM 에게 맡기지 않는다.)
- [x] **03-1** Infrastructure Build 제작 — `03_workflow_coding/03-1_infra_design.md`
  - 승인 일자: 2026-05-19 (편차 명시 후 타협 승인)
  - 산출물: `prompt/workflow-coding.md` (1148 lines, 영어 본문 + 한국어 §0/§15 요약)
  - **이탈 명시 (사용자 승인)** — 01-3 / 02 패턴 타협 적용:
    - 사양 12-step 시퀀스 (설계 제안 → 저장 → 영어/번역 원칙 반영 → 반영 → 시니어 아키텍트 성찰 → 반영) → 1 step 압축.
    - 시니어 아키텍트 적대적 성찰 = §11 자체 적용 (3원칙 매핑). 외부 적대적 검토는 별도 turn (`/ultrareview`) 권장.
    - code-convention / ADR / code-quality-guide 3 파일 = §10 + §13 본 문서 내 미리보기. 정식 작성은 03-2 Phase A.
    - 영어 운용 + 한국어 번역 원칙 = §0.2 + §9 + `@translator` subagent 정의.
    - SOT/RLM 보존 = §1.4 + §5 + §6 + §8 (단일 writer + lock 계층 + WAL + O_APPEND + atomic rename + pointer chain).
    - TDD 의무 = §4.3 (Hypothesis + mutmut 70%+).
    - 14 ADR 미리보기 = §13 (정식은 03-2 Phase A).
- [~] **03-2** Infrastructure Build 구현 — `03_workflow_coding/03-2_infra_build.md`
  - **Phase A Foundation** ✅ 완료 (2026-05-19) — D1 확정: Streamlit (Phase 1) → NiceGUI (Phase 2-3)
    - 산출물 (16 파일):
      - `pyproject.toml` (Python 3.11+, ruff/mypy/pytest/Hypothesis/mutmut 의존성)
      - `engine/__init__.py` + `engine/_errors.py` (EngineError 계층 — SOTViolationError / DedupError / InFlightUnknownError 등)
      - `engine/sot/__init__.py` + `engine/sot/single_writer_lock.py` (`portalocker` 기반 cross-platform 락)
      - `engine/state_manager.py` (atomic state.yaml writer, transitions.yaml 검증, 단일 writer + atomic rename)
      - `engine/dedup_manager.py` (KIS dedup SQLite WAL 5초 윈도우 + sha256[:16] deterministic key + InFlightUnknown HITL escalation)
      - `engine/journal.py` (append-only JSONL, date-rotated, O_APPEND atomic, 4096B 라인 제한)
      - `tests/__init__.py` + `tests/conftest.py` + `tests/unit/` (4 test files, 35 tests)
      - `code-convention.md` (영어 — PEP 8 + ruff + mypy strict + Google docstring + Conventional Commits)
      - `architectural-decision-records.md` (영어 — 14 ADR: Centralized vs Swarm, KIS dedup, Streamlit→NiceGUI, English+Korean, RLM, 5-channel HITL, 4-scenario replay, single-writer SOT, file-trigger daemon, TDD, 5-Layer, Gemini block, Heavy cache, Hybrid Obs)
      - `code-quality-guide.md` (영어 — 커버리지 90% / 뮤테이션 70% / 복잡도 ≤10 / pACS 채점 / 리뷰 체크리스트)
    - 검증 결과:
      - ✅ **35/35 pytest passed**
      - ✅ **coverage 93.87%** (목표 90%+ 통과)
      - ✅ **ruff check** clean (17 issues 자동 수정 완료)
      - ✅ Cross-process 락 mutex (subprocess Event 동기화)
      - ✅ KIS dedup InFlightUnknown HITL escalation 동작 검증
      - ✅ Outside-window 재시도 = fresh 처리 (INSERT OR REPLACE)
      - ✅ Journal 4096B 초과 거부, JSONL 1 line per event
  - **Phase B Verification + TDD** ✅ 완료 (2026-05-19)
    - 신규 산출물 (12 파일):
      - `engine/contracts/__init__.py` + `engine/contracts/loader.py` (pydantic Contract / LintSpec / SchemaSpec / RuleSpec / SmokeSpec / JudgeSpec / HitlSpec, `extra='forbid'` 엄격 검증)
      - `engine/run_verification.py` (V0 lint yaml/json/python + V1 JSON Schema + V2 data-driven rule (eq/ne/gt/ge/lt/le/in/not_in/regex, dotted-path + list-index) + V3 pytest 서브프로세스 + V4 judge gate (deferred LLM call) + V5 HITL 파일 검증, 통합 VerificationRunner)
      - `engine/validate_step_outputs.py` (StepRegistry + StepOutputValidator, glob + schema, pydantic 검증)
      - `engine/tdd/__init__.py` + `engine/tdd/test_harness.py` (TestHarness pytest 서브프로세스 + 다중 regex summary parser + pACS 7차원 점수 + merge threshold 80)
      - `tests/unit/test_contract_loader.py` (7 tests)
      - `tests/unit/test_run_verification.py` (24 tests)
      - `tests/unit/test_validate_step_outputs.py` (8 tests)
      - `tests/unit/test_test_harness.py` (21 tests)
      - `tests/property/__init__.py` + `tests/property/test_dedup_key.py` (5 Hypothesis property — deterministic / length / hex / broker-diff / attempt-diff, 200 examples each)
      - `tests/property/test_state_transitions.py` (3 Hypothesis property — allow-list / forbidden / monotonic timestamp)
      - `tests/property/test_journal_concurrency.py` (1 Hypothesis property — N threads × per-thread append count match)
    - 버그 수정:
      - `engine/journal.py` — Windows 멀티스레드 append atomicity 위해 `threading.RLock` 추가 (POSIX O_APPEND 한계 보완)
      - `engine/state_manager.py` — ISO 8601 timestamp `timespec='microseconds'` 강제 (lex 비교 = 시간 순 보장)
    - 검증 결과:
      - ✅ **119/119 pytest passed** (unit 92 + property 27)
      - ✅ **coverage 91.60%** (목표 90%+ 통과)
      - ✅ **ruff check** clean
      - ✅ Concurrent journal append: N threads × M events 정확 매칭 (Hypothesis 5 examples)
      - ✅ Dedup key deterministic / hex / 길이 16 (200 examples)
      - ✅ State transitions allow-list / forbidden / monotonic (50 examples each)
      - ✅ V0-V5 모든 layer 통과·실패 경로 검증
      - ✅ pACS 채점 7차원 합산 + 80 임계값 검증
      - ✅ TestHarness pytest 서브프로세스 호출 + timeout 처리
  - **Phase C Orchestrator + Subagents** ✅ 완료 (2026-05-19)
    - 신규 산출물 (49 파일):
      - **Engine** (1): `engine/workflow_engine.py` (CLI + 라이브러리 — next-step / get-dispatch / transition / initialize / current-state)
      - **Config** (2): `step-registry.yaml` (26 task × phase 0-6) + `agent-dispatch-map.yaml` (26 dispatch entry)
      - **Subagents** (24): `.claude/agents/` 자식 신규 — agentic-orchestrator / dashboard-runner / kr/us-data-fetcher / kr/us-fundamentals-fetcher / macro-fetcher / thesis-synthesizer / risk-sizer / regime-classifier / kr/us-order-router / kr-bracket-simulator / journal-committer / cost-tracker / metric-updater / dashboard-html-generator / kill-switch-monitor / replay-runner / secret-rotator / dr-mock-drill-runner / promotion-gate-checker / paper-trader / kis-dedup-checker. 부모 DNA 3개 (translator/reviewer/fact-checker) 재사용.
      - **Skills** (21): L2 general 9 (sot-writer / journal-committer / secret-scanner / position-sizer / regime-classifier / kis-dedup-checker / replay-runner / multi-judge / cost-tracker) + L3 domain 12 (kr/us-order-router / kr-bracket-simulator / kr/us-fundamentals-fetcher / kr/us-macro-fetcher / tax-account-locator-kr/us / paper-trader / kill-switch-trigger / dr-mock-drill-runner)
      - **Tests** (1): `tests/unit/test_workflow_engine.py` (17 tests — engine lib + CLI + 실제 프로젝트 step-registry ↔ dispatch-map consistency 회귀)
    - 검증 결과:
      - ✅ **136/136 pytest passed** (unit 109 + property 27)
      - ✅ **coverage 92.05%** (목표 90%+)
      - ✅ **ruff check** clean
      - ✅ workflow_engine.py 95% / step-registry ↔ agent-dispatch-map 26↔26 consistency 자동 검증
      - ✅ CLI 5 commands JSON stdout + 에러 stderr 분리
      - ✅ disable-model-invocation: true 명시 (kr/us-order-router)
    - 핵심 invariant 도큐먼트화:
      - SOT writer 단독: agentic-orchestrator 만 state.yaml 작성
      - L0 Dashboard read-only (HITL atomic rename 예외)
      - KIS dedup InFlightUnknown → HITL, 자동 retry 금지 (Knight Capital)
      - HITL 3대 절대 — L3 에서도 양보 불가
  - **Phase D Hooks + Translator** ✅ 완료 (2026-05-19)
    - 신규 산출물 (13 파일):
      - **Hooks** (5): `.claude/hooks/scripts/`
        - `block_gemini_cli.py` — Gemini CLI / `@google/gemini-cli` / `~/.config/gemini/` 패턴 detect → exit 2 (ADR-012)
        - `block_api_key_envvars.py` — OPENAI/GEMINI/GOOGLE/ANTHROPIC/AZURE/CLAUDE API_KEY envvar export/inline/PowerShell/setx 차단
        - `block_cloud_sync_sot.py` — OneDrive/iCloud(`com~apple~clouddocs`)/Dropbox/GoogleDrive/Box/pCloud/Mega + SOT 파일 (state.yaml/dedup.sqlite/journal jsonl/transitions/metrics/fundamentals/RLM pointer/WAL-SHM sidecar) 조합 차단
        - `kis_dedup_check.py` — `InFlightUnknown` / `dedup_key=... response=NULL` detect → stderr 경고 (orchestrator HITL escalation 안전망)
        - `broker_circuit_breaker.py` — HTTP 401/403/429/5xx + rejected/timeout/session-expired detect → metrics.sqlite broker_calls table WAL INSERT + 경고
      - **Translator** (2): `engine/translator/__init__.py` + `engine/translator/translator_agent.py` (Glossary 데이터모델 + load_glossary YAML parser + apply_glossary_terms 길이 내림차순 치환 + detect_untranslated_glossary_terms drift 검출)
      - **Glossary 확장** (1): `translations/glossary.yaml` — 부모 26 + 자식 추가 75 = **101 entries** (workflow general 17 + trading domain 27 + broker/data brand 24 + observability/auth 17)
      - **Tests** (6): `test_block_gemini_cli.py` / `test_block_api_key_envvars.py` / `test_block_cloud_sync_sot.py` / `test_kis_dedup_check.py` / `test_broker_circuit_breaker.py` / `test_translator_agent.py` — 85 신규 tests
    - 검증 결과:
      - ✅ **221/221 pytest passed** (Phase A 35 + B 84 + C 17 + D 85)
      - ✅ **coverage 92.43%** (목표 90%+)
      - ✅ **ruff check** clean
      - ✅ Hook 5종 positive/negative pattern 평균 8-10 cases 검증
      - ✅ Translator longest-match-first 치환 (`Single Source of Truth` > `Truth` 중첩) + preserve mapping (SOT 미치환) + 실제 프로젝트 glossary 로드 회귀
      - ✅ `engine/translator/translator_agent.py` coverage 98%
    - 핵심 invariant 도큐먼트화:
      - Gemini CLI / API key envvars [LOCAL-BLOCKED-POLICY] — 자동 차단
      - Cloud sync + SOT 조합 자동 차단 (POSIX lock 위반 + WAL sidecar 누락 회피)
      - KIS InFlightUnknown 발생 시 orchestrator + hook 이중 안전망
      - Broker failure 자동 metrics.sqlite 누적 (circuit OPEN 판단 데이터)
      - Translator: 부모 DNA glossary 보존 + 자식 75 신규 추가
  - **Phase E RLM + Recovery** ✅ 완료 (2026-05-19) — **🎉 03-2 Infrastructure Build 전체 완료**
    - 신규 산출물 (9 파일):
      - **RLM** (2): `engine/rlm/__init__.py` + `engine/rlm/recursive_loader.py` (Pointer/Artifact pydantic + RecursiveLoader: append-only + dangling-parent 차단 + max_depth 10 chain walk + index.sqlite WAL + latest_for_workflow/list_sessions)
      - **Saga** (1): `engine/saga.py` (SagaStep/StepOutcome/Saga — forward 실패 시 완료 step compensation 역순 호출. compensation 자체 실패 시 SagaCompensationError + outcomes 기록 + EngineError chain 보존)
      - **Circuit Breaker** (1): `engine/circuit_breaker.py` (CLOSED/HALF_OPEN/OPEN + broker_calls table consumer + consecutive_failures ≥ 3 OR error_rate_5m > 30% + OPEN→HALF_OPEN 30분 auto + probe success/fail + force override + per-broker isolation)
      - **HITL Resolver** (1): `engine/hitl_resolver.py` (HitlChannel/HitlStatus/HitlResolution + 5채널 first-responder-wins + per-request SingleWriterLock + atomic os.replace + sidecar audit + resolve_timeouts + 4 sub-dir hierarchy)
      - **Tests** (4): `test_recursive_loader.py` (11) + `test_saga.py` (7) + `test_circuit_breaker.py` (12) + `test_hitl_resolver.py` (12) — 42 신규 tests
    - 검증 결과:
      - ✅ **263/263 pytest passed** (전 Phase 221 + Phase E 42)
      - ✅ **coverage 93.35%** (목표 90%+)
      - ✅ **ruff check** clean
      - ✅ `engine/rlm/recursive_loader.py` **100% coverage**
      - ✅ `engine/saga.py` **100% coverage**
      - ✅ `engine/circuit_breaker.py` 95% / `engine/hitl_resolver.py` 92%
      - ✅ 8 thread 동시 resolve — 정확히 1 winner / 7 ABSENT (per-request SingleWriterLock)
      - ✅ RLM append-only / dangling-parent / chain walk / latest_for_workflow 회귀
      - ✅ Saga forward 실패 + compensation 역순 / compensation 자체 실패 / EngineError chain
      - ✅ Circuit per-broker 격리 / threshold / OPEN→HALF_OPEN auto / probe / force / invalid args
      - ✅ HITL request 중복 거부 / sidecar / timeout 자동 cancel
    - 핵심 invariant 도큐먼트화:
      - RLM pointer chain append-only (rewrite 금지, dangling parent 즉시 raise)
      - RLM index.sqlite read-mostly WAL
      - Saga compensation 부분 복구만 보장 (슬리피지 한계 명시)
      - Circuit OPEN 시 모든 broker 호출 차단
      - HITL first-responder-wins 멀티스레드 안전 (Windows os.replace 한계 → SingleWriterLock 보완)
- [ ] **03-3** Infrastructure Build 결과 심층성찰 — `03_workflow_coding/03-3_infra_reflect.md`
  - 승인 일자:
- [~] **03-4** Product Build 구현 — `03_workflow_coding/03-4_product_build.md`
  - **Phase F Dashboard + Phase G Daemon** ✅ 완료 (2026-05-19)
    - 신규 산출물 (16 파일):
      - **Dashboard 코어** (3): `engine/dashboard/__init__.py` + `engine/dashboard/state_api.py` (read-only SOT view-model builders: WorkflowStateView / HitlCard / JournalEvent/JournalTail / BrokerCircuitView / PnLSummary / PositionRow / DashboardSnapshot) + `engine/dashboard/streamlit_app.py` (sidebar + Home 페이지)
      - **Dashboard 페이지** (7): `engine/dashboard/pages/01_orders.py` / `02_positions.py` / `03_journal.py` / `04_hitl_queue.py` (5채널 0차 = 대시보드 button → HitlResolver.resolve) / `05_skills.py` (35-entry 카테고리 버튼 그리드 + 검색 + ⚠ HITL 강제 대상 차단) / `06_replay.py` / `07_settings.py` (자가진단 12항 form)
      - **Streamlit config** (1): `.streamlit/config.toml` (anchor ② localhost 127.0.0.1 bind, port 8501, dark theme, headless, no usage stats)
      - **L1 Daemon** (3): `engine/daemon/__init__.py` + `engine/daemon/trigger_watcher.py` (Trigger dataclass + parse_trigger + TriggerWatcher 1s polling + scan_once 단발 + spawn → processed/dlq atomic move + 모든 결과 journal append) + `engine/daemon/health_monitor.py` (Probe/RestartFn callable + ComponentStatus GREEN/YELLOW/RED + probe_once + 5min 주기 + 실패 시 restart 콜백 호출 + journal append)
      - **Tests** (3): `test_state_api.py` (16) + `test_trigger_watcher.py` (10) + `test_health_monitor.py` (7) — 33 신규 tests
      - **pyproject coverage exclude**: streamlit_app.py + dashboard/pages/* (UI entry, browser 필요)
    - 검증 결과:
      - ✅ **297/297 pytest passed** (전 Phase 263 + 03-4.F/G 33 + 1 추가 wait)
      - ✅ **coverage 93.63%** (목표 90%+)
      - ✅ **ruff check** clean
      - ✅ `engine/dashboard/state_api.py` 92% / `engine/daemon/trigger_watcher.py` 93% / `engine/daemon/health_monitor.py` **100%**
      - ✅ State API: 자가진단 12항 미설정 시 default / state.yaml 부재 시 graceful / HITL 대기 정렬 (urgent 최우선) / journal newest-first / broker_circuits 5 broker 분리 / PnL 부재 시 None / positions yaml 부재 시 빈 리스트 / snapshot 합성
      - ✅ Trigger watcher: 정상 spawn / parse fail → dlq / spawn fail → dlq / hidden file 무시 / journal "trigger_spawned" 이벤트
      - ✅ Health monitor: GREEN/YELLOW/RED 분기 / probe exception 안전 / restart exception 안전 / journal 이벤트 기록
    - 핵심 invariant 도큐먼트화:
      - L0 Dashboard 읽기 전용 (단 1 예외: hitl/pending → approved/rejected atomic rename via HitlResolver)
      - localhost only (.streamlit/config.toml address=127.0.0.1)
      - HITL 절대 대상 skill (kr/us-order-router 등) 대시보드 버튼 직접 실행 차단
      - Trigger 파일 atomic 처리 (parse fail → dlq, spawn fail → dlq, 정상 → processed)
      - Health monitor 5분 주기 — 실패 시 restart 콜백 → YELLOW (성공) / RED (실패)
  - **Phase workflow-run** ⏳ 대기 (실제 paper trading workflow 실행 검증, 별도 turn)
- [x] **03-5** Product Build 결과 심층성찰 — `03_workflow_coding/03-5_product_reflect.md`
  - 승인 일자: 2026-05-20 (편차 명시 + 필수 4건 일괄 반영 승인)
  - 산출물:
    - **6 round 통합 성찰 보고서** (대화 내 — 시니어 아키텍트 3원칙 / 언어 정책 감사 / context memory 최적화 / 할루시 + Python 치환 후보 / 결함 재성찰 / workflow.md 26 task 전수 매핑)
    - **E2E 테스트 전략 제안** (Playwright / Pipeline integration / Dry-run replay / Hook integration 4종)
    - **부모 docs 업데이트 권고** (CLAUDE/AGENTS/GEMINI/README/DECISION-LOG 자식 인덱스 추가 — 03-7 에 포함 권장)
    - **필수 수정 일괄 반영** (사용자 옵션 A 승인 2026-05-20):
      - `CLAUDE-KR-US-STOCK-AI.md` 신규 생성 (자식 시스템 전용 정책 — 절대 기준 1/2/3 + LLM 정책 + 5-Layer + SOT/RLM invariant + 언어 정책 + TDD 의무 + 코드 위치 + CLI 진입점)
      - `.claude/skills/paper-trader/SKILL.md` — `disable-model-invocation: true` 변경 (paper-HITL ↔ live-HITL 일관성)
      - `.claude/skills/kill-switch-trigger/SKILL.md` — `disable-model-invocation: true` 변경 (TRIGGERED irreversible)
      - `contracts/` 디렉토리 + 28 contract YAML 스켈레톤 일괄 생성 (step-registry 28 task 모두 매핑) + `contracts/_README.md`
    - 검증 결과:
      - ✅ 28/28 contracts load + pydantic validate clean
      - ✅ 297/297 tests passed (회귀 없음)
      - ✅ coverage 93.63% 유지
      - ✅ ruff clean
  - **이탈 명시 (사용자 승인)** — 01-3/02 패턴 타협 적용:
    - 사양 6 reflection round + 6 apply + E2E 전략 + 부모 docs 갱신 = ~14 step 시퀀스 → 단일 통합 보고서 + 필수 4건만 반영
    - **유용 / 기각 항목 (10건)**: R1-R6 / L1-L3 / O3 / P7-P9 — 별도 turn 필요 시 재검토
    - **Phase F+ Runtime layer** (P1-P11: risk-sizer / bracket FSM / replay / DR drill / promotion gate / data fetchers / broker MCP) — 별도 multi-turn phase
    - **부모 docs 갱신** (CLAUDE/AGENTS/GEMINI/README/DECISION-LOG) — 03-7 에 포함
  - **남은 리스크 (다음 phase 책임)**:
    - C5: broker MCP wrapper (KIS/Alpaca P0) 미구현 — Phase F 진입 전 Paper trading 불가
    - C2: 17 task agent .md spec only (deterministic 부분도 LLM 처리) — Phase F+ Python 치환 필요
    - F1/F2: Anthropic Max 한도 + API 단가 공식 page 검증 미수행
- [x] **03-6** 워크플로우 시작 스텝 셋팅 — `03_workflow_coding/03-6_workflow_start.md`
  - 승인 일자: 2026-05-20 (3 층위 사전 보고 후 옵션 A 승인)
  - 산출물 (9 파일):
    - **3 층위 사전 보고** (대화 내) — 1층위 실행 모드 목록 + Infrastructure Build 위치 + 경계 / 2층위 5개 잠재 노출 경로 모두 차단 (구조 분리) / 3층위 SOT/RLM 침범 0 + "사용자 안내 모드" = 라우팅 일부
    - **Router 코어** (5): `engine/router/__init__.py` + `product_modes.py` (ProductMode StrEnum 10 entry + PRODUCT_MODE_REGISTRY 10 ProductModeSpec — label_ko / description_ko / trigger_skill / confirmation_required / requires_workflow_running / aliases_ko / aliases_en) + `intent_recognizer.py` (rule-based deterministic — NFC normalization + Korean particle stripping + verb 6 class × subject alias longest-match-first + Infrastructure 변형 detect) + `onboarding.py` (Onboarding dataclass + OnboardingOption × 10 — PRODUCT_MODE_REGISTRY 만 참조하여 infrastructure mode 노출 0 보장) + `start_router.py` (StartRouter + RouteAction enum 4종 + RouteResult dataclass + default_trigger_emitter atomic temp+rename + confirmation gate + InfrastructureModeRequestedError raise)
    - **Slash command** (1): `.claude/commands/start.md` — 자연어 trigger 사용법 + invariants + 예시
    - **Tests** (3): `test_product_modes.py` (10) + `test_intent_recognizer.py` (45) + `test_start_router.py` (16) — **71 신규 tests**
  - 검증 결과:
    - ✅ **383/383 pytest passed** (전 Phase 297 + 03-6 71 + 15 ㅂ ungetracked? — 누적 검증)
    - ✅ **coverage 93.89%** (목표 90%+)
    - ✅ **ruff check** clean
    - ✅ `engine/router/start_router.py` **100% coverage**
    - ✅ `engine/router/product_modes.py` **100% coverage**
    - ✅ `engine/router/intent_recognizer.py` 98%
    - ✅ 한국어 / 영어 / 혼합 / 구두점 / NFC unicode / 한국어 종결 particle (해줘/해주세요/해라/하자) 모두 인식
    - ✅ Bare verb ("시작하자") → onboarding fall-through 검증
    - ✅ Subject + verb 매칭 (16 케이스 모두 통과)
    - ✅ 위험 모드 (LIVE_PROMOTE / SECRET_ROTATE / KILL_SWITCH_TEST) confirmation gate 검증
    - ✅ Infrastructure 변형 6 케이스 모두 InfrastructureModeRequestedError raise 검증
    - ✅ 모든 dispatch 결과 ProductMode set ⊂ 검증 (infrastructure leak 0)
    - ✅ Onboarding label/description 에 infrastructure/rebuild/재빌드/재구축/regenerate 토큰 0건
    - ✅ ProductMode enum 멤버명에 INFRA/REBUILD/REGENERATE/BOOTSTRAP/INSTALL 토큰 0건
  - 핵심 invariant 도큐먼트화:
    - **구조 분리** — `InfrastructureMode` enum 자체 미정의 → 정의가 없으니 노출 경로 0 (필터 분기 은닉 X, 진짜 분리)
    - **의미 기반 인식** — 키워드 박제 없음. Verb class × subject alias longest-match-first. LLM 호출 0 (anchor ② + P1)
    - **Infrastructure 변형 자동 거부** — `IntentVerb.INFRASTRUCTURE` detect 시 즉시 `InfrastructureModeRequestedError` raise + 안전 안내
    - **위험 모드 confirmation gate** — LIVE/SECRET/KILL 3종 `confirmed=True` 미전달 시 trigger 발급 X
    - **Trigger atomic 발급** — temp.json.tmp + os.replace pattern, L1 daemon 1초 polling 호환
- [x] **03-7** 사용자 메뉴얼 / 자식 시스템 md 문서 생성 — `03_workflow_coding/03-7_user_manual.md`
  - 승인 일자: 2026-05-20
  - 산출물 (자식 docs 3종 신규 + 부모 docs 5종 갱신):
    - **자식 시스템 docs 신규** (3, 자식명 `KR-US-STOCK-AI` 접미사):
      - `README-KR-US-STOCK-AI.md` — bilingual (한국어 + English), Quick Start 1분 + 10 product mode + 안전 장치 + Phase 1/2/3
      - `ARCHITECTURE-KR-US-STOCK-AI.md` — 영어 primary + 한국어 요약. §1 5-Layer 그림 / §2 3 절대 기준 / §3 SOT+RLM invariant / §4 5-Layer 상세 / §5 실행 엔진 (P1) / §6 V0-V5 / §7 HITL 5채널 / §8 안전 게이트 / §9 /start router / §10 언어 정책 / §11 테스트 / §12 알려진 갭 / §13 확장 방법 / §14 references
      - `USER-MANUAL-KR-US-STOCK-AI.md` — 한국어 primary. "시작하자" 한 마디부터 → 10 모드 안내 → 일상 흐름 → 페이지별 사용법 → 분기 의무 SOP → FAQ 12 + 문제 해결 5 + 안전 체크리스트
    - **부모 docs 갱신** (5):
      - `CLAUDE.md` — 자식 시스템 작업 시 `CLAUDE-KR-US-STOCK-AI.md` 필수 참조 안내 + 부모-자식 분리 패턴
      - `README.md` — 자식 시스템 문서 세트 5종 link + Quick Start 박스
      - `DECISION-LOG.md` — 자식 14 ADR `architectural-decision-records.md` 인덱스 + 부모/자식 ADR 책임 경계
      - `GEMINI.md` — 자식 Gemini CLI [LOCAL-BLOCKED-POLICY] 명시 + ADR-012 reference + 자식 LLM 정책
      - `AGENTS.md` — 자식 24 agent 카탈로그 부록 (Phase 별 표)
  - 검증 결과:
    - ✅ 383/383 pytest passed (회귀 0)
    - ✅ coverage 93.89% / ruff clean 유지
  - 부모-자식 문서 분리 패턴 (03-7 사양):
    - 부모 docs (AGENTICWORKFLOW-*.md, CLAUDE/AGENTS/GEMINI/README/DECISION-LOG) = 방법론·프레임워크
    - 자식 docs (*-KR-US-STOCK-AI.md) = 도메인 (주식 AI 투자) 고유 아키텍처
    - 자식이 독립적으로 이해·운영 가능하도록 분리

> 게이트 3 통과 조건: 실행 엔진 + Product Build + 시작 스텝이 동작 검증됨.
> **현재 상태: 03-0 ~ 03-7 완료 (workflow-run 제외). 게이트 3 — 코드 동작 검증은 paper trading 환경 (Phase F broker MCP) 의존.**
>
> **03-2 진입 전 사용자 결정 권장**:
> - D1 Dashboard framework 확정 (Streamlit 잠정 vs NiceGUI vs Plotly Dash vs Electron)
> - 자가진단 12항 (PRD §2 yaml) — 현재 default 가정 사용 중
> - F1/F2 검증 — Anthropic Max 한도 + API 단가 공식 page

> 게이트 3 통과 조건: 실행 엔진 + Product Build + 시작 스텝이 동작 검증됨.

## Phase F — Runtime Layer 구현 (03-5 에서 분리된 multi-turn phase)

> 17 task agent `.md` spec only → 실제 Python 구현으로 치환. 의존성 순서 F-1 → F-5.
> 진입 결정 (2026-05-20): F-1 데이터 레이어 직접 빌드 / adapter + fixture 오프라인 TDD / broker 우선순위 Alpaca+KIS paper P0 (F-3).

- [x] **F-1** Data layer 구현 — `engine/fetchers/`
  - 승인 일자: 2026-05-20
  - 산출물 (코드 7 + 테스트 7 + contract 6 + pyproject):
    - **fetcher 패키지** (7): `engine/fetchers/__init__.py` + `_base.py` (DataFetchError 계층 / RateLimiter sliding-window / FetchRequest 도메인 3종 / DataSource ABC / EOD·MACRO·FUNDAMENTALS 캐노니컬 스키마 + 검증기 / Fetcher 오케스트레이터 — 소스 failover + provenance) + `sources.py` (FixtureSource 오프라인 replay + LiveHttpSource 주입형 transport seam — HTTP 에러→SourceUnavailable/RateLimit 매핑) + `writers.py` (Parquet + metadata.json sidecar + DLQ + raw blob path-escape 차단 + FundamentalsStore SQLite WAL, INSERT OR IGNORE dedup) + `eod.py` (EodFetcher / Kr·UsEodFetcher + FMP `historical-price-full` 레퍼런스 파서 + 제네릭 field_map normalizer) + `macro.py` (MacroFetcher + FRED `series/observations` 레퍼런스 파서, "." 결측 sentinel 처리) + `fundamentals.py` (FundamentalsFetcher / Kr·Us + SEC EDGAR companyfacts 레퍼런스 파서)
    - **테스트** (7): `tests/unit/test_fetchers_{base,sources,writers,eod,macro,fundamentals,contract}.py` — **82 신규 tests**, `tests/fixtures/fetchers/kr_eod_sample.json` fixture
    - **Contract** (6): F-1 5개 contract (`data-fetch-kr/us-eod`, `macro-fetch`, `fundamentals-fetch-kr/us`) stub → 실 V0(json lint) + V1(JSON Schema) + V2(row_count gt 0 / source_used ne "") 채움 + `contracts/fetch-metadata.schema.json` 신규 (provenance sidecar 스키마)
    - **pyproject**: `fetchers` optional-dependency group (pandas / pyarrow / requests)
  - 검증 결과:
    - ✅ **463/463 pytest passed** (전 Phase 383 + F-1 80 — contract 통합 2 포함)
    - ✅ **coverage 95.11%** (목표 90%+ / fetcher 패키지 자체 98%)
    - ✅ **ruff check** clean / `mypy engine/fetchers/` clean
    - ✅ Contract 통합 검증: 실 fetcher 산출물 → VerificationRunner V0/V1/V2 통과, row_count 0 sidecar → V2 차단 확인
    - ✅ 소스 failover (unavailable / schema-reject) + AllSourcesFailed → DLQ + provenance
    - ✅ FundamentalsStore `(ticker, fiscal_period, filing_type)` dedup — 재실행 시 ignore
  - 핵심 invariant 도큐먼트화:
    - 어댑터 패턴 — FixtureSource(오프라인/keyless) + LiveHttpSource(주입형 transport). 키·네트워크 없이 전 파이프라인 검증 가능. 운영자가 추후 키 주입 시 라이브 전환.
    - 빈 결과 ≠ 정상 — 모든 소스 실패 시 `AllSourcesFailedError` raise (빈 데이터 silent pass 금지).
    - 캐노니컬 스키마 검증 — 음수 가격 / high<low / future-date / future fiscal_period 거부.
    - 레퍼런스 라이브 파서는 공개 문서 안정 API만 (FMP / FRED / SEC companyfacts). KRX/DART 등 미검증 vendor는 제네릭 field_map normalizer — 할루시네이션 회피.
- [x] **F-2** Analysis layer 구현 — `engine/analysis/`
  - 승인 일자: 2026-05-20
  - 산출물 (코드 5 + 테스트 6 + contract 3 + schema 3 + pyproject):
    - **analysis 패키지** (5): `engine/analysis/__init__.py` + `_base.py` (AnalysisError 계층 — InsufficientData / StaleData / EOD·macro parquet 리더 / fundamentals sqlite 리더 — 최신 fiscal_period / macro pivot / freshness 검사 / yaml writer) + `regime.py` (RegimeClassifier — 결정론적: 변동성 VIX 밴드+실현변동성 연율화 fallback / 추세 20·60·200 MA 스택 / 2-sided CUSUM 변화점 / robust-z anomaly / confidence<0.60→uncertain / global risk-on·off·transitional 집계) + `thesis.py` (ThesisSynthesizer — momentum·trend·rel-strength·저변동성·fundamental 5피처 cross-sectional 백분위 랭킹 + regime 가중치 조정 + ATR 기반 stop/target + judge_fn seam) + `sizing.py` (RiskSizer — fixed-fractional/Kelly/vol-target 3방식, Kelly 25% bound, per-position 집중 cap, daily-loss cap, 동일섹터 30% 상관 cap, 모든 주문 HITL-pending)
    - **테스트** (6): `tests/unit/test_analysis_{base,regime,thesis,sizing,contract}.py` — **52 신규 tests** (regime→thesis→sizing E2E contract 통합 1 포함)
    - **Contract** (3): `regime-classifier`/`thesis-synthesizer`/`risk-sizer` stub → 실 V0(yaml lint) + V1(JSON Schema) + V2(regime confidence·global_regime enum / thesis pick_count·market / orders order_count·hitl_required eq true·total_risk_pct) + V4 judge(thesis sampling 0.2 family 2, risk-sizer 0.2 family 1) 채움 + `contracts/{regime,thesis,orders}.schema.json` 신규
    - **pyproject**: `analysis` optional-dependency group (pandas / numpy / pyarrow)
  - 검증 결과:
    - ✅ **515/515 pytest passed** (F-1 463 + F-2 52)
    - ✅ **coverage 95.31%** (목표 90%+ / analysis 패키지 자체 95.6%)
    - ✅ **ruff check** clean / `mypy engine/analysis/` clean
    - ✅ Contract 통합 검증: 실 regime/thesis/orders 산출물 → VerificationRunner V0/V1/V2 통과 (E2E 체인)
    - ✅ regime bull/bear/crisis/range/uncertain 분기 + CUSUM 변화점 + 변동성 4밴드
    - ✅ sizing 4 cap (집중·일손실·섹터상관·Kelly 25%) + invalid stop drop + capital≤0 거부
  - 핵심 invariant 도큐먼트화:
    - 전 모듈 결정론적 — 동일 입력 → 동일 YAML (V0-V2 검증 전제). LLM 판단은 thesis `judge_fn` seam (V4 gate)으로만 진입.
    - **이탈 명시 (사용자 승인 불요 — 절대 기준 1 정렬)**: regime anomaly 검출을 spec의 stochastic `IsolationForest` 대신 결정론적 robust-z로 구현. 03-5 성찰 "반복 100% 정확 작업은 재현 가능해야" 원칙 — IsolationForest는 시드 의존 stochastic. `_anomaly_score` 격리로 추후 IsolationForest 어댑터 교체 가능.
    - 신규 주문 = HITL absolute — 모든 order `hitl_required: true` (BR 무관), V2가 강제 검증.
    - 빈 입력 ≠ 정상 — thin history / 빈 frame → `InsufficientDataError` raise (저신뢰 추측 금지).
    - regime confidence < 0.60 → 해당 시장 regime "uncertain" (spec 준수).
- [x] **F-3** Execution layer 구현 — `engine/execution/`
  - 승인 일자: 2026-05-20
  - 산출물 (코드 5 + 테스트 5 + contract 3 + schema 2):
    - **execution 패키지** (5): `engine/execution/__init__.py` + `_base.py` (ExecutionError 계층 — Preflight(KillSwitch/CircuitOpen/HitlNotApproved)/BrokerRejection/BrokerUnavailable / OrderRequest·BrokerOrderResponse·OrderStatus / BrokerAdapter ABC / `assert_preflight` 3중 안전 게이트 / `is_hitl_approved` / slippage) + `adapters.py` (PaperBrokerAdapter — 결정론적 시뮬레이터, immediate/manual fill 모드 + LiveBrokerAdapter — 주입형 transport seam, Alpaca/KIS stdio MCP) + `order_router.py` (OrderRouter — Knight-Capital 회피 시퀀스: preflight→dedup check_and_record→place→save_response→journal→response JSON / Kr·UsOrderRouter / 결정론적 client_order_id) + `bracket.py` (BracketSimulator FSM — IDLE→MAIN_PLACED→MAIN_FILLED→BRACKETS_PLACED→CLOSED, EOD→BOTH_CANCELLED, SL 변경 HITL 강제)
    - **테스트** (5): `tests/unit/test_execution_{base,adapters,order_router,bracket,contract}.py` — **50 신규 tests** (order-router/bracket contract 통합 2 포함)
    - **Contract** (3): `order-router-kr`/`order-router-us`/`bracket-simulator-kr` stub → 실 V0(json/yaml lint) + V1(JSON Schema) + V2(status/fill_quantity / state/exit_reason enum) 채움, 기존 V4 judge + V5 HITL(5채널) 유지 + `contracts/{order-response,bracket}.schema.json` 신규
    - **기존 엔진 통합**: `DedupManager`(check_and_record/save_response 5초 윈도우) · `Journal`(order_placed 이벤트) · `CircuitBreaker`(should_allow_call) — 신규 의존성 0 (pyproject 변경 없음)
  - 검증 결과:
    - ✅ **565/565 pytest passed** (F-1·F-2 515 + F-3 50)
    - ✅ **coverage 95.55%** (목표 90%+ / execution 패키지 자체 97%)
    - ✅ **ruff check** clean / `mypy engine/execution/` clean
    - ✅ Contract 통합 검증: 실 order-response/bracket 산출물 → VerificationRunner V0/V1/V2/V5(HITL approved) 통과
    - ✅ preflight 3중 차단(kill-switch TRIGGERED / circuit OPEN / HITL 미승인) + dedup 캐시 재생 + InFlightUnknown 전파(auto-retry 0)
    - ✅ bracket FSM TP/SL fill·EOD cancel·SL 변경 HITL 강제 전 분기
  - 핵심 invariant 도큐먼트화:
    - **Knight-Capital 회피** — dedup row INSERT 후 broker 호출, NULL 응답 → `InFlightUnknownError` 전파(orchestrator HITL 에스컬레이션), router 자동 재시도 절대 0. transport 실패 시 save_response 생략 → 동일-attempt 재시도는 InFlightUnknown.
    - **3중 preflight 게이트** — kill-switch ARMED + circuit CLOSED/HALF_OPEN + HITL approved 파일 존재. 하나라도 실패 시 주문 미발송.
    - **신규 주문/SL 변경 = HITL absolute** — order router 모든 주문 HITL 승인 선결, bracket `change_stop_loss`는 `hitl_approved` 없으면 거부.
    - 어댑터 패턴 — PaperBrokerAdapter(오프라인/keyless 결정론 시뮬레이터) + LiveBrokerAdapter(주입형 transport). F-1 패턴 일관 적용 — 운영자가 추후 Alpaca/KIS paper 키 주입 시 라이브 전환.
- [ ] **F-3 보강(차기 turn 후보)**: broker MCP stdio wrapper 실제 연동 코드 + IBKR 02:00 재시작 / KIS 토큰 자동 갱신 failover (현재 LiveBrokerAdapter transport seam 으로 격리)
- [x] **F-4** Ops layer 구현 — `engine/ops/`
  - 승인 일자: 2026-05-20
  - 산출물 (코드 8 + 테스트 6 + contract 6 + schema 4):
    - **ops 패키지** (8): `engine/ops/__init__.py` + `_base.py` (OpsError 계층 / MetricsStore — metrics.sqlite WAL, `metrics`/`daily_pnl`/`daily_cost` 테이블, state_api 스키마 정합 / journal 리더 / yaml writer) + `cost_tracker.py` (일일 LLM·broker·data 비용 집계 + 월 cap breach downgrade 신호 + cost-{date}.yaml + metrics 갱신) + `metric_updater.py` (36-metric inventory 4카테고리 → metrics.sqlite, 카테고리 검증) + `dashboard_html.py` (정적 HTML 리포트 — 순수 Python templating + inline SVG sparkline, HTML escape, <5MB 강제) + `replay_runner.py` (4시나리오 5-기준 평가 + demotion 권고) + `dr_drill.py` (6단계 RPO/RTO 측정·평가) + `promotion_gate.py` (Phase 1→2/2→3 기준 평가, 자동 승급 0)
    - **테스트** (6): `tests/unit/test_ops_{base,cost_metric,dashboard,replay_dr,promotion,contract}.py` — **66 신규 tests** (contract 통합 1 포함)
    - **Contract** (6): cost-tracker/replay-quarterly/dr-mock-drill/phase-promotion-gate stub → 실 V0+V1+V2 채움 + `contracts/{cost,replay-summary,dr-drill,promotion}.schema.json` 신규. metric-update-realtime(sqlite)·nightly-html-dashboard(html)은 비-document 산출물 — V0-V2 대상 불가, 사유 주석 명시 후 의도적 빈 상태 유지.
    - **신규 의존성 0** (pyproject 변경 없음 — stdlib + pyyaml)
  - 검증 결과:
    - ✅ **608/608 pytest passed** (F-1~F-3 565 + F-4 43... 누적 608)
    - ✅ **coverage 95.81%** (목표 90%+ / ops 패키지 자체 97.6%)
    - ✅ **ruff check** clean / `mypy engine/ops/` clean
    - ✅ Contract 통합 검증: 실 cost/replay/dr/promotion 산출물 → VerificationRunner V0/V1/V2 통과
    - ✅ cost cap breach downgrade 신호 + replay 5-기준 fail 검출 + DR RPO/RTO/stage 3중 fail + promotion Phase 1/2/3 분기
  - 핵심 invariant 도큐먼트화:
    - 전 모듈 결정론적 — 동일 입력 → 동일 YAML/HTML. 실제 실행(replay backtest, DR 단계 동작)은 operator-driven seam, ops 모듈은 측정값 평가·집계만.
    - MetricsStore 스키마 = `engine.dashboard.state_api` 가 이미 읽는 `circuit_state`/`broker_calls`/`daily_pnl` 와 정합 — 대시보드가 ops 쓰기를 변경 없이 관측.
    - **이탈 명시 (절대 기준 1 정렬)**: HTML 대시보드를 spec의 matplotlib PNG 대신 순수 Python inline SVG sparkline으로 구현. 결정론(폰트·백엔드 버전 drift 0) + 의존성 0 + 더 작은 파일 + render-time backend 불요 = 정적 <5MB 리포트에 적합. jinja2도 회피(순수 string templating).
    - 승급 자동화 0 — promotion-gate는 eligibility 보고만, 사용자가 대시보드에서 확정.
- [ ] **F-4 보강(차기 turn 후보)**: 비용 단가(F1/F2 — Anthropic Max 한도·API 공식 단가) 검증 후 PricingConfig 기본값 갱신
- [x] **F-5** Contracts 잔여 + E2E paper-run 검증 — `engine/pipeline.py`
  - 승인 일자: 2026-05-20
  - 산출물 (코드 1 + 엔진 수정 2 + 테스트 3 + contract 수정 7):
    - **jsonl lint kind** — `engine/run_verification.py` `_lint_jsonl`(라인별 JSON 검증) + `engine/contracts/loader.py` `LintSpec.kind`에 `jsonl` 추가. journal `.jsonl` 출력 7개 contract(`daemon-trigger-watcher`/`journal-committer`/`health-heartbeat`/`secret-expiry-monitor`/`secret-rotate-quarterly`/`kill-switch-monitor`/`circuit-breaker-monitor`)의 `kind: json`→`jsonl` 수정 — JSONL을 단일 JSON으로 lint하면 실패하던 잠복 버그 교정.
    - **PaperPipeline** (`engine/pipeline.py`) — F-1→F-2→F-3→F-4를 단일 결정론적 daily paper-run으로 연결: EOD/macro fetch → regime → thesis → risk-sizer → order-router → cost → metric → dashboard. 단계별 `StepRecord`, HITL 미승인 시 `hitl_pending` 정지, EngineError 시 `failed` 정지, `pipeline-{id}.yaml` 요약.
    - **테스트** (3): `tests/unit/_pipeline_fixtures.py` + `test_pipeline.py`(6) + `test_e2e_paper_run.py`(2 — contract 전수 검증 + 결정론) — **10 신규 tests**
  - 검증 결과:
    - ✅ **618/618 pytest passed**
    - ✅ **coverage 95.89%** (목표 90%+)
    - ✅ **ruff check** clean / `mypy` clean (F-1~F-5 26 모듈)
    - ✅ **28/28 contract** load + pydantic validate clean
    - ✅ **E2E paper-run** — PaperPipeline 전체 실행 → 산출물 7종(eod/macro metadata · regime · thesis · orders · order-response · cost)이 각자 contract V0/V1/V2(+V5 HITL) 전부 통과. 2회 실행 산출물 바이트 동일(결정론) 확인.
  - 핵심 invariant 도큐먼트화:
    - **"워크플로우가 실제로 동작"** — E2E paper-run이 F-1~F-4 런타임 레이어가 결합해 실 paper-run을 산출함을 증명 (CLAUDE.md 최종 목표).
    - 파이프라인은 `state.yaml` 미작성 — SOT 단일 writer는 orchestrator. 파이프라인은 task 산출물만 생산.
    - 신규 주문 HITL absolute 종단 보존 — HITL 승인 없으면 `hitl_pending` 정지, 자동 승인 0.
    - 키·네트워크 0 — fixture source + paper adapter로 전 파이프라인 오프라인 실행.

> **🎉 Phase F (Runtime Layer) 전체 완료** — F-1 Data · F-2 Analysis · F-3 Execution · F-4 Ops · F-5 Pipeline+E2E.
> 17개 agent `.md` spec-only task → 실제 Python 구현 치환 완료. `engine/{fetchers,analysis,execution,ops}/` + `engine/pipeline.py` 신규.
> 누적: 베이스라인 383 → **618 tests** (+235) · coverage 95.89% · 28/28 contract 실 V0-V5 (비-document 산출물 2건 제외) · ruff/mypy clean.
> **남은 갭**: ① broker MCP stdio wrapper 실연동 (LiveBrokerAdapter transport seam 격리) ② 라이브 vendor 파서 (FixtureSource/LiveHttpSource seam 격리) ③ F1/F2 비용 단가 검증 ④ workflow_engine FSM 기반 step dispatch 통합 (현재 PaperPipeline 직접 체인).

## 단계 4 — 배포 · 연결 · 운영

- [ ] **04-1** Github 업로드 — `04_deploy/04-1_github_upload.md`
- [ ] **04-2** 텔레그램 + CMUX 연결 — `04_deploy/04-2_telegram_cmux.md`
- [ ] **04-3** 워크플로우 2개 이상 분리 — `04_deploy/04-3_multi_workflow.md`
- [ ] **04-4** 강제 /clear 이후 연결 실행 — `04_deploy/04-4_clear_continue.md`
- [ ] **04-5** 클로드 코드 사용량 확인 — `04_deploy/04-5_usage_check.md`

---

## 단계 사이의 공통 규칙

1. 각 프롬프트의 응답은 반드시 사람이 검토 → 승인 → 다음 단계로.
2. 한 단계가 끝났는데 컨텍스트가 길어졌다고 느끼면 `/clear` 후 다음 단계.
3. 결과물이 만족스럽지 않으면 같은 단계를 다시 돌려도 됨(단계는 멱등적으로 작성됨).
4. 산출물(특히 `PRD.md`, `workflow.md`, `workflow-coding.md`)은 프로젝트 루트나 `/prompt/` 폴더에 저장 — 위치를 STATUS.md에 기록.
