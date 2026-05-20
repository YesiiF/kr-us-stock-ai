---
id: R03-SH-A3-listing-budget
round: 3
teammate: SH
axis_id: A3
axis_name: Skill listing budget 관리 (1% / paths: scoping / description cap)
canonical_axis: skill-listing-budget
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§Skill body design under the 5K/skill cap", "§Token efficiency (general vs specific) — quantified"]
tradeoffs:
  - "Listing 광범위 (모든 skill 보임) vs paths: 좁힘 (rare-invoke drop 방지)"
  - "Cache hit (LM-A7 5-min TTL) vs Body 크기"
choices_count: 0  # 정량 분석
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Listing budget 1% (~2K tokens at 200K context) 가 어떻게 정량적으로 일하는가.
  20-24 skill 운영 시 paths: scoping 없으면 어떤 skill 이 drop 되나.
sources: []
linked: [R03-SH-full, R03-SH-A2-skill-frontmatter, R02-PI-A5-skill-system, R02-LM-A7-prompt-caching, R02-PI-A7-context-compaction]
saas_flag: false
notes: |
  R02-PI-A5 PRD 함의 직접 입력. `/doctor` 미문서화 (R02-PI-A5 unverified) →
  자체 lint `validate_skill_listing.py` 권장.
---

# SH A3 — Skill Listing Budget

## 핵심 수치 (R02-PI-A5)

| Budget | 값 | 비고 |
|---|---|---|
| Listing budget | **1% of context** | 200K context = 2,000 tokens / 1M = 10,000 tokens |
| Description + when_to_use | **1,536 char cap** per skill | 초과 시 cut short |
| Body | **5K tokens per skill**, **25K total** | post-compaction truncate (R02-PI-A7) |
| Drop policy | **rare-invoke skills first** | 보존되지 않음 |

## 정량 분석 (200K context)

### General 20 skills

- Listing budget = 2,000 tokens
- Avg general description ≈ 350 chars (≈ 88 tokens at 4 chars/token)
- 20 × 88 = **1,760 tokens** → 안전 margin 12%

### Specific 24 skills

- Avg specific description ≈ 220 chars (≈ 55 tokens)
- 24 × 55 = **1,320 tokens** → 안전 margin 34%

### Without `paths:` scoping

- 20 general × 350 chars = 7,000 chars → 일부 drop
- 24 specific × 220 chars = 5,300 chars → 일부 drop
- → **`paths:` scoping 의무**

### With strict `paths:` (KR/US 분리)

| Working directory | Visible skills | Budget 사용 |
|---|---|---|
| `kr/` 작업 중 | L2 인프라 9개 + L3 KR 12개 = ~21 | ~1,200 tokens |
| `us/` 작업 중 | L2 인프라 9개 + L3 US 12개 = ~21 | ~1,200 tokens |
| `journal/` | L2 + journal-committer + EOD journals | ~700 tokens |
| Cross-market | L2 + cross skills | ~900 tokens |

→ paths: scoping 으로 항상 안전 margin 30%+ 확보.

## Body 크기 (5K cap + 25K total) 운영

| Type | Avg body | Cap | 안전 margin |
|---|---|---|---|
| General | 3.5K | 5K | 30% |
| Specific | 1.8K | 5K | 64% |
| 합계 (L2+L3 동시 invoke 3 skills) | ~5-10K | 25K total | 60-80% |

→ Specific 가 PreCompact (R02-PI-A7) truncate 안전성 ↑.

## Prompt cache 히트 (R02-LM-A7)

| 시나리오 | Cache hit ratio |
|---|---|
| Single workflow + intra-session (5 min TTL) | High (specific 유리) |
| Multi-workflow + cross-session | High (general 유리, stable body) |
| 1-hour TTL (2.0× write cost) | break-even ≥ 30 hits |

본 PRD scope (single stock workflow) → **specific 가 일일 cache hit 우위**.

## Listing budget 자체 모니터링

R02-PI-A5: `/doctor` 명령 — listing budget 진단 (정확한 spec 미문서화).

**권장**: 자체 lint `validate_skill_listing.py` 작성:
```python
def estimate_listing_budget(skills_dir, context_size=200_000):
    budget = context_size * 0.01
    total = 0
    for skill in glob(f"{skills_dir}/*/SKILL.md"):
        fm = parse_frontmatter(skill)
        desc_tokens = len(fm["description"]) // 4  # 4 chars/token
        if not fm.get("paths"):
            total += desc_tokens  # 항상 listing 에 포함
    overflow = total - budget
    if overflow > 0:
        print(f"Top {N} 'rare-invoke' skills will be dropped — see /doctor")
```

→ build 시 자동 검증 + CI 게이트 (round-04 후보).

## PRD §7 권장

- 모든 skill 에 `paths:` 필드 필수 (workflow-generator skill enforce W7/W8 확장).
- General L2 인프라 skill 은 `paths:` 없거나 매우 광범위.
- L3 도메인 skill 은 `kr/**` 또는 `us/**` 좁게.
- Description 350 char (general) / 220 char (specific) 한도 권장.
- Body 2K tokens (5K cap 의 40%) PreCompact 안전 margin.
- `disable-model-invocation: true` 비가역 부작용 skill (order router) 의무.
- 자체 lint 도입 + workflow-generator skill W9 확장 (listing budget 검증).
