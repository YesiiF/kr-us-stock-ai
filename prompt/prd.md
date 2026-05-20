# PRD — 한국+미국 주식 AI 투자 시스템 (로컬 Claude Code 기반)

> **상태**: SKELETON (본문 결정 텍스트 0줄).
> **현 단계**: round-2.5 (코딩·구현 보충 축) 조사 종료 시점. *※ 본 PRD 내부 차수 식별자 — round-03 명칭 충돌 회피 위해 round-2.5로 재명명 (적대적 성찰 D1 반영)*
> **본문 작성 게이트**: 부록 B의 자동 게이트 G1~G7 통과 + 사용자 게이트 G8~G9 통과 후 진입.
> **본 문서의 범위**: 차수별 조사 산출과의 역추적 링크·LOCAL 태그 정책·후속 차수 식별. "무엇을 만들 것인가"의 결정 텍스트는 본문 작성 게이트 통과 전까지 한 줄도 포함하지 않는다.
> **PRD 정체성**: 현재 산출물은 사실상 research-trace + skeleton. 파일명 `prd.md` 유지는 향후 본문 추가의 진입점 보존을 위함 (rename은 별도 step).

---

## 0. 메타

- 시스템 정의 정본: `prompt/prd-research/INDEX.md` L3
- 운영 원칙 정본: `prompt/prd-research/INDEX.md` §운영 원칙
- 조사 차수 매트릭스 정본: `prompt/prd-research/INDEX.md` §조사 차수 매트릭스
- 축 분류 정본 (canonical axes): `prompt/prd-research/_meta/axes-taxonomy.md`
- 스키마·네이밍 정본: `prompt/prd-research/_meta/{schema.md, naming-convention.md}`
- Anchor 예외 정본 (신설 예정): `prompt/prd-research/_meta/anchor-exceptions.md` *(pending creation — Dead-man switch 외부 receiver의 anchor ② 예외 정의, §2.5 SRC P-5 반영)*

### 0.1 차수 식별자 거버넌스 (적대적 성찰 D1·C6 반영)

| 식별자 | 의미 | 정본 |
|---|---|---|
| round-01 | 1차 광범위 조사 | INDEX.md |
| round-02 | 기술·이론 축 심층조사 | INDEX.md |
| round-2.5 *(본 PRD 내부)* | 코딩·구현 기술 축 보충 | 본 PRD §2 / `round-03/` 디렉토리는 임시 명칭, INDEX.md 정본 갱신 시 `round-2.5/`로 rename 요청 — **PENDING** |
| round-02b | Claude Code·LLM 미해소 보충 | INDEX.md |
| round-03 *(INDEX.md 기준)* | 외부 연동 (KIS·Alpaca·IBKR·KRX·라이선스) | INDEX.md — **본 PRD §2의 코딩·구현 차수와 식별자 충돌, INDEX.md 변경 요청 PENDING** |
| round-04 | 법·세·규제 | INDEX.md |
| round-05 | 이론 보충 | INDEX.md |

INDEX.md 정본 변경 요청 사항(별도 step에서 처리):
1. 본 PRD의 round-2.5 (코딩·구현 보충) 차수를 INDEX.md `§조사 차수 매트릭스`에 신규 행으로 추가
2. 기존 INDEX.md round-03 (외부 연동) 유지
3. `prd-research/round-03/` 디렉토리는 `prd-research/round-2.5/`로 rename (storage 진행 시점 함께)

---

## 1. 시스템 정의

**상태**: 본문 미작성. 정의는 메타에서 재참조.

- 입력: `prompt/prd-research/INDEX.md` L3
- 최종 목표 인용 정본 (변경 금지): `CLAUDE.md` §최종 목표 — "워크플로우를 만드는 것은 중간 산출물이다. **워크플로우에 기술된 내용이 실제로 동작하는 것**이 최종 목표다." (적대적 성찰 D3·3층위 직접 훼손 방지)
- 사용자 능력 전제 (변경 금지): 사용자는 코드 구현을 수행하지 않는다. Claude Code가 처음부터 끝까지 자동 구현·실행한다. 사용자 책임은 의사결정 승인/반려에 한한다 (적대적 성찰 D2 반영).
- 변경 이력: 없음 (round-2.5까지 정의 변경 없음)

