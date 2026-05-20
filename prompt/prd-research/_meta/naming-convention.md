# 파일명 규칙

본 저장소의 모든 파일은 아래 명명 규칙을 따른다. 새 차수를 추가하거나 새 teammate를 도입할 때 본 규칙 우선.

## 기본 패턴

```
R{round:02}-{teammate}-{axis_id}-{slug}.md
```

- `round`: 2자리 0패딩 정수. 예: `01`, `02`
- `teammate`: INDEX.md teammate 표의 약어. 예: `WA`, `SE`, `OA`, `SS`, `X`(crosscut)
- `axis_id`: 해당 round 내부 축 ID. 예: `A1`, `A2`, ... / crosscut은 단일 `X` 또는 생략
- `slug`: kebab-case 짧은 식별자. 예: `pipeline-unit`, `safety-gates`

## 예시

| 종류 | 예시 |
|---|---|
| raw (teammate 원본) | `R01-WA-full.md` |
| digest (teammate × axis) | `R01-WA-A1-pipeline-unit.md` |
| digest (다른 teammate) | `R01-SE-A2-alternative-tools.md` |
| crosscut (cross-teammate) | `R01-X-saas-flag-inventory.md` |
| round 메타 | `_round-meta.yaml` |

## 명명 충돌 회피

- 동일 axis_id가 다른 의미를 가질 수 없음. 같은 round 안에서는 (teammate, axis_id) → (axis_name) 매핑 일관.
- 차수 간 axis_id는 다를 수 있으나 canonical_axis는 cross-round 비교 가능해야 함(see `axes-taxonomy.md`).

## raw vs digest 키 일관성

각 digest 파일의 frontmatter `extracted_from` 필드는 raw 파일의 `id`를 정확히 가리켜야 한다.
- raw id 예: `R01-WA-full`
- digest의 `extracted_from: R01-WA-full`

## crosscut 명명

```
R{round:02}-X-{inventory-slug}.md
```

slug 권장 어휘:
- `saas-flag-inventory`
- `unverified-facts`
- `assumptions-needed`
- `parking-lot-merged`
- `anchor-check`
- `cross-teammate-consensus` (사실 정리, 단정 아님)
- `cross-teammate-conflicts` (사실 정리, 단정 아님)

## 폴더 vs 파일

새 종류가 늘어나면 파일이 아닌 폴더를 도입한다. 예:
- `round-NN/scenario-cards/R01-SE-card-01-daily-report.md`
- `round-NN/cross-round/canonical-axis-X.md`

단, 폴더 신설은 `INDEX.md`에 사전 등재 후.

## 변경 이력

- 2026-05-17: 초기 정의.
