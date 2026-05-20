---
id: R02-PI-A5-skill-system
round: 2
teammate: PI
axis_id: A5
axis_name: Skill system (frontmatter·budget·lifecycle·invocation)
canonical_axis: skill-system
kind: digest
created_at: 2026-05-17
source_question: |
  Skill의 frontmatter·budget·body 로드 시점·path-scope·disable-model-invocation·context fork.
sources:
  - https://code.claude.com/docs/en/skills
  - https://code.claude.com/docs/en/context-window
linked:
  - R02-PI-full
extracted_from: R02-PI-full
extracts_sections: ["§E Skill system"]
tradeoffs:
  - "1.1 도메인 스킬 풀 + path-scope + disable-model-invocation 게이트 vs 1.2 listing budget overflow → invoke 드문 skill drop"
choices_count: 3  # description-only / body-lazy / context fork
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Skill body는 한번 로드되면 세션 내 영속 (re-read 안 됨). compaction 후 5K/skill, 25K total cap.
---

# R02-PI-A5: Skill system

## 6-field

**작동 원리**
`<scope>/skills/<name>/SKILL.md` (YAML frontmatter + markdown body). Description은 **항상 컨텍스트 적재** (invoke 판단용), body는 **invoke 시에만 로드**. `disable-model-invocation: true` → 사용자 명시적 `/name`만 가능 (description도 미로드). `context: fork` → forked subagent에서 실행. `paths:` frontmatter로 path-scoped activation. `!`command`` inline shell. Skill body는 세션 내 영속(re-read 안 됨).

**전제 조건**
- Skill listing budget: 컨텍스트 윈도우의 **1% (`skillListingBudgetFraction`)**
- Description+when_to_use 각 항목 **1,536 chars cap**
- `allowed-tools` frontmatter는 workspace trust dialog 승인 후 발효

**트레이드오프**
- 1.1: backtest-expert, vcp-screener, position-sizer 등 도메인 스킬 풀 → 진입 시 자동 매칭. `disable-model-invocation: true`로 risk-critical 액션(`/deploy`, `/submit-order`) 사용자 게이트 강제. `paths:` frontmatter로 한국 종목 파일 열 때만 KIS rules 로드.
- 1.2: **Skill 다수 시 listing budget overflow → invoke 드문 skill description부터 drop** → 사실상 invisible. body는 invoke 후에도 **5K tokens/skill cap, 25K 전체 cap**으로 compaction 후 truncate. reference.md / scripts/ 분리 필수.

**한계**
- Plugin skill은 `hooks` / `mcpServers` / `permissionMode` frontmatter 무시 (보안)
- `--add-dir` 디렉터리 skill 로드되지만 commands/agents 미로드
- `disableSkillShellExecution: true` 시 `!`command`` → `[shell command execution disabled by policy]` 치환 (managed 강제 가능)
- Skill description hard 1,536 chars cap — 길면 잘림

**반증/실패**
공식 troubleshooting: "Skill descriptions are cut short… budget overflow… `/doctor` to check." → skill 너무 많으면 자동 invoke 신뢰성 저하 공식 인정.

**로컬 실행 태그**
[LOCAL-OK]

## PRD 함의

- risk-critical 액션(주문·자본 변경)은 `disable-model-invocation: true`로 사용자 명시 호출만.
- `paths:` frontmatter로 도메인별 자동 활성 (한국 종목 파일 = KIS rules).
- 토큰 최적화: SKILL.md는 가볍게, reference.md/scripts/ 분리.

## Sources

- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/context-window
