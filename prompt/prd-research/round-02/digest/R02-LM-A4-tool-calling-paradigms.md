---
id: R02-LM-A4-tool-calling-paradigms
round: 2
teammate: LM
axis_id: A4
axis_name: Tool calling 패러다임 (Anthropic vs OpenAI vs strict JSON) + parallel 실패율
canonical_axis: tool-calling-paradigms
kind: digest
created_at: 2026-05-17
source_question: |
  Anthropic tool_use / OpenAI function calling / Gemini / strict JSON 비교.
  Parallel tool use 실패율, vLLM + XGrammar 로컬 대안. 파킹로트 T2 직접 답변.
sources:
  - https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
  - https://www.anthropic.com/engineering/advanced-tool-use
  - https://github.com/anthropics/claude-code/issues/29181
  - https://www.mindstudio.ai/blog/claude-opus-4-7-vs-gpt-5-5-agentic-workflows
linked:
  - R02-LM-full
  - R02-LM-A5-structured-output
extracted_from: R02-LM-full
extracts_sections: ["§D Tool Calling 패러다임"]
tradeoffs:
  - "Anthropic tool_use BFCL v4 agentic multi-turn 안정성 + 보수적(70% 거부) vs Qwen3 + XGrammar 로컬 cloud 70~80% 수준"
choices_count: 4  # Anthropic / OpenAI / Gemini / Local-grammar
status: final
confidence: medium  # parallel 실패율 비공식 추정 5~15%
unresolved:
  - "BFCL v4 agentic split 모델별 ranking"
saas_flag: true
notes: |
  파킹로트 T2 verified: Claude parallel tool use 실패율 비공식 5~15% (GitHub #29181).
  OpenAI strict mode: schema 100% 보장하나 의미 환각 별도.
---

# R02-LM-A4: Tool Calling 패러다임

## 비교

| 방식 | 보장 수준 | parallel | 로컬 가능 |
|---|---|---|---|
| **Anthropic tool_use** | schema 권장 (strict 키워드 없음) | yes (multi-tool parallel emit) | [LOCAL-BLOCKED] |
| **OpenAI function calling / strict** | strict=true → **JSON schema 100% 보장** | yes | [LOCAL-BLOCKED] |
| **Gemini function calling** | schema 보장 옵션 | yes | [LOCAL-BLOCKED] |
| **vLLM + XGrammar + Qwen3** | constrained decoding으로 logits mask 보장 | yes | **[LOCAL-OK]** |
| **llama.cpp + GBNF grammar** | grammar 보장 | yes | **[LOCAL-OK]** |

## Parallel tool use 실패율 (파킹로트 T2)

- GitHub Issue #29181 (Opus 4.7): "3 parallel Task call 의도, 실제 1개만 emit, 나머지 2개 hallucinate" 사례. **빈도 비공식 추정 5~15%**.
- OpenAI strict mode: schema 위반 0%이지만 **의미상 잘못된 인자(예: ticker "KOSPI" 대신 "Korea Index")는 막을 수 없음** — 환각은 schema 외부에서 발생.

## 6-field

**작동 원리**:
- Anthropic tool_use: messages 안 `tool_use` block + `tool_result` block. schema 따라 multi-tool parallel emit.
- OpenAI tools: `tools` array + `tool_calls` response. strict=true 시 JSON schema 보장.
- 로컬 strict: vLLM/llama.cpp + outlines/XGrammar.

**전제 조건**: 각 SDK + schema 정의. 로컬은 grammar 엔진.

**트레이드오프**:
- Cloud-First: Anthropic tool_use는 BFCL v4 agentic multi-turn 우수, 보수적(불확실시 70% 거부).
- Local-LLM-Friendly: vLLM + XGrammar + Qwen3 32B로 cloud 70~80% 수준.

**한계**: 
- Claude parallel tool 실패율 5~15% (비공식)
- OpenAI strict는 schema 보장하나 의미 환각 schema 외부 발생

**반증/실패**: Anthropic이 programmatic tool calling 신규 도입 — 기존 round-trip의 latency·실패율 자기인정.

**로컬 실행 태그**:
- Anthropic / OpenAI / Gemini API tool use: **[LOCAL-BLOCKED]**
- vLLM + XGrammar + Qwen3: **[LOCAL-OK]**
- llama.cpp + GBNF: **[LOCAL-OK]**

## PRD 함의

- Schema 보장 + 의미 검증 layer는 별도 (T8 표 환각과 결합).
- 페이퍼 단계: vLLM + XGrammar + Qwen3 로컬 schema 보장.
- 실 자금 단계: Anthropic tool_use + Pydantic 검증 + parallel 실패 5~15% 시 retry.

## Sources

- https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
- https://www.anthropic.com/engineering/advanced-tool-use
- https://github.com/anthropics/claude-code/issues/29181
