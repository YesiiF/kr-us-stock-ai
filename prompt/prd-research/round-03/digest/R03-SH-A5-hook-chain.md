---
id: R03-SH-A5-hook-chain
round: 3
teammate: SH
axis_id: A5
axis_name: Hook chain 패턴 (in-script vs file-touch)
canonical_axis: hooks-mapping
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§Hook chains (hook → hook)", "§Hook → Skill triggering pattern"]
tradeoffs:
  - "in-script chain (단일 process, 단순) vs file-touch chain (event-driven, 분산)"
  - "additionalContext (간접 권유) vs exit 2 stderr (강제)"
choices_count: 3  # 3 bridge patterns
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Hook 간 chain 어떻게 — Claude Code 가 native chain primitive 미제공.
  Hook 이 skill 호출 (model 만 invoke 가능) 어떻게 우회.
sources: []
linked: [R03-SH-full, R02-PI-A1-hooks]
saas_flag: false
notes: |
  3 indirect bridge: additionalContext / UserPromptExpansion / exit 2 stderr.
  Pattern (2) cleanest, (3) strongest.
---

# SH A5 — Hook Chain Patterns

## Hook → Hook chain

Claude Code 가 native chain primitive 미제공 — 2가지 우회:

### A. In-script chain (단일 process)

```
SessionStart hook 단일 script:
  1. market_calendar_loader.py
  2. mcp_health_check.py
  3. (if today is OPEN) critical_state_dump.py --restore
```

→ Thin dispatcher 사용 (본 시스템 `context_guard.py` 이미 동일 패턴, `--mode=...`).

### B. File-touch chain (event-driven)

```
PostToolUse(Bash) writes runtime/last-fill.json
  ↓
external watchdog (systemd path-monitor / fswatch) sees file change
  ↓
triggers out-of-process notification script
```

→ Hook 자체 빠르게 (UserPromptSubmit ≤30s, command default 600s), heavy lifting off the hot path.

### 본 PRD 권장

| Use case | Pattern |
|---|---|
| SessionStart 다중 script | **A** (in-script dispatcher) |
| PostToolUse → Stop 연계 | **B** (file-touch via SOT) |
| EOD journal trigger | **B** (Stop hook reads runtime/last-fill.json) |
| DART feed 갱신 | **B** (FileChanged event, R02-PI-A1) |

## Hook → Skill triggering (간접 bridge 3종)

Skills 는 **model 만 invoke 가능** (hook 직접 호출 X). 3가지 우회:

### 1. additionalContext injection

```python
# SessionStart hook stdout
print("# Reminder: today the agent should use the position-sizer skill before any order")
```

→ 다음 system message 에 inject → 모델의 auto-invoke 경향 ↑.
- R02-PI-A1: `additionalContext` 표준 채널.
- **간접 권유, 강제 X**.

### 2. UserPromptExpansion (R02-PI-A1 catalogs)

```python
# UserPromptSubmit hook rewrites user prompt
"오늘 코스피 어때?" → "/morning-brief-kr ; 오늘 코스피 어때?"
```

→ 모델이 `/morning-brief-kr` slash command 우선 실행.
- **Cleanest** pattern.
- 사용자 prompt 가 자동 확장 — 사용자 surprise 위험.

### 3. exit 2 + stderr feedback

```python
print("Use the `position-sizer` skill first.", file=sys.stderr)
sys.exit(2)
```

→ Claude 가 stderr 텍스트 보고 re-plan.
- **Strongest enforcement**.
- `permissionDecision: "allow"` 우회 불가 (R02-PI-A1).

## 본 PRD 권장 mapping

| Hook 의도 | Bridge |
|---|---|
| 오늘 권장 skill 안내 | 1 (additionalContext) |
| 자동 slash 트리거 (장전 09:00 KST) | 2 (UserPromptExpansion) |
| 주문 verb 차단 | 3 (exit 2 stderr) |
| Order intent → position-sizer 강제 | 3 (exit 2) |

## File-touch chain 구체 예 (Specific)

```
PostToolUse(Bash) parse_kis_order_response.py
  ↓ writes runtime/kis-latest-fill.json
  ↓
Stop hook kr_eod_journal_check.py reads it
  ↓ if fill counts changed, mark "journal_needs_update"
  ↓
Next SessionStart inject_korean_market_state.py reads "journal_needs_update"
  ↓ adds "REMINDER: 어제 매매 일지 미작성" to additionalContext
```

3-event chain via file state — no event-chaining primitive needed.

## Limits

R02-PI-A1 명시:
- PreToolUse exit 2: **single tool call** 만 차단. Model 이 batch 일 때 재시도 가능.
- `permissionDecision: "allow"` 가 `permissions.deny` 우회 못함.
- Hook chains 의 모든 timing 은 30s/600s budget 내.

## LOCAL 매핑

| 컴포넌트 | 태그 |
|---|---|
| In-script chain (Python dispatcher) | [LOCAL-OK] |
| File-touch chain (fswatch / systemd path-monitor) | [LOCAL-OK] |
| additionalContext / UserPromptExpansion / exit 2 | [LOCAL-OK] |
| HTTP hook 외부 endpoint | [LOCAL-PARTIAL] (트레이딩 결정 경로 [BLOCKED]) |
