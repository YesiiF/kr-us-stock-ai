---
id: R03-OC-A1-orchestration-pattern
round: 3
teammate: OC
axis_id: A1
axis_name: 오케스트레이션 패턴 (Centralized vs Distributed) — Claude Code 제약 기준
canonical_axis: orchestration-pattern
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["Branch 2.1 §관점 + 책임 매트릭스", "Branch 2.2 §관점 + Claude Code 제약"]
tradeoffs:
  - "Centralized SPOF vs Distributed eventual consistency"
  - "단방향 회신 자연 정합 (2.1) vs file-mediated 우회 필수 (2.2)"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  본 PRD scope 에서 default orchestration 패턴은? Claude Code 의 sub-agent
  격리 제약이 어느 branch 를 자연스럽게 만드는가.
sources: []
linked: [R03-OC-full, R03-WS-A7-hybrid-pattern, R02-AT-A3-multi-agent-patterns, R02-PI-A2-subagent-fork-worktree]
saas_flag: false
notes: |
  **R02-AT-A3 핵심 인용**: "Swarm 거부: sub-agent 격리 제약. Hierarchical only (main 경유)."
  → Distributed 는 원형 그대로 불가, file-mediated 변종으로만.
---

# OC A1 — Orchestration Pattern

## 본질 정의

### Branch 2.1 Centralized
- 단일 Orchestrator 가 workflow.md 파싱·분해·디스패치·결과 수집·SOT commit.
- 모든 제어 흐름이 Orchestrator 컨텍스트에 집중.
- R02-AT-A3: **Hierarchical (BDI, Rao 1991) 5/5 적용도** — Claude Code 기본 구조.
- R02-AT-A3: **MetaGPT SOP 5/5 적용도** — "본 PRD 워크플로우의 직접 영감".

### Branch 2.2 Distributed (Swarm)
- 전용 specialist 들이 자율 협업, 단일 제어점 없음.
- **R02-AT-A3 명시적 거부**: "Swarm 거부 (sub-agent 격리 제약). Hierarchical only".
- 즉 원형 swarm 불가. **File-mediated swarm** (SOT + mailbox + handoff rules YAML)
  변종으로만 구현 가능.
- "orchestrator-less" = "orchestrator = SOT schema + handoff rules" (declarative).

## 책임 매트릭스 (Centralized)

| 영역 | Orchestrator | Subagent |
|---|---|---|
| workflow.md 파싱 | Yes | No (메타 모름) |
| Task 분해 | Yes (TaskCreate) | No |
| Subagent 호출 | Yes (Agent tool) | No (nested 불가) |
| **SOT 쓰기** | **Yes (단독)** | No (read-only 권장) |
| 도메인 분석 | No | Yes (단일 책임) |
| 품질 게이트 L0~L2 | Yes | No |
| 결과 회신 | — | Yes (구조화 summary) |

## DNA 유전 (부모 → 자식)

부모 AgenticWorkflow `.claude/agents/` 의 reviewer/fact-checker/translator 패턴
= 정확한 Centralized 본보기 (read-only + 단방향 회신 + isolation: worktree).
자식 시스템 (KR+US 주식) 에 그대로 유전.

## Claude Code 격리 제약과의 정합

| 도구 | Centralized fit | Distributed fit |
|---|---|---|
| Subagent (단방향 회신, R02-PI-A2) | **5/5** 자연 정합 | 3/5 (file 매개) |
| Agent Teams (EXPERIMENTAL) | 보조 (EOD 한정) | 자연 정합 (mailbox+shared task) |
| /fork-session (transcript clone) | 시나리오 분기에 적합 | 분기 task 자체로 대체 가능 |
| Worker-to-worker direct messaging | N/A | **BLOCKED** (R02-PI-A2) |

## 본 PRD scope 권장

**Centralized default**. R02-AT-A3 격리 제약과 자연 정합. 부모 DNA 유전.

**Distributed 보조** 적용 영역:
- 24/7 시장 모니터 daemon (NSSM/launchd/systemd, R02-AR-A2)
- 시간대 불일치 워크플로우 (KR KST 09-15 vs US KST 22-05)
- bull/bear/quant Debate (선택)

세부 4-Layer 하이브리드: [[R03-OC-A7-hybrid-4layer]].
