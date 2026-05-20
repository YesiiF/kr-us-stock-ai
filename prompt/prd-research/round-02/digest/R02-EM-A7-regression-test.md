---
id: R02-EM-A7-regression-test
round: 2
teammate: EM
axis_id: A7
axis_name: 시스템 회귀 테스트 (Unit / Integration / Scenario replay / Reproducibility / Property (Hypothesis) / Mutation / Schema rate)
canonical_axis: system-regression-test
kind: digest
created_at: 2026-05-17
source_question: |
  Unit (pytest) / Integration / Scenario replay (2008·2020·2022) / Reproducibility (seed·cache) /
  Property-based (Claessen-Hughes 2000, hypothesis) / Mutation (mutmut) / Schema validation rate.
  1차 파킹 로트 M3 직접 답.
sources:
  - pytest docs
  - LangGraph / CrewAI testing
  - QuantConnect / Zipline historical replay
  - Claessen & Hughes "QuickCheck" ICFP 2000
  - HypothesisWorks/hypothesis (Python)
  - Jia & Harman "Mutation Testing" IEEE TSE 2011 / mutmut
  - Anthropic tool-use docs / Pydantic V2 / Outlines
linked:
  - R02-EM-full
  - R02-LM-A5-structured-output
extracted_from: R02-EM-full
extracts_sections: ["§G 시스템 안정성·회귀 테스트"]
tradeoffs:
  - "Schema validation rate가 drift 탐지의 가장 단순·강력한 신호"
  - "Property-based test = ANCHOR 보호 정량 도구 (적용도 5/5)"
choices_count: 7  # unit / integration / scenario / reproducibility / property / mutation / schema rate
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  파킹로트 M3 verified: 7 영역 권장 스택.
  Property-based test가 절대 ANCHORS 위반 자동 catch — 본 시스템 핵심.
  Schema validation rate = continuous metric, drift 탐지의 가장 단순·강력한 신호.
---

# R02-EM-A7: 시스템 회귀 테스트

## 7 영역

| 영역 | 도구 | 1인 적합 |
|---|---|---|
| **Unit Test** | pytest + LLM mock fixture | 5 |
| **Integration Test** | sub-agent chain end-to-end | 4 |
| **Scenario Test** (replay) | 2008.10 / 2020.03 / 2022.01 stress 기간 데이터 | 5 |
| **Reproducibility Test** | seed + LLM cache (GPTCache/Langfuse cache) | 5 |
| **Property-based Test** | Hypothesis library, "포지션 합 ≤ 100%" 불변식 | **5** (ANCHOR 보호) |
| Mutation Test | mutmut / cosmic-ray | 2 (overhead) |
| **Schema validation rate** | Pydantic·Outlines·Anthropic tool_use | **5** (continuous metric) |

## 6-field

**작동 원리**:
- Unit: sub-agent input·output spec mocking.
- Integration: End-to-end chain + fixed scenario data.
- Scenario replay: historical tick·news·corporate action 그대로 흘려보냄.
- Reproducibility: same input + fixed seed + LLM cache = same output.
- Property: 입력 분포 정의 → hypothesis random sample → 불변식 검증.
- Mutation: 코드/prompt 의도적 변형 주입 → 기존 테스트 잡는가? (kill rate).
- Schema rate: LLM 출력 JSON/Pydantic 통과율 시간축 추적.

**전제 조건**: 각 sub-agent schema 명확. Reproducible scenario data. Property 정의 (ANCHOR 수학적 표현).

**트레이드오프**:
- 5.A: PR마다 회귀, 출시 게이트.
- 5.B: smoke test 매일, drift 탐지 — schema rate가 핵심.

**한계**:
- LLM stochastic 출력 → unit test strict assert 어려움 (property 검증 우회).
- Mock data idealized → 실제 분포 mismatch.
- LLM temperature=0이어도 100% deterministic 아님 (Anthropic 명시).
- 동일 prompt 다른 출력 → false fail.
- Replay에 사람·뉴스 reactivity 없음.
- GFC replay 통과 strat이 2020 COVID 다른 양상 실패.
- Property 정의 비용.
- Mutation kill rate 90%여도 의미적 mutation 부족이면 false confidence.
- Schema 통과해도 의미는 틀릴 수 있음 (예: NaN 값).

**반증/실패**: 동일 input·다른 출력으로 flaky test. Schema OK + NaN → 다운스트림 폭주.

**로컬 실행 태그**: 모두 [LOCAL-OK]. Reproducibility는 Ollama가 더 강함.

## PRD 함의 (M3 파킹로트 답변)

- **Property-based test = ANCHOR 보호 정량 도구**. "포지션 합 ≤ 100%", "leverage ≤ 1.0x" 등 hypothesis.
- **Schema validation rate ≥99% (4주 rolling)** = L0→L1 게이트 + 운영 중 drift 탐지.
- Scenario replay 분기 회귀 (2008·2020·2022 stress 기간).
- Mutation test는 overhead 대비 효과 한정 — 선택적.
- LLM mock fixture 너무 idealized 회피, real LLM cache로 reproducibility.

## Sources

- pytest docs
- HypothesisWorks/hypothesis (Python)
- Claessen & Hughes "QuickCheck" ICFP 2000
- Anthropic tool-use docs
