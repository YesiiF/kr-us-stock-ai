---
id: R02-PI-A3-claudemd-hierarchy
round: 2
teammate: PI
axis_id: A3
axis_name: CLAUDE.md 계층 + @import (5 hop)
canonical_axis: claudemd-hierarchy
kind: digest
created_at: 2026-05-17
source_question: |
  CLAUDE.md 로드 순서·계층·import 깊이·토큰 영향·compaction 후 행동.
sources:
  - https://code.claude.com/docs/en/memory
  - https://code.claude.com/docs/en/context-window
linked:
  - R01-WA-A4-claudemd-hierarchy
  - R02-PI-full
extracted_from: R02-PI-full
extracts_sections: ["§C CLAUDE.md 계층"]
tradeoffs:
  - "1.1 계층+import 도메인 분리 vs 1.2 모든 import 동시 로드(토큰 절감 효과 없음)"
  - "Nested CLAUDE.md lazy 로드 vs PreCompact 후 미재주입(파일 재read까지 lost)"
choices_count: 4  # managed / user / project / local
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  HTML 주석 strip 동작 명시: <!-- ... --> 코드블록 외부는 컨텍스트 주입 전 제거.
---

# R02-PI-A3: CLAUDE.md 계층

## 6-field

**작동 원리**
Load order (concat, override 아님): managed policy → user(`~/.claude/CLAUDE.md`) → project(`./CLAUDE.md` 또는 `./.claude/CLAUDE.md`) → local(`./CLAUDE.local.md`). cwd로부터 부모 디렉터리 walk-up. 서브디렉터리 CLAUDE.md는 **lazy** — Claude가 그 디렉터리 파일을 읽을 때만 주입. `@path/to/file` import 최대 **5 hops**, relative path는 import 파일 기준 해석.

**전제 조건**
- 파일 존재만으로 자동 로드
- `@import` 첫 사용 시 approval dialog
- `claudeMdExcludes` glob으로 제외 가능

**트레이드오프**
- 1.1: 계층 + `@import` + `.claude/rules/*.md` (path-frontmatter)로 도메인별 컨텍스트 분리. 한국주식 디렉터리 KIS API rules, 미국주식 디렉터리 Alpaca rules 자동 주입.
- 1.2: **import 도 launch 시 전부 로드** → 토큰 절감 효과 없음, 단순 organizational tool. 200 lines 초과 시 adherence 저하 공식 경고. **PreCompact 후 nested CLAUDE.md는 미재주입** — 해당 디렉터리 파일 재read까지 lost.

**한계**
- 토큰 측정 도구가 `/context` 외에 직접 노출 없음 → InstructionsLoaded hook + wc -c 추정 ([추측])
- **HTML 주석 `<!-- ... -->`은 컨텍스트 주입 전 strip** (공식 문서 명시)
- `claudeMd` setting (managed only)으로 settings.json에 inline 가능, user/project는 무시
- `--add-dir` 디렉터리의 CLAUDE.md는 기본 미로드 (`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` 필요)

**반증/실패**
"Two rules contradict each other → Claude may pick one arbitrarily" — 계층 충돌 시 deterministic 우선순위 없음.

**로컬 실행 태그**
[LOCAL-OK]

## PRD 함의

- 200 lines 초과 CLAUDE.md는 adherence 저하 → 도메인별 작은 nested CLAUDE.md + `@import`로 분할 권장.
- PreCompact 후 nested CLAUDE.md lost → 자동매매 critical rule은 main CLAUDE.md 또는 system prompt 주입.
- 계층 충돌 시 비결정성 → 충돌 회피가 PRD 설계 책임.

## Sources

- https://code.claude.com/docs/en/memory
- https://code.claude.com/docs/en/context-window
