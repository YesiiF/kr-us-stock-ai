---
id: R02-LM-A5-structured-output
round: 2
teammate: LM
axis_id: A5
axis_name: Structured output 안정성 (XGrammar / Instructor / BAML / Pydantic)
canonical_axis: structured-output
kind: digest
created_at: 2026-05-17
source_question: |
  JSON mode·schema strict·constrained decoding 안정성 비교. schema drift·의미 환각.
  파킹로트 T7 (structured output 안정성).
sources:
  - https://techsy.io/en/blog/best-llm-structured-output-libraries
  - https://mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output
linked:
  - R02-LM-full
  - R02-LM-A4-tool-calling-paradigms
  - R02-AT-A6-determinism
extracted_from: R02-LM-full
extracts_sections: ["§E Structured Output 안정성"]
tradeoffs:
  - "OpenAI strict 100% schema 보장 vs 의미 환각 schema 외부"
  - "XGrammar <40μs/token vs Outlines 복잡 schema 40초~10분 컴파일"
choices_count: 5  # JSON mode / strict / Outlines / Instructor / BAML / XGrammar
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  파킹로트 T7 verified: BAML이 production graceful retry로 95%+ 신뢰도 보고.
  schema drift: 4K+ tokens 출력에서 wrong nesting 시도 → 올바른 구조의 무의미 내용 가능.
---

# R02-LM-A5: Structured Output 안정성

## 비교

| 라이브러리 | 방식 | 성능 | 로컬 |
|---|---|---|---|
| **JSON mode** (best-effort) | 학습 기반 | 100% 보장 아님 | [LOCAL-BLOCKED] (API) |
| **JSON schema strict** (OpenAI) | constrained decoding (logits mask) | 물리적 보장 | [LOCAL-BLOCKED] |
| **Outlines** | FSM 기반 | JSONSchemaBench 최저 compliance, 복잡 schema 40초~10분 컴파일 | [LOCAL-OK] |
| **Instructor** | SDK wrapper + Pydantic + retry | retry 의존 | [LOCAL-OK] |
| **BAML** | schema-first DSL, cross-language | production graceful retry 95%+ 신뢰 | [LOCAL-OK] |
| **XGrammar** | vLLM/SGLang/TRT-LLM default | **<40μs/token**, Outlines 컴파일 문제 해소 | [LOCAL-OK] |

## 6-field

**작동 원리**:
- JSON mode: 학습 기반 best-effort
- strict mode: constrained decoding으로 logits mask, schema 위반 물리적 불가
- XGrammar: vLLM/SGLang default, <40μs/token

**전제 조건**: 로컬 strict = vLLM/llama.cpp + grammar 엔진. Cloud strict = OpenAI/Gemini API only (Anthropic은 2026-05 기준 strict 키워드 없이 tool_use schema 준수가 표준).

**트레이드오프**:
- Cloud-First: OpenAI strict schema 100% 보장하나 의미 환각 별도. Anthropic은 strict 모드 없지만 tool_use 안정성으로 보완.
- Local-LLM-Friendly: XGrammar + Qwen3 32B 조합이 cloud strict와 유사한 보장.

**한계 — schema drift**:
- 긴 출력(4K+ tokens)에서 모델이 schema 깊이를 잊고 wrong nesting → grammar가 추가 token만 mask하므로 **'올바른 구조의 무의미 내용'** 출력 가능
- Pydantic validation은 type 강제하나 값의 의미 검증 불가 (ticker가 valid string이나 KOSPI 종목코드 6자리 위반 가능)

**반증/실패**: Outlines jsonschemabench compliance 최저. BAML production graceful retry로 95%+ 신뢰 보고.

**로컬 실행 태그**:
- JSON mode (OpenAI/Anthropic API): **[LOCAL-BLOCKED]**
- Outlines / Instructor / BAML wrapper: **[LOCAL-OK]** (로컬 모델 결합 시)
- XGrammar in vLLM: **[LOCAL-OK]**

## PRD 함의

- Schema 보장은 **결정성 layer 첫 단계**, 의미 검증은 **별도 코드 layer** (data-quality-checker 패턴, T8과 결합).
- 페이퍼 단계: vLLM + XGrammar + Qwen3 32B.
- 실 자금 단계: Anthropic tool_use + Pydantic 검증 + BAML retry layer.

## Sources

- https://techsy.io/en/blog/best-llm-structured-output-libraries
- https://mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output
