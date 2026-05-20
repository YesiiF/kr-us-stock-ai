---
id: R02-EM-A2-eval-frameworks
round: 2
teammate: EM
axis_id: A2
axis_name: LLM 출력 평가 프레임워크 (DeepEval / Promptfoo / Ragas / Giskard / OpenAI Evals / Langfuse)
canonical_axis: llm-eval-frameworks
kind: digest
created_at: 2026-05-17
source_question: |
  DeepEval / Promptfoo / Ragas / Giskard / OpenAI Evals / LangSmith vs Langfuse self-host 비교.
sources:
  - confident-ai/deepeval (Apache 2.0)
  - promptfoo/promptfoo (MIT)
  - explodinggradients/ragas (Apache 2.0)
  - Giskard-AI/giskard
  - openai/evals
  - langfuse/langfuse (MIT)
linked:
  - R02-EM-full
  - R02-AR-A6-observability  # Langfuse trace + eval 통합
extracted_from: R02-EM-full
extracts_sections: ["§B LLM 출력 평가 프레임워크"]
tradeoffs:
  - "Promptfoo (가볍, fast iteration) vs DeepEval (pytest 통합, 회귀)"
  - "Langfuse self-host (MIT) vs LangSmith (cloud lock-in)"
choices_count: 7  # 6 도구 + 권장 스택
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  권장 스택: Promptfoo(PR 단위) + DeepEval(pytest 회귀) + Langfuse(운영 trace).
  LangSmith = cloud lock-in → [LOCAL-BLOCKED]. Langfuse만 self-host 가능.
---

# R02-EM-A2: LLM 평가 프레임워크

## 비교

| Tool | Core eval | Dashboard | Trace | License | 1인 적합 |
|---|---|---|---|---|---|
| **DeepEval** | OK | Partial | Confident.AI 종속 | Apache 2.0 | 4 |
| **Promptfoo** | OK | OK (sqlite) | 약함 | MIT | **5** |
| Ragas | OK | 없음 | 없음 | Apache 2.0 | 4 (RAG만) |
| Giskard | OK | OK | 약함 | Apache 2.0 | 3 |
| OpenAI Evals | Partial (API) | 없음 | 없음 | MIT | 2 |
| **Langfuse** | OK | OK | OK (self-host) | MIT | **4** |
| LangSmith | API | Cloud | Cloud | 상용 | 1 (SaaS) |

## 6-field

**작동 원리**:
- DeepEval: pytest `assert_test(LLMTestCase, metrics=[...])`. 내장 G-Eval/RAGAS/Bias/Toxicity/Hallucination/Summarization/Faithfulness.
- Promptfoo: YAML providers × prompts × tests. 결과 매트릭스.
- Ragas: RAG 특화 (Faithfulness, Answer Relevancy, Context Precision/Recall).
- Giskard: hallucination, harmfulness, sensitive info, prompt injection 자동 탐지.
- Langfuse: trace/span/score/dataset/eval, Docker compose self-host (Postgres+Clickhouse).

**전제 조건**: 평가자 LLM (G-Eval), Python/Node.

**트레이드오프**:
- 5.A: CI 통합, PR 단위 회귀 — Promptfoo·DeepEval.
- 5.B: Production trace 일체화 — Langfuse self-host.

**한계**:
- DeepEval Confident AI cloud 의존 (dashboard).
- Promptfoo 복잡한 multi-turn agent 평가 약함 (tool use 추적 제한).
- Ragas faithfulness가 context 길이 민감, human Spearman ρ ≈ 0.6.
- Giskard adversarial dataset이 generic → 금융 specific attack 별도 추가.
- OpenAI Evals 2024 contribution 감소.
- Langfuse Postgres+Clickhouse 운영 부담.

**반증/실패**: G-Eval based metric은 평가자 LLM bias 상속. Prompt assertion "contains" weak check이면 hallucination 미검출.

**로컬 실행 태그**:
- DeepEval/Promptfoo/Ragas/Giskard/OpenAI Evals/Langfuse: **[LOCAL-OK]** (core)
- LangSmith: **[LOCAL-BLOCKED] + SaaS-FLAG**

## PRD 함의

- **권장 스택**: Promptfoo (PR 단위 iter) + DeepEval (pytest 회귀) + Langfuse (운영 trace + dataset).
- 6.1 PRD 진입 시 Promptfoo prompt A/B 시작.
- 6.4 운영 중 Langfuse self-host trace + sampling eval.
- LangSmith 같은 cloud lock-in 회피.

## Sources

- langfuse/langfuse GitHub (MIT)
- confident-ai/deepeval (Apache 2.0)
- promptfoo/promptfoo (MIT)
