---
id: R02-LM-A3-local-llm-models
round: 2
teammate: LM
axis_id: A3
axis_name: 로컬 LLM 후보 SOTA + BFCL 도구호출 + 한국어 금융
canonical_axis: local-llm-models
kind: digest
created_at: 2026-05-17
source_question: |
  2026-05 SOTA 로컬 LLM 비교: Llama 3.3 70B / Qwen 2.5 72B·Qwen3 32B / DeepSeek-V3 / GLM 4.5 / Mistral Large / Gemma 3.
  BFCL 도구호출 능력 + 한국어 금융 도메인 fine-tune 가용성.
sources:
  - https://gorilla.cs.berkeley.edu/leaderboard.html
  - https://pricepertoken.com/leaderboards/benchmark/bfcl-v3
  - https://arxiv.org/html/2503.17963v1 (₩on Korean financial NLP)
  - https://arxiv.org/html/2504.13216v1 (KFinEval-Pilot)
linked:
  - R02-LM-full
  - R02-LM-A2-local-llm-inference
extracted_from: R02-LM-full
extracts_sections: ["§C 로컬 LLM 후보 SOTA"]
tradeoffs:
  - "70B급 (LOCAL-OK, 24~64GB HW) vs 405B/671B (LOCAL-BLOCKED, 다중 H100급)"
choices_count: 7  # Llama 70B / Qwen 72B / Qwen3 32B / DeepSeek / GLM / Mistral / Gemma
status: final
confidence: medium  # BFCL v4 agentic split 일부 미공개, Llama 405B 점수 시점 불명확
unresolved:
  - "BFCL v4 agentic split 모델별 ranking 미공개"
  - "Llama 3.1 405B BFCL 0.885 데이터 시점 — Llama 4 시대 갱신 여부"
  - "한국 주식 종목명·재무용어 fine-tune 모델 산업계 공개 거의 없음"
saas_flag: false
notes: |
  파킹로트 M1 (모델 라우팅 정량화)와 직결.
  단일 GPU 천장 = 70B급. BFCL v3 멀티턴 agentic에서 70B는 Opus 대비 20~30%p 하락.
---

# R02-LM-A3: 로컬 LLM SOTA + BFCL

## 후보 비교

| 모델 | BFCL | 가정 HW | 라이선스 | 한국어 금융 |
|---|---|---|---|---|
| **Llama 3.1 405B** | 0.885 (선두, 시점 불명확) | **[LOCAL-BLOCKED]** 8× H100급 | Meta community | 양호 |
| **Llama 3.3 70B** | 0.848 | RTX 5090 / M4 Max Q4 | Meta community | 양호 |
| **Qwen 2.5 72B / Qwen3 32B** | BFCL v3 75.7% (Qwen3 32B) | RTX 4090/5090 | Apache 2.0 | **다국어 + 한국어 양호** |
| **DeepSeek-V3** | MMLU-Pro CS 77.93% | **[LOCAL-BLOCKED]** 671B MoE, V3.2는 8× H200 | 자체(상업 OK) | 양호 |
| **GLM 4.5** | BFCL v3 **76.7% (선두)** | [LOCAL-BLOCKED] large | Apache | 양호 |
| **Mistral Large 2407** | BFCL 강함 | varies | Mistral Research/상업분리 | **한국어 약함** |
| **Gemma 3 (27B)** | 평이 | RTX 4090 | Google terms | 양호 |

**단일 GPU 천장**: 70B급. 405B / DeepSeek-V3 / GLM 4.5 large는 가정용 HW 불가.

**도구호출 멀티턴 한계**: BFCL v3는 single-turn 위주. 멀티턴 agentic에서 70B는 Claude Opus 대비 **20~30%p 하락** (BFCL v4 agentic split 미공개 영역).

## 한국어 금융 도메인

- **₩on** (Korean financial LLM, 5.5K MCQA, 2026)
- **FinToolBench** (eval)
- **KFinEval-Pilot** (한국 금융 평가)
- SOTA general 모델이 한국어 금융 도메인 fine-tune 없이 **70~80% accuracy**.
- **(확인 필요)**: KOSPI 종목명·재무용어(흑자전환, 어닝쇼크) 특화 fine-tune 모델 산업계 공개 거의 없음.

## 6-field

**작동 원리**: 각 모델 in-context tool use schema + JSON 생성. BFCL은 AST 비교.

**전제 조건**: HuggingFace weights, 라이선스 검토.

**트레이드오프**:
- Cloud-First: Claude Opus와 비교 시 multi-turn 신뢰성 격차.
- Local-LLM-Friendly: 단일 GPU 천장 = 70B, 다국어·한국어 우선 시 Qwen 2.5/3 권장.

**한계**: 405B / DeepSeek-V3 671B / GLM 4.5 large = 단일 가정용 HW 불가. 70B Q5_K_M가 단일 GPU/Mac 천장.

**반증/실패**: BFCL v3 점수와 production 멀티턴 agentic 성능 괴리.

**로컬 실행 태그**:
- Llama 3.3 70B / Qwen 2.5 72B / Qwen3 32B / Gemma 3 / Mistral Large: **[LOCAL-OK]**
- Llama 3.1 405B / DeepSeek-V3 / GLM-4.5 large: **[LOCAL-BLOCKED]**

## PRD 함의

- 페이퍼 단계: **Qwen3 32B** (BFCL 75.7%, 한국어·다국어, 4090 가능).
- 실 자금 단계: 매매 의사결정은 Opus lock-in, 분석은 Qwen3/Llama 3.3 70B.
- 한국어 금융 도메인 fine-tune은 round-02b 보충 조사 후보.
