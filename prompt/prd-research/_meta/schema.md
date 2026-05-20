# Metadata Schema

본 저장소의 모든 `.md` 파일은 아래 frontmatter 스키마를 따른다. YAML frontmatter는 파일 최상단에 위치한다.

## 공통 frontmatter 필드

```yaml
---
id: <파일 식별자, 파일명에서 .md 제외>           # 예: R01-WA-A1-pipeline-unit
round: <정수, 조사 차수>                          # 예: 1
teammate: <약어, INDEX.md teammate 표 참조>       # 예: WA, SE, OA, SS, X(crosscut)
axis_id: <round 내부 축 ID>                       # 예: A1, A2, ... / X(crosscut에만)
axis_name: <한국어 축 이름>                       # 예: 파이프라인 기본 단위
canonical_axis: <_meta/axes-taxonomy.md의 canonical 매핑>
                                                    # 예: orchestration, data-persistence-sot
kind: <파일 종류>                                  # raw | digest | crosscut | meta
created_at: <YYYY-MM-DD>                          # 예: 2026-05-17
source_question: |
  <원본 질문 또는 조사 지시 요약. raw에는 teammate에게 던진 prompt의 핵심을,
   digest에는 추출 기준을, crosscut에는 인벤토리 목적을 적는다.>
sources:                                          # 외부 참조·인용
  - <URL 또는 파일 경로>
linked:                                           # 관련 파일 cross-reference
  - <id>
status: <상태>                                    # draft | final | superseded
confidence: <전체 확신도>                          # high | medium | low | mixed
unresolved:                                       # 본 파일이 명시한 미확인 항목 (ID 리스트)
  - <ID, R01-X-unverified-facts.md의 항목 번호>
saas_flag: <true|false>                           # anchor ② 위반 가능성 있는 도구를 다루는가
notes: <자유 메모, 짧게>
---
```

## raw 파일 전용 보조 필드

```yaml
raw_full: true                # 원본 verbatim 보존 표시
agent_id: <에이전트 식별자>   # subagent 호출 결과의 internal ID (재추적용)
agent_duration_ms: <정수>     # 호출 소요 시간
```

## digest 파일 전용 보조 필드

```yaml
extracted_from: <원본 raw 파일 id>   # 예: R01-WA-full
extracts_sections:                    # raw 내부 어느 절을 추출했는가
  - "Branch A §1-A.1"
  - "Branch B §2-B.1"
tradeoffs:                            # 명시적 트레이드오프 태그
  - "재현성 vs 컨텍스트 연속성"
choices_count: <정수>                 # 본 파일이 제시한 선택지 수
```

## crosscut 파일 전용 보조 필드

```yaml
covers_teammates:               # 어느 teammate 산출물을 정리했는가
  - WA
  - SE
  - OA
  - SS
inventory_type: <분류>          # saas-flag | unverified-fact | parking-lot
                                # user-input-needed | anchor-check
item_count: <정수>              # 인벤토리 항목 수
```

## 본문 작성 원칙

- 한국어. 기술 용어는 영어 유지.
- 단정 표현 금지. "(추측)", "(확인 필요)", "(출처)" 표기 일관.
- 결론 단정 금지. 선택지·근거·트레이드오프 함께 제시.
- 외부 출처는 본문 끝 `## Sources` 절에 마크다운 링크로.
- 다른 파일 참조는 `[[id]]` 또는 상대경로 명시.
- raw 파일은 원본 verbatim 보존. 편집 금지(오탈자 포함). 메타데이터만 frontmatter로 추가.

## 변경 시 규칙

스키마 변경은 본 파일을 수정하고 INDEX.md의 변경 이력에 등재.
기존 파일이 새 스키마와 불일치하면 마이그레이션 노트를 본 파일 하단에 기록.

## 변경 이력

- 2026-05-17: 초기 정의 (round-01 적재용).
