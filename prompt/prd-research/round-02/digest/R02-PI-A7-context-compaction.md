---
id: R02-PI-A7-context-compaction
round: 2
teammate: PI
axis_id: A7
axis_name: Context window 관리·Compaction·세션 영속
canonical_axis: context-compaction
kind: digest
created_at: 2026-05-17
source_question: |
  Auto-compaction 임계·MicroCompact·/compact·/clear·세션 영속 메커니즘.
  1M context와의 정합성 문제.
sources:
  - https://code.claude.com/docs/en/how-claude-code-works
  - https://code.claude.com/docs/en/context-window
  - https://github.com/anthropics/claude-code/issues/34202
  - https://www.morphllm.com/claude-code-auto-compact
linked:
  - R02-PI-full
  - R02-LM-A1-claude-pricing
extracted_from: R02-PI-full
extracts_sections: ["§G Context window 관리 & Compaction"]
tradeoffs:
  - "1.1 PreCompact hook으로 critical state dump + session resume vs 1.2 150K threshold가 1M과 불일치 → 단일 long session 무의미"
choices_count: 4  # auto-compaction / microcompact / /compact / /clear
status: final
confidence: high
unresolved:
  - "/microcompact CLI command 존재 여부 ([추측])"
  - "Configurable threshold (Issue #41818 open)"
saas_flag: false
notes: |
  결정적 충돌: hardcoded ~150K compaction threshold (Issue #34202) vs 1M context.
  1M에서 15% 사용에 compact 발화. path-scoped rules / nested CLAUDE.md는 compact 후 lost.
---

# R02-PI-A7: Context window & Compaction

## 6-field

**작동 원리**
- **Auto-compaction**: hardcoded **~150K token threshold** (server-side). 200K window = 75%, 1M window = 15%. 트리거 시 conversation → structured summary, system prompt / CLAUDE.md / 메모리 / 스킬 일부만 보존.
- **MicroCompact**: warning threshold 초과 시 매 turn 자동, **LLM 없이** redundant tool output 제거.
- **`/compact`**: 사용자 명시 + focus argument (`/compact focus on the API changes`).
- **`/clear`**: 전체 history 삭제, fresh session.
- **세션 영속**: `~/.claude/projects/<project>/<session_id>/conversation.jsonl` plaintext JSONL append. `--resume` / `--continue` / `--fork-session` 지원. session ID = UUID. project path = git repo root (worktree 공유).

**전제 조건**
- `cleanupPeriodDays` setting으로 자동 삭제

**트레이드오프**
- 1.1: PreCompact hook으로 자동매매 critical state(미체결 주문, position) disk dump 후 compact. session resume으로 24/7 연속.
- 1.2: **150K threshold가 1M context와 불일치** (GitHub #34202, configurable 요청 open). path-scoped rules / nested CLAUDE.md는 **compact 후 lost** (재read까지). Skill body 5K/25K cap truncate. → **long session 1회보다 task당 fresh session 안전**.

**한계**
- Compaction 임계 변경 불가
- "Thrashing error" — 단일 파일/output이 너무 커서 compact 직후 즉시 다시 채우면 auto-compact 중단
- `/microcompact` 자체 CLI command 아닌 자동 메커니즘 ([추측])

**반증/실패**
공식 인정: "detailed instructions from early in the conversation may be lost" (compaction summary는 코드 패턴은 잘 보존하지만).

**로컬 실행 태그**
[LOCAL-OK] (압축 로직 클라이언트) / 단 LLM 요약 호출은 Anthropic API 경유. 1M context는 API tier 의존 (SaaS-FLAG 부분적).

## PRD 함의

- "단일 세션 24h+ 운영" 가정 금지. 한국+미국 양 시장 동시 운영 시 15% 이용률에서 compact.
- 세션 분할 전략: 시장별·전략별 fresh session + disk SOT + SessionStart hook reload.
- PreCompact hook으로 critical state(미체결 주문, position) 디스크 dump 필수.

## Sources

- https://code.claude.com/docs/en/how-claude-code-works
- https://code.claude.com/docs/en/context-window
- https://github.com/anthropics/claude-code/issues/34202