---

## 2. 기술 아키텍처

**상태**: 본문 미작성. 본 절은 round-01/02/2.5 디지스트를 입력으로 작성 예정.

### 2.1 워크플로우 스키마

- 입력 디지스트 (round-01):
  - `round-01/digest/R01-WA-A1-pipeline-unit.md`
  - `round-01/digest/R01-WA-A2-branching-recovery.md`
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - `round-2.5/digest/R03-WSA-Branch1.1-declarative.md` *(pending storage)*
  - `round-2.5/digest/R03-WSA-Branch1.2-procedural.md` *(pending storage)*
  - `round-2.5/digest/R03-WSA-Final-Comparison.md` *(pending storage)*
- `workflow.md` 위치 권장안 (잠정, 적대적 성찰 D3 반영):
  - **권장: `workflows/workflow.md` 단일 SOT + 내부 KR/US 분기** (절대 기준 2 — 단일 파일 SOT 부합)
  - 대안 (a): `workflows/{kr,us,dual}/workflow.md` (도메인 분리)
  - 대안 (c): `prompt/workflow.md` (PRD와 동일 layer)
  - 확정은 부록 B 자동 게이트 G2에서. 사용자 반려 시 (a) → (c) 순으로 fallback.
- 자동 결정 룰 (적대적 성찰 D4 반영):
  - `parse_workflow.py` grammar SPEC: Claude Code 자동 생성 v0 → 부록 B G3에서 사용자 반려 가능
  - `exit_when`/`verification` predicate DSL grammar: 자동 생성 v0 → G3 동일
  - outputs namespace 충돌 규칙: **task_id 우선, step_id는 task_id.step_id 형태로 네임스페이스 분리** (G4 자동 결정)
- 미해결·선결 조치:
  - 위 4건은 부록 B 자동 게이트로 이전 (적대적 성찰 D2 반영)

### 2.2 오케스트레이션 패턴

- 입력 디지스트 (round-02):
  - `round-02/digest/R02-PI-A2-subagent-fork-worktree.md`
  - `round-02/digest/R02-AT-A3-multi-agent-patterns.md`
  - `round-02/digest/R02-AT-A1-paradigms.md`
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - `round-2.5/digest/R03-AOC-Branch2.1-centralized.md` *(pending storage)*
  - `round-2.5/digest/R03-AOC-Branch2.2-distributed.md` *(pending storage)*
  - `round-2.5/digest/R03-AOC-Final-Comparison.md` *(pending storage)*
- substrate 제약 인용 (변경 불가):
  - R02-PI-A2 — nested subagent 금지, EnterWorktree 1-per-session
  - R02-AT-A3 — Swarm 거부, Hierarchical only
- 본문 작성과 동시 결정 항목 (적대적 성찰 D9 반영, parking-lot 격하 철회):
  - 동시 병렬 Agent tool call cap (round-2.5 AOC P-1) — **본문 작성과 동시 결정**
- 미해결·선결 조치:
  - EnterWorktree × hook 호환성 (round-2.5 AOC P-3) — parking 유지 (방어 가능 항목)
  - 다중 세션 swarm 가능성 (round-2.5 AOC P-5) — parking 유지 (방어 가능 항목)

### 2.3 Skill / Hook / Slash Command

- 입력 디지스트 (round-02):
  - `round-02/digest/R02-PI-A1-hooks.md`
  - `round-02/digest/R02-PI-A5-skill-system.md`
  - `round-02/digest/R02-PI-A6-mcp-transport.md`
  - `round-02/digest/R02-PI-A8-sandbox-permissions.md`
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - `round-2.5/digest/R03-SHD-Branch3.1-general.md` *(pending storage)*
  - `round-2.5/digest/R03-SHD-Branch3.2-specific.md` *(pending storage)*
  - `round-2.5/digest/R03-SHD-Final-Comparison.md` *(pending storage)*
