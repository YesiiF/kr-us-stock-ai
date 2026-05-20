---
id: R01-SS-A1-token-efficiency
round: 1
teammate: SS
axis_id: A1
axis_name: 토큰 소비 효율 + 모델 라우팅
canonical_axis: cost-tokens
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§1.1", "§2.1", "§3"]
created_at: 2026-05-17
status: low  # 수치는 추측 + 한도·단가는 미확인
confidence: low
source_question: |
  일별 워크플로우 토큰 소비 견적, Claude Code Max 한도 대비 여유, 토큰 절약 전략 5가지,
  3-tier 모델 라우팅(Haiku/Sonnet/Opus), 프롬프트 캐싱.
sources:
  - Anthropic 공식 가격·한도 페이지 (사용자 fill-in 권장)
linked:
  - R01-SS-full
  - R01-X-unverified-facts
  - R01-WA-A6-multi-teammate
choices_count: 5  # 절약 전략 5
tradeoffs:
  - "Opus 품질 vs Haiku 비용"
  - "캐시 hit vs 컨텍스트 가변성"
  - "동시 sub-agent N개 = 비용 N배"
saas_flag: false
notes: |
  한도·단가가 (확인 필요) 상태이므로 Branch A 비용성 결론은 fill-in 전 채택 금지.
  첫 2주는 API 직접 호출로 토큰 측정 권장.
---

# 토큰 소비 효율 + 모델 라우팅 (SS × A1)

## Branch A 일일 사이클 견적 (추측)

| 단계 | 시간대(KST) | 입력 토큰 | 출력 토큰 |
|---|---|---|---|
| 새벽 미국 마감 정리 | 06:00~07:00 | 80k~150k | 8k~15k |
| 한국 개장 전 스캐닝 | 08:30~09:00 | 60k~120k | 8k~12k |
| 한국 장중 모니터 | 09:00~15:30 | 30k~60k × 3~4회 | 3k~5k × 회 |
| 한국 마감 정리 | 15:30~17:00 | 60k~100k | 10k~15k |
| 미국 개장 전 (저녁) | 21:00~22:30 | 100k~180k | 12k~20k |
| 미국 장중 모니터 | 22:30~05:00 | 20k~40k × 2~3회 | 2k~4k × 회 |
| 주간 리뷰 (토 오전) | - | 200k~400k | 30k~50k |

**일일 합산 추측**: 입력 500k~1.2M / 출력 60k~120k. 주간 5~8M 입력.

## Branch B 일일 견적 (추측)

- 입력 200k~500k / 출력 30k~70k (Branch A의 40~50%).
- Python·워크플로우 엔진이 raw·집계·룰 처리, Claude는 판단 순간만.
- "Python 90% + Claude 10%"면 Max 5× 가능 (추측).

## Claude Code Max 한도 (2026-05 — 확인 필요)

(아래는 2025년 중반 기준 패턴, 이후 변경 가능)

| 플랜 | 월 가격 | 본 도메인 적합도 |
|---|---|---|
| Pro | ~$20 | 부족 (추측) |
| Max 5× | ~$100 | Sonnet 위주 운용이면 가능 (추측) |
| Max 20× | ~$200 | Opus 비중 큰 운용 적합. 그래도 빠듯 가능 (추측) |

- **Weekly Opus 한도**: Max 20×에서 24~40시간 알려짐 (확인 필요)
- 본 도메인은 Opus 비중 高 (전략·thesis·리뷰) → Max 20×도 빠듯할 가능성.

## API 직접 호출 가격 추측 (2025 후반 기준)

| 모델 | 입력 $/Mtok | 출력 $/Mtok |
|---|---|---|
| Opus 4.x | 15 | 75 |
| Sonnet 4.x | 3 | 15 |
| Haiku 4.x | 0.80~1 | 4~5 |

- Prompt caching: write 1.25×, read 0.1× (대략)
- **2026-05 정확 단가는 확인 필요**

### 도메인 월 비용 추정 (API 직접, 추측)
- Branch A 풀가동: 일일 입력 1M, 출력 100k. Sonnet 위주 + Opus 20% → 월 $210~$450.
- Branch B: 일일 입력 300k, 출력 50k → 월 $80~$180.

## 토큰 절약 전략 5가지 (핵심)

### 1. P1 사전 정제 (Python-first preprocessing) ★★★
- 시세 raw JSON·뉴스 본문·EDGAR 파일을 Python에서 1차 추출·요약 (룰·정규식·소형 임베딩)
- Claude에는 핵심 필드 + 요약만
- **80% 토큰 절감 가능** (추측)
- 부모 프로젝트 절대 기준 P1과 정합

### 2. 3-tier 모델 라우팅
- **Haiku 4.x**: 단순 분류·라벨링·헤드라인 클러스터링·룰 적용
- **Sonnet 4.x**: 일상 분석·스크리닝 해설·일일 요약
- **Opus 4.7**: thesis 합성·전략 리뷰·postmortem·strategy-reviewer
- **단, Claude Code 내 모델 분기는 sub-agent 단위만** → sub-agent 설계 = 비용 설계

### 3. 프롬프트 캐싱 (cache_control)
- 매일 변하지 않는 부분(투자 원칙·CLAUDE.md·종목 메타·skill 메타)에 breakpoint
- 5분 또는 1시간 TTL
- 일일 5회+ 동일 컨텍스트 재사용 시 입력 비용 90% 절감

### 4. 컨텍스트 윈도우 분할
- 한 sub-agent당 단일 책임
- main agent는 오케스트레이션·짧은 결정만
- 무거운 처리는 sub-agent 위임 + 압축 결과만 회수

### 5. "질문 없을 때 호출 금지"
- 장중 monitor는 hook + 룰 트리거(가격 break·거래량 spike)에서만 Claude 깨움
- Hook → Python 평가 → 조건 만족 시에만 Claude

## Branch B 토큰 라우팅 추가 옵션

- 워크플로우 엔진(Prefect/Dagster) task 단위로 다른 LLM API 병행 (헤드라인 분류=Haiku 또는 로컬 `llama.cpp`, 최종 합성=Opus).
- 외부 엔진이 동일 컨텍스트로 반복 호출 시 cache_control 활용도 더 높음.

## PRD 작성 시 결정 포인트

- 본 견적의 (추측)·(확인 필요) 부분은 PRD 진입 전 검증 (unverified-facts #1·#2)
- 3-tier 모델 라우팅을 §12 비용·토큰의 하드 요구로
- P1 사전 정제 의무화 — raw 데이터를 Claude에 직접 주입 금지
- 첫 2주 API 직접 호출 측정 정책 → 정액 vs 종량 결정
- sub-agent 단위 모델 분기 설계 (R01-WA-A6과 결합)
