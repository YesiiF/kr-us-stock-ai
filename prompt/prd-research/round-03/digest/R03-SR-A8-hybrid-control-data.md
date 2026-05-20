---
id: R03-SR-A8-hybrid-control-data
round: 3
teammate: SR
axis_id: A8
axis_name: Hybrid Control Plane (FSM) + Data Plane (File) + AgenticWorkflow inheritance
canonical_axis: hybrid-layered-architecture
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§혼합 가능 여부 및 패턴 — 권장 아키텍처", "§AgenticWorkflow 재사용 자산 매핑"]
tradeoffs:
  - "Control plane FSM 강제 vs Data plane file 가벼움 — 직교"
  - "MVP 단순 (5.1) → Saga 강성 (5.2 add) → 전체 FSM (5.2)"
choices_count: 4  # 적용 우선순위 4단계
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  File-based 와 FSM 를 어떻게 직교 조합하나. R02-AT-A7 §5 "검증된 인프라
  위에 modern agentic" 의 SR 도메인 구현.
sources: []
linked: [R03-SR-full, R03-SR-A3-file-based-state, R03-SR-A4-fsm-transitions, R03-WS-A7-hybrid-pattern, R03-OC-A7-hybrid-4layer, R03-SH-A7-hybrid-4layer, R03-VQ-A8-risk-proportional-hybrid, R02-AT-A7-classical-principles]
saas_flag: false
notes: |
  R02-AT-A7 §5 직접 인용: "검증된 인프라(5.2) 위에 modern agentic(5.1) 얹는다
  — 반대 순서면 시스템 무너짐." 본 보고서는 strict 채택.
---

# SR A8 — Hybrid: Control Plane (FSM) + Data Plane (File)

## R02-AT-A7 §5 정신 직접 채택

> "검증된 인프라 (5.2) 위에 modern agentic (5.1) 얹는다.
> 반대 순서면 시스템 무너짐."

→ 권장 = **Control plane = FSM (5.2) + Data plane = File-based (5.1)** 직교.

## 권장 아키텍처

```
┌────────────────────────────────────────────────────────────────┐
│  Control Plane (Branch 5.2 — FSM)                              │
│  ──────────────────────────────────────                        │
│  transitions.yaml + WorkflowFSM:                               │
│    INIT → UNIVERSE_LOADED → SCREENED → SIGNAL_GENERATED →      │
│    RISK_CHECKED → ORDERED → JOURNALED                          │
│                                                                 │
│  - Phase 전이 강제                                              │
│  - Forbidden transition 차단                                    │
│  - Guard evaluation + invariant check                          │
│  - Saga compensation 정의                                       │
│  - Circuit breaker state                                       │
└────────────────────────────────────────────────────────────────┘
                            ↑ writes via FSM only
┌────────────────────────────────────────────────────────────────┐
│  Data Plane (Branch 5.1 — File-Based)                          │
│  ──────────────────────────────────────                        │
│  state.yaml (SOT)        — pointer / phase / portfolio summary │
│  outputs/step-N-*.json   — per-task artifacts (immutable)      │
│  checkpoints/*.yaml      — phase transition snapshots          │
│  journal/orders-*.jsonl  — append-only event log               │
│  tick-cache/*.parquet    — heavy time-series                   │
│  dedup.sqlite (WAL)      — client-side idempotency             │
│                                                                 │
│  - 사람 읽기 가능, debuggable                                    │
│  - rsync/robocopy 단순 백업                                      │
│  - LLM Read tool 직접 접근                                       │
└────────────────────────────────────────────────────────────────┘
```

## 규칙 5종

1. **모든 SOT 쓰기는 FSM transition 경유** (5.2 강제).
2. **모든 무거운 데이터는 file/SQLite 외부화** (5.1 분리).
3. **Subagent 는 5.1 만 본다**: state.yaml + outputs/. FSM 존재 모름.
4. **Orchestrator 만 5.2 본다**: fsm.attempt() + fold-back.
5. **Hook 은 둘 다 본다**: validate_fsm.py + validate_sot_invariants(),
   AgenticWorkflow 기존 `update_work_log.py`·`restore_context.py` 활용.

## 절대 기준 정합 매트릭스

| 절대 기준 | 5.1 | 5.2 | Hybrid |
|---|---|---|---|
| **1. 품질 최우선** | 디버그 친화 | invariant 강제 | **둘 다 — 최고 품질** |
| **2. 단일 SOT + 단일 writer** | filelock + orchestrator-only | FSM transition 단일 진입점 | 양쪽 enforce, FSM 1차 게이트 |
| **3. CCP (코드 변경 전 분석)** | schema 변경 review | transitions.yaml 영향 시각화 | transitions.yaml + schema 함께 review |

## 구성 요소별 적합 매트릭스