- 기존 자산 참조 (변경 금지):
  - `CLAUDE.md` §프로젝트 구조 — 기존 hook·skill·command 인벤토리
  - 사용자 글로벌 skill 카탈로그 (50+ 종) — 시스템 reminder 출처
- 미해결·선결 조치:
  - 글로벌 skill 버전 핀 (`dependencies:` 필드) 도입 검토 (round-2.5 SHD parking lot)
  - MCP 서버 분리 가능성 (KIS·Alpaca 를 mcp 서버화) (round-2.5 SHD parking lot)

### 2.4 Verification & Quality Gate

- 입력 디지스트 (round-02):
  - `round-02/digest/R02-EM-A2-eval-frameworks.md`
  - `round-02/digest/R02-EM-A3-llm-judge.md`
  - `round-02/digest/R02-EM-A7-regression-test.md`
  - `round-02/digest/R02-EM-A8-user-trust-metrics.md`
- 기존 자산 (변경 금지):
  - `docs/protocols/quality-gates.md` — L0-L2 4계층
  - `.claude/hooks/scripts/validate_*.py` 14종 — 기존 validator family
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - `round-2.5/digest/R03-VQC-Branch4.1-strict.md` *(pending storage)*
  - `round-2.5/digest/R03-VQC-Branch4.2-selective.md` *(pending storage)*
  - `round-2.5/digest/R03-VQC-Final-Comparison.md` *(pending storage)*
- 본문 작성과 동시 결정 항목 (적대적 성찰 D8 반영, parking-lot 격하 철회):
  - Ollama judge determinism (temperature=0+seed pin 실효성 검증) — **본문 작성과 동시 결정**. round-02b 02b-16 합류는 결과 기록용으로만.
- 미해결·선결 조치:
  - 분포 sanity gate (`validate_distribution.py`) — L0~L1 사이 deterministic gate (round-2.5 VQC parking lot)
  - CPCV adapter (`vectorbt`/`bt` 의 cv_method 노출 부재) (round-2.5 VQC parking lot)

### 2.5 상태 영속화 & 복구

- 입력 디지스트 (round-01/02):
  - `round-01/digest/R01-WA-A3-sot-persistence.md`
  - `round-02/digest/R02-AR-A2-process-persistence.md`
  - `round-02/digest/R02-AR-A4-file-locking.md`
  - `round-02/digest/R02-AR-A5-failure-recovery.md`
  - `round-02/digest/R02-AR-A8-disaster-recovery.md`
  - `round-02/digest/R02-AT-A6-determinism.md`
  - `round-02/digest/R02-AT-A4-memory-architecture.md`
- 기존 자산 (변경 금지):
  - `CLAUDE.md` §Context Preservation System
  - `.claude/hooks/scripts/{save_context.py, restore_context.py, _context_lib.py}`
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - `round-2.5/digest/R03-SRC-Branch5.1-file.md` *(pending storage)*
  - `round-2.5/digest/R03-SRC-Branch5.2-fsm.md` *(pending storage)*
  - `round-2.5/digest/R03-SRC-Final-Comparison.md` *(pending storage)*
- 본문 작성과 동시 결정 항목 (적대적 성찰 D5·D7·D10 반영, parking-lot 격하 철회):
  - cross-FSM invariant reconciler (thesis × order) — **본문 작성과 동시 결정** (round-04 후보 격상 철회)
  - `os.replace` atomicity (Windows ReFS/NTFS, GB events.jsonl rotation) — **본문 작성과 동시 결정**
  - Dead-man switch 외부 receiver — **anchor ② 예외 정의 필요** (§2.6.1 참조). 본문 작성과 동시 결정.
- 미해결·선결 조치:
  - FSM 정의 YAML 외재화 가능성 (round-2.5 SRC P-4) — parking 유지 (방어 가능)

### 2.6 LOCAL execution policy

