---
id: R03-OC-A7-hybrid-4layer
round: 3
teammate: OC
axis_id: A7
axis_name: 4-Layer 하이브리드 아키텍처 (Daemon / Centralized / Subagents / Fork)
canonical_axis: hybrid-layered-architecture
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§혼합 가능 여부 및 패턴 — 권장 하이브리드 아키텍처"]
tradeoffs:
  - "Distributed daemon 24/7 (L1) vs Centralized session (L2)"
  - "Specialist subagent 격리 (L3) vs Fork 시나리오 (L4)"
choices_count: 4  # 4 layers
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Centralized + Distributed + Subagent + Fork 를 어떻게 layer 로 조합할까.
sources: []
linked: [R03-OC-full, R03-WS-A7-hybrid-pattern, R03-SH-A7-hybrid-4layer, R03-VQ-A8-risk-proportional-hybrid, R03-SR-A8-hybrid-control-data, R02-AT-A7-classical-principles]
saas_flag: false
notes: |
  본 axis 가 5 영역 hybrid 의 OC 도메인 구현. R02-AT-A7 §5 "검증된 인프라
  위에 modern agentic" 의 4-layer 표현.
---

# OC A7 — 4-Layer Hybrid Architecture

```
┌──────────────────────────────────────────────────────────────┐
│  Layer 1: Distributed daemons (NSSM/systemd, 24/7)           │
│  ─ KR market watcher                                          │
│  ─ US market watcher                                          │
│  ─ Order execution daemon (idempotent)                        │
│  ─ Heartbeat / kill-switch                                    │
│  → SQLite WAL SOT 에 이벤트 enqueue                          │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 2: Centralized Claude Code orchestrator (사용자 깨움) │
│  ─ workflow.md 파싱                                           │
│  ─ Task graph 생성·디스패치                                  │
│  ─ Subagent 호출 (Agent tool, isolation=worktree)            │
│  ─ 품질 게이트 L0-L2                                          │
│  ─ Final decision + SOT commit                                │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 3: Specialist subagents (isolated, single-task)       │
│  ─ kr-screener / us-screener (병렬)                          │
│  ─ fundamental / technical analysts                          │
│  ─ risk-officer                                              │
│  ─ portfolio-synthesizer                                     │
│  ─ reviewer / fact-checker / translator (부모 DNA)           │
└──────────────────────────────────────────────────────────────┘
                          ↓
┌──────────────────────────────────────────────────────────────┐
│  Layer 4: Exploratory /fork branches (시나리오 분기)         │
│  ─ FOMC up / down / hold                                     │
│  ─ Momentum vs Mean reversion                                │
└──────────────────────────────────────────────────────────────┘
```

## Hybrid 코드 예시

```python
# === Daemon (L1) ===
# orchestrator-watcher.py (NSSM service)
def market_watcher_kr():
    while True:
        if is_kr_market_event():
            sot.enqueue("q_orchestrator_wake", {
                "trigger": "kr_market_event", "ts": now(),
                "details": collect_event()})
        sleep(60)

# === Claude Code session (L2) ===
def orchestrator_main():
    wake_event = sot.dequeue("q_orchestrator_wake")
    if not wake_event:
        return "no work"
    workflow = parse_workflow_md("workflow.md")
    steps = workflow.steps_for_trigger(wake_event.trigger)
    run_step_graph(steps, sot, wake_event)
    sot.enqueue("q_post_decision", {"decision_id": ...})
```

## Layer 별 책임 매트릭스

| 책임 | L1 Daemon | L2 Orchestrator | L3 Subagent | L4 Fork |
|---|---|---|---|---|
| 24/7 실행 | ✓ | | | |
| Workflow 파싱 | | ✓ | | |
| Task graph | | ✓ | | |
| 도메인 분석 | | | ✓ | |
| 품질 게이트 | | ✓ | | |
| 시나리오 분기 | | | | ✓ |
| SOT 단독 쓰기 | (이벤트 enqueue) | ✓ (final commit) | (자기 artifact only) | (artifact only) |

## 의사결정 매트릭스 (어느 layer 에 둘까)

| 질문 | Yes | No |
|---|---|---|
| 24/7 동작 필요? | L1 | L2-L3 |
| 사용자 깨어있을 때만? | L2 | L1 |
| 단일 책임·격리 가능? | L3 | L2 |
| 시나리오 분기·대조 가설? | L4 | L2-L3 |
| 정량 데이터 처리·표 추출? | L1 or L3 (코드) | LLM 직접 처리 금지 (R02-AT-A4) |
| 사람 판단·승인 필요? | L2 + 사용자 prompt | 자동 |

## 5 영역 hybrid 결합

본 OC 4-Layer 와 다른 영역 hybrid 매트릭스:
- WS Pattern H-1 → L2 procedural + 일부 L3 declarative pocket
- SH 4-Layer → L0 primitives + L1 hooks + L2 infra skills + L3 domain skills + L4 commands
- VQ Risk-proportional → L2 게이트 + L3 BR-3 selective + L4 BR-4/5 strict + HITL
- SR Control+Data plane → L2-L3 FSM transitions + L1-L4 file-based

→ 5 영역 모두 "검증된 인프라 + modern agentic" 의 동일 메타 패턴 (R02-AT-A7 §5).
세부 통합: [[R03-X-phase234-synthesis]] §Phase 4.
