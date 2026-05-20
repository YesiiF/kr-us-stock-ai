---
id: R03-SH-A2-skill-frontmatter
round: 3
teammate: SH
axis_id: A2
axis_name: SKILL.md frontmatter 디자인 (paths / disable-model-invocation / description)
canonical_axis: skill-system
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§Concrete SKILL.md frontmatter samples (G01, G06, S09, S13)"]
tradeoffs:
  - "Description 길이 (recall) vs 정밀도 (precision)"
  - "paths: scoping vs auto-invoke 가능 범위"
  - "disable-model-invocation: true (안전) vs 자동화 불가"
choices_count: 0  # 가이드라인
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  SKILL.md frontmatter 의 paths / disable-model-invocation / description 을
  어떻게 설계해야 listing budget + trigger precision 모두 만족하나.
sources: []
linked: [R03-SH-full, R03-SH-A3-listing-budget, R02-PI-A5-skill-system]
saas_flag: false
notes: |
  본 axis 가 PRD §7 skill 표준화의 직접 입력. 모든 자식 skill 이 따라야 할 템플릿.
---

# SH A2 — SKILL.md Frontmatter Design

## 표준 frontmatter 필드 (R02-PI-A5)

```yaml
---
name: <kebab-case>
description: <단일 paragraph, max 1,536 chars, trigger phrases 포함>
disable-model-invocation: <bool>      # true = explicit only
paths:                                 # listing budget 관리
  - "<glob>"
allowed-tools:                         # 좁히기 권장
  - Read
  - Bash(python3 .claude/skills/<name>/scripts/*.py *)
---
```

## description 작성 규칙

- **Trigger phrases inline**: "Trigger phrases - 'update SOT', 'write state', ..."
- **Domain vocabulary**: KR specific = 한국어 + 영어 혼용 ("KOSPI 6자리 종목코드", "VI 발동")
- **Output contract** 한 줄 명시
- **Composition hint** ("Required for absolute-criterion 2 (single SOT + only orchestrator writes)")
- **char count target**: General 350 / Specific 220

### General example (G01 sot-writer)
```
Atomic single-file SOT writer. Use whenever the agent needs to update shared
state (state.yaml / state.json / state.jsonl) — open positions, watchlist
mutations, decision logs, signal records. Acquires .lock file, validates against
schema, performs atomic os.rename, releases lock. Trigger phrases - "update SOT",
"write state", "record decision to state", "atomic state update", "save position".
Returns absolute path to updated SOT and a diff summary. Required for
absolute-criterion 2 (single SOT + only orchestrator writes). Path-scoped to
state.yaml / state.json files.
```

### Specific example (S09 kr-order-router)
```
KIS 증권 OpenAPI를 통한 KOSPI / KOSDAQ 주문 라우터. 입력 정상화, VI 발동
종목 차단, 휴장일·시간외 단일가·시간외 종가 시간대 검증, 일일 매매대금 한도와
신용·대주 잔량 사전 검사 후 신규 주문 / 정정 / 취소를 발행. 절대 자동 호출
금지 — 사용자가 `/place-kr-order` 슬래시 커맨드 또는 명시적 `kr-order-router`
호출로만 발동. 호출 직전 반드시 `kr-risk-gate` skill 통과 필요.
```

## `paths:` scoping

| Skill 종류 | paths: 예 |
|---|---|
| Generic SOT operator | `**/state.yaml`, `**/state.json` |
| KR 도메인 | `kr/**` |
| US 도메인 | `us/**` |
| Cross-market | both `kr/**`, `us/**` |
| 디렉토리 출력 | `journal/kr/**`, `outputs/**` |
| 작업 디렉토리 무관 | (없음 — listing 항상 visible) |

→ 본 PRD scope 에서 listing budget 관리 핵심 — 모든 specific skill 이 `paths:`
scoping 의무.

## `disable-model-invocation: true` 적용

**필수 적용 대상**:
- 모든 `*-order-router` (KR, US)
- 모든 broker 자금 이체 skill
- 손절선 변경 skill

**선택 적용**:
- `markdown-translator-prep` (G12) — explicit `/translate` only

**호출 메커니즘**:
- `/place-kr-order` 슬래시 command 호출 → command 가 skill 우회 발동
- 또는 사용자 명시적 "kr-order-router skill 사용" 발화

## allowed-tools 좁히기

```yaml
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/sot-writer/scripts/atomic_write.py *)
```

- `Bash` 전체 → 보안 위험 → 특정 스크립트만 허용 (R02-PI-A5: allowed-tools workspace trust)
- `Write` 권한 → SOT writer 만 (다른 skill 은 read-only)
- `WebFetch` / `WebSearch` → 시세 fetch 는 [LOCAL-BLOCKED] → 로컬 라이브러리 우선

## Body 작성 원칙

- Body ≤ 2K tokens (5K cap 의 40% — PreCompact truncate 안전 margin)
- 본문 = "When to use" + "Contract" + "Invocation" + "Composition"
- 헤비 로직은 `references/*.md` 별도 (lazy load)
- Python 스크립트는 `scripts/*.py` (Bash 호출, 컨텍스트 미포함)

## Plugin skill 한계 (R02-PI-A5)

> Plugin skill 은 `hooks`/`mcpServers`/`permissionMode` ignored (security).

→ 본 PRD scope 는 in-project `.claude/skills/` 만 사용 권장 (plugin 미배포).