- 정책 정본 (단일 SOT): `round-02/crosscut/R02-X-local-execution-matrix.md`
- SaaS-FLAG 누적 인벤토리:
  - 1차 11건: `round-01/crosscut/R01-X-saas-flag-inventory.md`
  - 2차 9건: `round-02/crosscut/R02-X-saas-flag-inventory.md`
  - round-2.5 신규: 0건 (round-2.5 synthesis B.5 확인)
- 누적 [LOCAL-BLOCKED]: 12+8 = 20건 (LOCAL matrix 분포 §종합 분포)
- round-2.5 신규 도구 LOCAL 태그 (round-2.5 synthesis B.5):
  - `transitions` [LOCAL-OK], `python-statemachine` [LOCAL-OK]
  - `pandas_market_calendars` [LOCAL-OK]
  - `portalocker`·`filelock` [LOCAL-OK]
  - Ollama llama3.1:8b judge [LOCAL-OK] (단 temperature=0+seed pin)
  - Pydantic v2 [LOCAL-OK]
  - Jinja2 [LOCAL-OK]
- Anchor 점검 정본: `round-01/crosscut/R01-X-anchor-check.md`, `round-02/crosscut/R02-X-anchor-check.md`

#### 2.6.1 Anchor ② 예외 — Dead-man switch (적대적 성찰 D7 반영)

본 절은 anchor ② "로컬 실행 불변"에 대한 예외 정의의 1차 후보를 기록한다. 정본 파일 신설(`_meta/anchor-exceptions.md`)은 PENDING.

후보 정의:
- **예외 허용 조건**:
  1. 송신 데이터는 heartbeat 신호·position summary에 한정 (시크릿·전략·주문 paramater 미포함)
  2. 수신처는 사용자 본인 단말 1개 (Telegram bot DM 등)
  3. 외부 receiver 단절·미응답 시에도 거래 로직은 로컬에서 정상 작동 (외부 receiver는 사용자 인지 보조 수단일 뿐, 거래 결정 의존 금지)
- **확정 시점**: `_meta/anchor-exceptions.md` 생성 후 부록 B G6에서 자동 적용

### 2.7 §3 ↔ §2 cross-reference 매트릭스 (적대적 성찰 D12 반영)

부록 D 참조.

---

## 3. 도메인 특화 (KR + US 듀얼)

**상태**: 본문 미작성.

- KR 특수성 입력:
  - `round-02/digest/R02-AR-A1-scheduling.md` (장 시간 인식)
  - `round-02/digest/R02-EM-A4-trading-stat-foundations.md` (KR/US 통계 차이)
  - `round-02/digest/R02-EM-A5-trading-performance-metrics.md`
- US 특수성 입력:
  - `round-02/digest/R02-AT-A8-safety-alignment.md`
  - `round-02/digest/R02-EM-A6-paper-to-live.md`
- 코딩 레벨 입력 (round-2.5, 저장 대기):
  - R03-SHD 의 W-skill 군 (kospi-foreign-flow-screener, kis-order-bracket, alpaca-order-bracket, premarket-gap-scanner, kr-disclosure-watcher)
  - R03-VQC 의 금융 도메인 invariant 6항 (look-ahead/idempotency/risk caps/CPCV/Knight Capital FSM/KST-ET 듀얼) — *enumerable bias 경계 (적대적 성찰 C5): 6항 확정 아님, 본문 작성 시 추가 invariant 발굴 의무*
  - R03-SRC 의 3 도메인 FSM (thesis/order/session KR-US 듀얼)
- 미해결·선결 조치 (round-2.5 미커버, 후속 차수):
  - KR 자본시장법·일임매매 금지·자동매매 등록 의무 → round-04 (정본: `round-02/crosscut/R02-X-new-research-candidates.md` §round-04)
  - KR 양도세·미국 W-8BEN 자동화 → round-04
  - 한국 증권사 약관 준수·SEC 규정 → round-04
