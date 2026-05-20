---
id: R03-OC-A5-agent-teams-limits
round: 3
teammate: OC
axis_id: A5
axis_name: Agent Teams 활용 + EXPERIMENTAL 한계
canonical_axis: multi-teammate
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§Agent Teams (Teammates)"]
tradeoffs:
  - "Mailbox+shared task list 의 분산 자연 정합 vs EXPERIMENTAL 불안정"
  - "Lead 단일 책임 vs lead 죽으면 전체 붕괴"
choices_count: 1  # 사용 시점 한정
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Agent Teams 를 본 PRD 어디에 쓸까. EXPERIMENTAL 한계 5건이 24/7 backbone 적용을
  어떻게 막는가.
sources: []
linked: [R03-OC-full, R02-PI-A2-subagent-fork-worktree, R02-AR-A2-process-persistence]
saas_flag: false
notes: |
  R02-PI-A2 EXPERIMENTAL 5 한계 — 본 PRD 의 24/7 backbone 제외 근거.
---

# OC A5 — Agent Teams Limits

## 메커니즘 (R02-PI-A2)

- Teammate = 별도 Claude Code **인스턴스**, 독립 process + context.
- 공유 task list + mailbox 디렉토리.
- Lead 가 task 분배, Worker 가 결과 회신.

## 활성화 조건

```
CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1
Claude Code v2.1.32+
~/.claude/teams/{team}/config.json
```

```json
{
  "lead": "portfolio-synthesizer",
  "members": [
    {"name": "bull-analyst",  "agent_file": ".claude/agents/bull-analyst.md"},
    {"name": "bear-analyst",  "agent_file": ".claude/agents/bear-analyst.md"},
    {"name": "quant-analyst", "agent_file": ".claude/agents/quant-analyst.md"}
  ],
  "shared_task_list": "state/team-bbq-tasks.sqlite",
  "mailbox_dir": "state/team-bbq-mailbox/"
}
```

## 5 치명적 한계 (R02-PI-A2)

1. **Experimental** — 안정성 보증 없음
2. **Lead 죽으면 전체 붕괴** — single point of failure
3. **`/resume`·`/rewind` 시 in-process teammate 미복원**
4. **Nested team 불가**
5. **Per-teammate permission mode 불가**

## 본 PRD 적용 판단

| 사용 영역 | 적합 |
|---|---|
| 24/7 자동매매 backbone | **NO — BLOCKED** (lead SPOF + EXPERIMENTAL) |
| 24h+ 운영 monitor | NO — 위 동일 |
| EOD 분석 (30분 미만) | **OK — 보조** (lead 죽기 전 끝) |
| bull/bear/quant Debate 단발 | OK — 단발 호출 |
| 시나리오 동시 탐색 | OK — fork-session 또는 task fork 권장 |

## 대체 패턴 (Distributed 24/7 needs)

R02-AR-A2 backbone 권장:
- NSSM service (Windows)
- launchd (macOS)
- systemd (Linux)

→ Claude Code 세션은 분석 layer 만, 실제 주문/모니터 daemon 별도.

## Stabilization 시 마이그레이션 경로

Agent Teams 가 stable 해지면 본 시스템 의 `state/mailbox/` + claim-based pull
패턴과 동일 모델 → 즉시 마이그레이션 가능. 현재는 reserved.

## LOCAL 매핑

| 도구 | 태그 |
|---|---|
| Agent Teams (EXPERIMENTAL) | [LOCAL-OK, EXPERIMENTAL, EOD-only] |
| Agent Teams 24/7 backbone | **[LOCAL-BLOCKED]** |
| NSSM / launchd / systemd 대체 | [LOCAL-OK] |
