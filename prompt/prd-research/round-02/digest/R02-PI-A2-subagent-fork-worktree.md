---
id: R02-PI-A2-subagent-fork-worktree
round: 2
teammate: PI
axis_id: A2
axis_name: Sub-agent / Teammate / `/fork-session` / Worktree 격리
canonical_axis: multi-teammate
kind: digest
created_at: 2026-05-17
source_question: |
  Claude Code의 격리·병렬·fork 메커니즘 정확한 사양.
  1차 미해결 #4 (`/fork`·Worktree 격리·메모리 공유) 검증. 파킹로트 T4.
sources:
  - https://code.claude.com/docs/en/sub-agents
  - https://code.claude.com/docs/en/agent-teams
linked:
  - R01-WA-A6-multi-teammate
  - R02-PI-full
extracted_from: R02-PI-full
extracts_sections: ["§B Sub-agent / Teammate / /fork / Worktree"]
tradeoffs:
  - "Subagent 단순함·단방향 회신 vs Teammate experimental·lead 단일점 장애"
  - "`/fork-session` transcript 복제·메모리 격리 vs Worktree FS 격리·세션당 1회"
choices_count: 4  # Subagent / Teammate / fork-session / Worktree
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  1차 #4 verified: Subagent는 부모 conversation history 미상속, summary만 회신.
  Teammate (CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1, v2.1.32+)는 experimental — lead 죽으면 전체 붕괴.
---

# R02-PI-A2: Sub-agent / Teammate / fork / Worktree

## 6-field

**작동 원리**
- **Subagent**: 동일 세션 내 별도 context window spawn. system prompt = subagent markdown body. 부모 history 미공유. summary만 회신. `.claude/agents/<name>.md`. nested subagent 불가(Plan agent로만 우회). `isolation: worktree` 옵션.
- **Teammate**: 별도 Claude Code 인스턴스. 독립 context + mailbox + 공유 task list. 부모 history 미상속, CLAUDE.md·MCP·skills 자동 로드. `~/.claude/teams/{team}/config.json`.
- **`/fork-session`**: transcript 복제 + 새 session ID. 부모 세션 불변, 메모리 공유 없음.
- **`EnterWorktree`**: `.claude/worktrees/` git worktree 생성, cwd 전환 + cwd-dependent 캐시 클리어. 세션 cwd 전환.

**전제 조건**
- Subagent: 없음
- Teammate: `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1` + v2.1.32+
- Worktree: git repo

**트레이드오프**
- 1.1 max-util: Subagent로 백테스트·스크리너 격리해 main context 보존. Teammate로 한국주식 lead × 미국주식 worker × 리스크 reviewer 동시 진행.
- 1.2 limit-aware: Teammate **lead 고정** + **`/resume`·`/rewind` 시 in-process teammate 미복원** + **nested team 불가** + **per-teammate permission mode 불가** → 24/7 운영에서 lead 죽으면 붕괴.

**한계**
- Teammate는 experimental (안정성 보증 없음)
- Subagent 컨텍스트 단방향, parent와 message 교환 불가
- 동시 실행 cap 미문서화 (확인 필요)
- `EnterWorktree`는 세션당 하나만 활성

**반증/실패**
공식 limitations: "Task status can lag — teammates sometimes fail to mark tasks as completed, which blocks dependent tasks"

**로컬 실행 태그**
[LOCAL-OK] 모두 로컬 프로세스 (모델 호출은 Anthropic API).

## PRD 함의

- Subagent 부모 history 미상속 → stateful 워크플로우는 SOT(JSONL/SQLite) 영속 + SessionStart hook reload.
- Teammate experimental → 24/7 자동매매 backbone으로 사용 금지. 분석·EOD 작업만 권장.
- Multi-agent debate는 sub-agent 병렬 호출로 구현 (main agent가 결과 통합).

## Sources

- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/agent-teams