- **실거래 활성화 게이트** (적대적 성찰 D6 반영):
  - round-04 완료 전: paper trading만 자동 활성화. 실거래 활성화 금지.
  - round-04 완료 후: 사용자 명시 승인(부록 B G10) 시점에 실거래 활성화.
  - 본 게이트는 본문 작성 게이트(G1~G9)와 독립. 본문 작성·코드 구현 자체는 round-04 완료 전에도 진행 가능 (단, 실거래 호출 경로는 paper trading mode로 강제 분기).

---

## 4. 구현 로드맵

**상태**: 본문 미작성. Phase 분할 근거가 사용자 시간 예산 추정안 승인 후 결정 가능.

- LOC 추정 입력 (round-2.5 synthesis B.4 — 저장 대기):
  - 합계 ~4500-5500 LOC (swarm pocket 제외)
- 1인 운영자 시간 예산 — **Claude Code 추정안 제시 → 사용자 승인/반려** (부록 B G8, 적대적 성찰 D2 반영. 사용자 인터뷰는 추정안 평가만 요구)
- Phase 분할 후보 입력 (round-2.5 synthesis C.4 — 저장 대기)
- 외부 연동 LOC 추정은 round-2.5 범위 밖 → round-03 (외부 연동, INDEX.md 정본 기준) 종료 후 합산
- 실거래 활성화 마일스톤: round-04 완료 시점 (§3 실거래 활성화 게이트 참조)

---

## 5. 운영 SOP & 후속 차수

**상태**: 본문 미작성. 후속 차수 목록만 인덱싱.

### 5.1 후속 조사 후보 (정본)

- 정본 인벤토리: `round-02/crosscut/R02-X-new-research-candidates.md`
  - round-02b 후보: 10건 (Claude Code·LLM 미해소)
  - round-03 후보 (INDEX.md 기준 — 외부 연동): 9-11건
  - round-04 후보: 4-7건 (법·세·규제)
  - round-05 후보: 5-12건 (이론 보충)

### 5.2 round-2.5 자체 신규 식별 후보 (저장 대기)

- 정본 인벤토리: `round-2.5/crosscut/R03-X-new-research-candidates.md` *(pending storage)*
- 합본 시점에 R02-X-new-research-candidates 와 통합 정렬 필요

### 5.3 미해결 사실 (cross-round)