| 워크플로우 구성 요소 | 5.1 | 5.2 | 권장 |
|---|---|---|---|
| Universe 로드 (linear) | 5/5 | 3/5 over-engineered | **5.1** |
| 스크리너 (병렬, 독립) | 5/5 | 3/5 | **5.1** |
| Signal 생성 (LLM 분석) | 4/5 | 4/5 | **혼합** (FSM phase 만, 내부 file) |
| Risk check + guard 평가 | 3/5 (invariant 약함) | 5/5 | **5.2** |
| 주문 (irreversible, Saga) | 2/5 (위험) | 5/5 | **5.2 (필수)** |
| Order journal (append-only) | 5/5 | 4/5 | **5.1** (Event Sourcing JSONL) |
| 종목별 lifecycle | 2/5 | 5/5 | **5.2** (per-symbol FSM) |
| Postmortem 분석 | 5/5 | 3/5 | **5.1** |
| 백테스트 reproducibility | 3/5 | 5/5 | **5.2** (FSM 결정성) |
| 사람 디버깅 | 5/5 | 4/5 | **5.1** (텍스트 검색) |
| 컴플라이언스 audit | 3/5 | 5/5 | **5.2** (transition_log) |

**핵심 통찰**: 비가역 외부 부작용 (주문) 경계 = FSM 강제 도움.
가역 분석 단계 = file 가벼움 활용.

## AgenticWorkflow 재사용 매트릭스 (90%+)

| 부모 컴포넌트 | 트레이딩 활용 |
|---|---|
| `_context_lib.py:atomic_write` | state.yaml 그대로 사용 |
| `_context_lib.py:SOT_FILENAMES` | 트레이딩 SOT 추가 |
| `_context_lib.py:capture_sot` | SessionStart hook 자동 |
| `restore_context.py` | 워크플로우 재개 hint 추가 |
| `generate_context_summary.py` | Stop hook 트레이딩 phase 기록 |
| `update_work_log.py` | PostToolUse 트레이딩 도구 추적 |
| `save_context.py` (PreCompact / SessionEnd) | 미체결 주문 + portfolio dump 추가 |
| `block_destructive_commands.py` | `rm state.yaml`·`del state.yaml` 차단 |
| `output_secret_filter.py` | KIS API key 차단 그대로 |
| `validate_workflow.py` (W1-W8) | 트레이딩 DNA 검증 |
| `query_workflow.py` | FSM 시각화 확장 |
| `setup_init.py` | 트레이딩 디렉토리 자동 생성 |
| Knowledge Archive (`knowledge-index.jsonl`) | 트레이딩 학습 |
| Error Taxonomy 12 패턴 | 트레이딩 실패 분류 |

→ **새 의존성 거의 없음**.

## 적용 우선순위 (Phase 3 시나리오 매핑)

1. **MVP** (1주차, Rapid-Prototype): Branch 5.1만으로 daily workflow.
2. **Saga / Order 단계** (2주차, Balanced 진입): ORDERED 전후를 5.2 승격.
   transitions.yaml ORDERED/COMPENSATING/HALTED + dedup.sqlite + 인간 notification.
3. **전체 FSM 승격** (3주차, Balanced 안정): 모든 phase transitions.yaml 이전.
4. **per-symbol FSM** (선택, 4주차, Full-Defensive): 종목별 lifecycle FSM.

## 5 영역 hybrid 결합

본 SR Control+Data plane + 다른 영역:
- WS Pattern H-1 → Procedural backbone 의 step 이 FSM transition 매핑.
- OC 4-Layer → L2 orchestrator 가 FSM 호출 단일 진입점, L1 daemon 이 SOT enqueue.
- SH 4-Layer → L1 hooks 이 validate_fsm.py + validate_sot_invariants() 실행.
- VQ Risk-proportional → BR-5 ORDERED state 전이 시 V0-V5 강제.

→ R02-AT-A7 §5 "검증된 인프라 + modern agentic" 5 영역 모두 동일 메타 패턴.

세부 통합: [[R03-X-phase234-synthesis]] §Phase 4.

## 잔존 리스크 (round-04 우선)

1. transitions.yaml ↔ action 함수 sync drift — setup_init 자동 검증.
2. LLM 직접 SOT 편집 우회 — hook 차단 메커니즘.
3. 부분 fill 주문 saga 복구 명세.
4. RPO 5m / RTO 30m drill 실측.
5. OneDrive/iCloud 경로 자동 검출 부재.

## 권장 (PRD §9/§18/§19 입력)

- Hybrid control+data 채택, MVP 5.1 → Saga 5.2 → 전체 5.2 점진.
- AgenticWorkflow 90%+ 재사용 명문화.
- transitions.yaml + state.yaml + dedup.sqlite 3 layer 의무.
- RPO 5m / RTO 30m mock drill 분기 1회 운영 SOP.
- OneDrive 경로 setup_init hook 자동 검출.
