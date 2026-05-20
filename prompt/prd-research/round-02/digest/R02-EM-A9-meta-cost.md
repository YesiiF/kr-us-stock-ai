---
id: R02-EM-A9-meta-cost
round: 2
teammate: EM
axis_id: A9
axis_name: 평가 메타 (Judge 토큰 비용 / 휴먼 라벨링 / 평가 데이터 신선도)
canonical_axis: evaluation-meta-cost
kind: digest
created_at: 2026-05-17
source_question: |
  평가 자체의 비용·시간·환각 위험. LLM-as-judge 토큰 비용 / 휴먼 라벨링 시간 (1인 운영자) /
  평가 데이터 신선도 (regime 변화).
sources:
  - Anthropic / OpenAI pricing
  - Snow et al. "Cheap and Fast — But is it Good?" EMNLP 2008
  - Sheng Provost Ipeirotis "Get Another Label?" KDD 2008
  - Anthropic CAI 라벨링 (Bai 2022)
  - Gama et al., "Concept Drift Adaptation", ACM CSUR 2014
  - Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price?", arXiv 2304.07619
  - AQR "When Strategies Stop Working" 2019
linked:
  - R02-EM-full
  - R02-EM-A3-llm-judge  # judge bias
extracted_from: R02-EM-full
extracts_sections: ["§I 평가의 메타"]
tradeoffs:
  - "평가가 trading 자체보다 비쌀 수 있음"
  - "1인 라벨 = 본인 prior 강화 (semi-synthetic 절충)"
choices_count: 3  # judge 비용 / 휴먼 라벨 / 데이터 신선도
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  G-Eval × 다중 judge × 100k trades = 한 달 수백 USD.
  1인 라벨링 = 본인 bias 상속 → 핵심 100-300 sample만 + LLM-judge 확장 (semi-synthetic) 권장.
  평가셋 신선도: 2022 이전 평가셋 → 2022 인플레 regime 실패.
---

# R02-EM-A9: 평가 메타

## 3 영역

| 영역 | 핵심 한계 | 1인 적합 | 권장 |
|---|---|---|---|
| **LLM-as-Judge 토큰 비용** | Judge call × 평균 토큰 × 단가, multi-judge ×N | 4 | sampling rate로 조절 |
| **휴먼 라벨링 시간** | 1인 운영자에 가장 큰 병목, **본인 라벨 = 본인 prior 강화** | 3 (본질적 한계) | 핵심 100-300 sample + LLM-judge 확장 (semi-synthetic) |
| **평가 데이터 신선도** (Regime 변화) | 평가셋 stale 시 미래 거동 보장 ↓ | 5 | 신규 regime 발생 시 데이터셋 즉시 추가 |

## 6-field

**작동 원리**:
- Judge 비용: call 수 × tokens × 단가. multi-judge일 경우 ×N.
- Gold-set: 사람 라벨링 시간 + 라벨 기준 문서.
- 신선도: 평가 데이터 vintage 추적, 주기적 refresh.

**전제 조건**: 비용 추적 layer, 라벨 기준 문서, regime label.

**트레이드오프**:
- 5.A: 핵심 100-300 sample 사람 + LLM-judge 확장. Gold-set 다양 regime 포함.
- 5.B: 운영 중 disagreement case만 사람 review. 신규 regime 발생 시 즉시 추가.

**한계**:
- 평가가 trading 자체보다 비쌀 수 있음 (G-Eval × multi-judge × 100k trades = 한 달 수백 USD).
- **1인 라벨링 = 본인 bias 상속** → gold-set로 평가한 결과가 본인 prior 강화.
- Regime 정의 자체가 ex-post.
- 2022 이전 평가셋 검증 모델이 2022 인플레 regime 실패 (Lopez-Lira & Tang 2304.07619 사례).

**반증/실패**:
- Sheng/Provost/Ipeirotis 2008: 단일 annotator 한계.
- AQR 2019 "When Strategies Stop Working": regime change 시 strategy 실패 사례 다수.

**로컬 실행 태그**:
- Judge 비용: [LOCAL-PARTIAL] (Ollama로 대체 시 정확도 trade-off)
- 휴먼 라벨링: [LOCAL-OK]
- 데이터 신선도: [LOCAL-OK]

## PRD 함의

- **운영 sampling rate 10%** (Judge 비용 조절).
- **Semi-synthetic gold-set**: 핵심 100-300 사람 라벨 + LLM-judge 확장.
- **평가 데이터 vintage 추적** + 신규 regime 발생 시 즉시 데이터셋 추가.
- 1인 라벨 bias 인식 → 다른 family judge 혼용으로 부분 회피.

## Sources

- Anthropic CAI 라벨링 방법론 (Bai 2022)
- Gama et al. Concept Drift Adaptation 2014
- Lopez-Lira & Tang arXiv 2304.07619