- 1차 미해결 #1~#9: `round-01/crosscut/R01-X-unverified-facts.md`
- 2차 검증 결과 (#3~#7 verified): `round-02/crosscut/R02-X-cross-round-fact-verification.md`
- 잔여 미검증: #1, #2, #8, #9 → round-04/round-03(외부 연동) 분류

### 5.4 사용자 행동·신뢰 차원 (round-2.5 미커버)

- 사용자 시간/주의 예산 — round-04 후보 (단, §4의 추정안 승인 프로세스는 round-04 완료 전 진행)
- 사용자 신뢰의 정성적 면 — round-04 후보 (R02-X-new-research-candidates 3층위)
- 하드웨어 evolution 5년 전망 — round-02b 후보 (R02-X-new-research-candidates 3층위)

---

## 부록 A. 차수 매트릭스 (적대적 성찰 D11 반영)

| 차수 | 상태 | 종류 | teammate |
|---|---|---|---|
| round-01 | ✅ 완료 | 1차 광범위 | WA / SE / OA / SS |
| round-02 | ✅ 완료 | 기술·이론 | PI / LM / AT / AR / EM |
| round-2.5 | 🟡 조사 완료, 저장 대기 | 코딩·구현 보충 | WSA / AOC / SHD / VQC / SRC |
| round-02b | ⬜ 후보 | Claude Code·LLM 미해소 보충 | — |
| round-03 *(INDEX.md 기준)* | ⬜ 후보 | 외부 연동 | ES *(예약)* |
| round-04 | ⬜ 후보 | 법·세·규제 | LA *(예약)* |
| round-05 | ⬜ 후보 | 이론 보충 | — |

차수 매트릭스 정본: `prompt/prd-research/INDEX.md` §조사 차수 매트릭스 (본 부록은 그 미러). round-2.5 행 추가는 INDEX.md 갱신 요청 PENDING.

### A.1 round-2.5 teammate 약어 정의 (잠정 — R03 storage 완료 시 사용자 확인 필요)

| 약어 | 잠정 풀네임 | 역할 |
|---|---|---|
| WSA | Workflow Schema Architect | workflow.md 스키마·grammar·predicate DSL |
| AOC | Agent Orchestration Coordinator | hierarchical 패턴·Agent cap·subagent fork 정책 |
| SHD | Skill/Hook/Command Designer | skill·hook·slash command·MCP 분리 정책 |
| VQC | Verification & Quality-Gate Curator | L0~L2 quality gate·judge 결정성·invariant 6항 |
| SRC | State/Recovery/Concurrency Engineer | 3 도메인 FSM·SOT·file lock·재시작 복구 |

본 약어는 storage 완료 후 INDEX.md teammate 식별자 표에 정식 등록.

## 부록 B. 본문 작성 게이트 (적대적 성찰 D2·D4 반영 — 전면 개정)

§2 본문 작성 진입 전 통과해야 할 게이트. **자동 게이트와 사용자 게이트를 분리**하여 사용자 능력 의존성을 제거한다.

### B.1 자동 게이트 (Claude Code 책임, 사용자 승인 불필요)

| ID | 게이트 | 실행 주체 | 차단 조건 |
|---|---|---|---|
| G1 | round-2.5 raw/digest/crosscut storage 완료 | Claude Code 자동 (raw → digest → crosscut 순) | 실패 시 `[STORAGE-FAIL]` 태그로 본문 진입 차단 |
| G2 | `workflow.md` 위치 결정 | Claude Code 자동 (§2.1 권장안 (b) 적용) | 사용자 반려 시 (a) → (c) fallback |
| G3 | parse_workflow.py grammar SPEC + predicate DSL v0 | Claude Code 자동 생성 | 문법 충돌·circular reference 검출 시 차단 |
| G4 | outputs namespace 충돌 규칙 | Claude Code 자동 결정 (task_id.step_id 네임스페이스) | — |
| G5 | round-2.5 teammate 약어 5개 정식 등록 | Claude Code 자동 (INDEX.md 갱신 요청 함께) | — |
| G6 | anchor-exceptions.md 작성 (§2.6.1) | Claude Code 자동 (Dead-man switch 예외 정의) | anchor ② 충돌 검출 시 차단 |
| G7 | round-04 이전 결정 항목 4건 처리 (D5/D8/D9/D10) | Claude Code 자동 (cross-FSM reconciler·judge 결정성·Agent cap·`os.replace` atomicity) | 결정 도출 실패 시 본문 진입 차단 |

### B.2 사용자 게이트 (1회 인터뷰, 추정안 승인/반려 방식)

| ID | 게이트 | 사용자 액션 |
|---|---|---|
| G8 | 1인 운영자 시간 예산 | Claude Code가 추정안 제시 → 사용자 승인/반려 (반려 시 재추정) |
| G9 | 본문 작성 권한 | G1~G8 완료 후 자동 확인 요청 → 사용자 승인 |
| G10 | **실거래 활성화** *(본문 작성 게이트와 독립)* | round-04 완료 후 별도 인터뷰. paper trading은 G9 통과 시 자동 활성화. |

각 절은 §-level "STATUS: PRE-WRITE" 가 유지되는 동안 결정 텍스트 추가 금지.

## 부록 C. 본 스켈레톤의 변경 이력 (적대적 성찰 D13 반영)

### C.1 갱신 룰 (신규)

본문 1줄 이상 추가/수정 시 부록 C에 1줄 등록 의무. 등록 누락 시 `validate_traceability.py` family가 차단 (별도 step에서 룰 추가).

### C.2 이력

- 2026-05-17: 초기 생성. round-2.5 (코딩·구현 보충 축) 조사 종료 시점에 역추적 태그·연결선만 적재. 본문 0줄.
- 2026-05-17: 적대적 성찰 보고서 반영 (방어 불가 13건 중 PRD 본문 범위 12건 반영). 변경 사항:
  - §0.1 차수 식별자 거버넌스 신규 (D1·C6)
  - §1 CLAUDE.md 최종 목표 인용 + 사용자 능력 전제 명시 (D3 3층위 훼손 방지·D2)
  - §2.1 workflow.md 위치 권장안 (b) 등재·자동 결정 룰 명시 (D3·D4)
  - §2.2/2.4/2.5 본문 동시 결정 항목 격상 (D5·D7·D8·D9·D10)
  - §2.6.1 Dead-man switch anchor ② 예외 후보 정의 (D7)
  - §3 실거래 활성화 게이트 추가 (D6)
  - §4 시간 예산을 추정안 승인 방식으로 변경 (D2)
  - 부록 A.1 round-2.5 teammate 약어 잠정 풀네임 5개 등재 (D11)
  - 부록 B 자동/사용자 게이트 분리 전면 개정 (D2·D4)
  - 부록 C 갱신 룰 신규 (D13)
  - 부록 D §3 ↔ §2 cross-reference 매트릭스 신규 (D12)
  - PENDING: `_meta/anchor-exceptions.md` 신설·INDEX.md 차수 매트릭스 갱신·`prd-research/round-03/` → `round-2.5/` rename·파일 자체 rename(`prd-skeleton.md` 후보) — 별도 step

## 부록 D. §3 KR/US 도메인 요구 ↔ §2 기술 절 매트릭스 (적대적 성찰 D12 반영)

**상태**: 본문 미작성. 본 부록은 매핑 골격만 제공. 본문 작성 게이트 통과 후 충전.

| §3 도메인 요구 | §2 기술 절 | 입력 디지스트 |
|---|---|---|
| KR 장 시간 인식 (KST·반장) | §2.1 workflow.md schedule predicate / §2.5 KR session FSM | R02-AR-A1-scheduling |
| US 장 시간 인식 (ET·서머타임·프리/애프터) | §2.1 동일 / §2.5 US session FSM | R02-AR-A1-scheduling / R02-EM-A6-paper-to-live |
| KR 통계 차이 (분리·종목·통화) | §2.4 invariant 6항 (KST-ET 듀얼) | R02-EM-A4-trading-stat-foundations |
| KR 외국인 흐름 스크리닝 | §2.3 W-skill (kospi-foreign-flow-screener) | R03-SHD W-skill 군 |
| KR 공시 감시 | §2.3 W-skill (kr-disclosure-watcher) | R03-SHD W-skill 군 |
| KR 주문 (KIS) | §2.3 W-skill (kis-order-bracket) / §2.5 order FSM | R03-SHD / R03-SRC |
| US 프리마켓 gap | §2.3 W-skill (premarket-gap-scanner) | R03-SHD |
| US 주문 (Alpaca) | §2.3 W-skill (alpaca-order-bracket) / §2.5 order FSM | R03-SHD / R03-SRC |
| paper → live 승급 | §2.4 quality gate L1~L2 / §3 실거래 활성화 게이트 | R02-EM-A6-paper-to-live |
| Knight Capital 회피 (멱등성·중복 방지) | §2.4 invariant 6항 / §2.5 order FSM | R03-VQC / R03-SRC |
| 재시작 복구 (locale·timezone·partial fill) | §2.5 SRC P-2 cross-FSM reconciler / §2.5 `os.replace` | R03-SRC |
| Dead-man switch | §2.5 SRC P-5 / §2.6.1 anchor ② 예외 | R03-SRC / `_meta/anchor-exceptions.md` (pending) |
| KR 자본시장법·자동매매 등록 | round-04 | R02-X-new-research-candidates §round-04 |
| KR 양도세·W-8BEN | round-04 | 동일 |

본 매트릭스는 본문 작성 시 양방향 추적성 유지의 1차 surface. validate_traceability.py family CT1-CT5 검증에 활용.
