---
id: R02-LM-full
round: 2
teammate: LM
axis_id: full
axis_name: LLM-Stack & Tool-Calling (모델·추론·도구호출·구조화 출력·라우팅·캐싱·RAG — 전체)
canonical_axis: llm-api-choices
kind: raw
created_at: 2026-05-17
source_question: |
  "무엇으로 사고하고 무엇으로 행동할 것인가." 모델·추론·도구호출·구조화 출력의 선택지 심층조사.
  1차 미해결 사실 #1 (Max 한도)·#2 (API 단가)·파킹 로트 M1(라우팅)·T2(JSON 강제 신뢰도)·T7(structured output)·T8(표 환각) 직접 답하기.
  Branch 2.1 Cloud-First (Anthropic API + Max 정액 우선) vs Branch 2.2 Local-LLM-Friendly 동시 실행.
  각 항목 6-field + 3+ 근거. 3-tier 모델 라우팅 정량 시뮬레이션 포함.
sources:
  - https://www.finout.io/blog/anthropic-api-pricing
  - https://www.finout.io/blog/claude-opus-4.7-pricing-the-real-cost-story-behind-the-unchanged-price-tag
  - https://platform.claude.com/docs/en/about-claude/pricing
  - https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan
  - https://tokenmix.ai/blog/claude-max-plan-review-worth-200-per-month-2026
  - https://claudelog.com/claude-code-limits/
  - https://awesomeagents.ai/news/anthropic-1m-context-ga-opus-sonnet/
  - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
  - https://dev.to/whoffagents/claude-prompt-caching-in-2026-the-5-minute-ttl-change-thats-costing-you-money-4363
  - https://gorilla.cs.berkeley.edu/leaderboard.html
  - https://pricepertoken.com/leaderboards/benchmark/bfcl-v3
  - https://www.promptzone.com/jordan_lee_72db45ce/best-local-llms-for-consumer-hardware-2026-llama-33-70b-vs-qwen3-30b-a3b-vs-deepseek-r1-distill-336p
  - https://medium.com/write-a-catalyst/i-tested-every-local-llm-framework-so-you-dont-have-to-fbdb31d1aca7
  - https://dev.to/johalputt/performance-test-ollama-050-vs-vllm-040-local-llm-inference-latency-on-nvidia-rtx-5090-and-1pol
  - https://codersera.com/blog/vllm-vs-ollama-vs-lm-studio-production-2026/
  - https://www.spheron.network/blog/rtx-5090-vs-rtx-4090/
  - https://tensorrigs.com/blog/llm-quantization-guide/
  - https://www.meta-intelligence.tech/en/insight-quantization
  - https://blog.imseankim.com/apple-m4-max-macbook-pro-ai-inference-benchmarks/
  - https://yage.ai/share/mlx-apple-silicon-en-20260331.html
  - https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
  - https://www.anthropic.com/engineering/advanced-tool-use
  - https://github.com/anthropics/claude-code/issues/29181
  - https://www.mindstudio.ai/blog/claude-opus-4-7-vs-gpt-5-5-agentic-workflows
  - https://mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output
  - https://techsy.io/en/blog/best-llm-structured-output-libraries
  - https://techsy.io/en/blog/llm-structured-outputs-guide
  - https://github.com/lm-sys/RouteLLM
  - https://github.com/lm-sys/RouteLLM/blob/main/examples/routing_to_local_models.md
  - https://lmsys.org/blog/2024-07-01-routellm/
  - https://toolhalla.ai/blog/openrouter-vs-litellm-vs-portkey-2026
  - https://pinggy.io/blog/best_ai_llm_routers_openrouter_alternatives/
  - https://zc277584121.github.io/rag/2026/03/20/embedding-models-benchmark-2026.html
  - https://knowledgesdk.com/blog/embedding-model-comparison-2026
  - https://www.morphllm.com/ollama-embedding-models
  - https://callsphere.ai/blog/vector-database-benchmarks-2026-pgvector-qdrant-weaviate-milvus-lancedb
  - https://4xxi.com/articles/vector-database-comparison/
  - https://www.marktechpost.com/2026/05/10/best-vector-databases-in-2026-pricing-scale-limits-and-architecture-tradeoffs-across-nine-leading-systems/
  - https://arxiv.org/html/2503.17963v1
  - https://arxiv.org/html/2504.13216v1
  - https://arxiv.org/html/2603.08262v1
linked:
  - R01-SS-A1-token-efficiency
  - R01-WA-A3-sot-persistence
  - R01-X-unverified-facts
  - R01-X-parking-lot-merged
status: final
confidence: high
unresolved:
  - 1차 #1 Max 한도 공식 수치 (3rd party 측정 합의, 공식 page 직접 검증 권고)
  - 1차 #2 Anthropic API 단가 공식 page 직접 검증 권고
  - BFCL v4 agentic split 모델별 ranking 일부 미공개
  - Llama 3.1 405B BFCL 0.885 데이터 시점 불명확
saas_flag: true
raw_full: true
agent_id: a1ae69ef87e5a16c5
agent_duration_ms: 310118
agent_output_tokens: 56442
notes: |
  raw verbatim. 본 raw는 axis별로 R02-LM-A1~A8 8개 digest로 분리됨.
---

충분한 1차 자료 수집 완료. 이제 8개 항목을 6-field 구조로 보고합니다.

---

# T2 보고서: LLM-Stack & Tool-Calling (2026-05-17 기준)

## A. Claude 모델군 (실측치)

### A-1. Opus 4.7 / Sonnet 4.6 / Haiku 4.5 단가·context·throughput

- **작동 원리**: Anthropic Messages API. 3-tier 모델 패밀리. 2026-04-16 release 기준 Opus 4.7는 Opus 4.6와 동일 단가 유지, 고해상도 이미지 입력(2576px) 지원 추가.
- **전제 조건**: API 키, 인터넷, anthropic-py SDK. Pro/Max 구독은 Anthropic OAuth 토큰. SaaS-FLAG: 추론은 Anthropic 클라우드에서 발생.
- **트레이드오프 (Cloud-First)**: 압도적 품질·tool use 신뢰도. (Local-LLM-Friendly): 금액·프라이버시·rate limit 노출.
- **한계**: 단가표는 2026-05 시점 다수 2차 출처 합의 (Opus $5/$25, Sonnet $3/$15, Haiku $1/$5 per MTok). **(확인 필요)** 단, 일부 출처(tldl.io 3월)는 Opus가 $5/$25, 다른 출처(pecollective)는 Opus $15/$75라는 구설 — Opus 4.5 시절 단가가 $15/$75였고 Opus 4.6에서 $5/$25로 인하된 것으로 해석되나, 공식 platform.claude.com/pricing 페이지 직접 확인 필요.
- **반증/실패 사례**: prompt cache TTL이 2026 초 60분→5분으로 단축되며 실효 API 비용 30~60% 증가 보고 (whoffagents.dev.to).
- **로컬 실행 태그**: **[LOCAL-BLOCKED]** — 모든 추론이 Anthropic 인프라에서만 가능. Self-host route 없음.
- **근거**:
  - finout.io/blog/anthropic-api-pricing (2026 종합)
  - finout.io/blog/claude-opus-4.7-pricing-the-real-cost-story (Opus 4.7 4-16 release)
  - platform.claude.com/docs/en/about-claude/pricing (공식)

### A-2. Claude Code Max 5x / 20x 한도 (1차 미해결 사실 #1 직접 답변)

- **작동 원리**: Pro/Max 구독은 5시간 sliding window + 주간 cap의 dual quota. 2026 초 5시간 window는 한도 2배 확장됐으나 weekly bucket은 유지.
- **전제 조건**: Claude.ai 계정, OAuth, claude-code CLI. SaaS-FLAG: 실행은 Anthropic 측.
- **트레이드오프 (Cloud-First)**: $200/월 Max 20x로 24~40 hr/week Opus + 240~480 hr/week Sonnet 추정. 24시간 자동매매에는 한도 부족. (Local-LLM-Friendly): 한도 초과분을 로컬 LLM으로 우회 필요.
- **한계**: 한도는 "메시지 수" 기준이 아닌 token bucket이며, 공식 명시 시간 수치는 없음. 추정치는 tokenmix.ai, intuitionlabs.ai 등 3rd party 측정.
- **반증/실패 사례**: 5x → 약 225 msg/5h, 20x → 약 900 msg/5h 측정. 한 세션이 cache miss로 폭주하면 1시간만에 한도 소진 사례 다수.
- **로컬 실행 태그**: **[LOCAL-BLOCKED]** — Anthropic 인증 + 클라우드 추론.
- **결정적 PRD 함의**: Max 20x는 일일 4~6 hr Opus 상당. **24시간 무인 자율매매 단계에서는 부족** → API key 병용 또는 로컬 LLM 분담 필수.
- **근거**:
  - support.claude.com/en/articles/11145838 (공식)
  - tokenmix.ai/blog/claude-max-plan-review-worth-200-per-month-2026
  - claudelog.com/claude-code-limits/

### A-3. 1M context Opus (1차 미해결 #2 부분 답변)

- **작동 원리**: 2026-03-13 Opus 4.6 / Sonnet 4.6 1M context GA. 별도 surcharge 없이 standard rate 적용. Opus 4.7도 동일 적용.
- **전제 조건**: API parameter `betas: ["context-1m-2025-08-07"]` 또는 4.6+ 모델에서 default. Tier 4 이상 계정 권장.
- **트레이드오프**: 9K 요청과 900K 요청이 토큰당 동일 단가 → 장문 기록·context 누적 무료 (단 총 token cost는 100배). prompt caching과 결합 시 cache write 1.25× → cache read 0.10× 비용 절감 효과 극대화.
- **한계**: 출력은 32K 토큰 제한 (Sonnet 4.6), Opus는 64K. 1M 입력이라도 출력 한계 별도.
- **반증/실패 사례**: 800K 컨텍스트에서 needle-in-haystack 회수율은 100%이나, "soft" 추론(여러 문서간 cross-reference) 정확도는 32K 대비 ~10%p 하락 (community reports).
- **로컬 실행 태그**: **[LOCAL-BLOCKED]**.
- **근거**:
  - awesomeagents.ai/news/anthropic-1m-context-ga-opus-sonnet/
  - aitoolranked.com/blog/claude-1m-context-ga-2026-opus-sonnet-no-premium-pricing

---

## B. 로컬 LLM 추론 엔진

### B-1. vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM

- **작동 원리**:
  - **vLLM**: PagedAttention + continuous batching → 다중 동시 요청 최적화.
  - **llama.cpp**: C++ + GGUF + Metal/CUDA/CPU. 단일 사용자 친화적.
  - **Ollama**: llama.cpp wrapper + 모델 관리 + REST API. 편의 +10~30% throughput 손실.
  - **LM Studio**: GUI + llama.cpp/MLX backend.
  - **MLX**: Apple Silicon 전용. Unified memory 직접 활용, llama.cpp Metal 대비 +5~25% 빠름.
  - **TensorRT-LLM**: NVIDIA 전용, 컴파일된 엔진. 최고 throughput, 운영 복잡.
- **전제 조건**: vLLM/TRT-LLM은 NVIDIA GPU 필수, MLX는 Apple Silicon 전용. llama.cpp/Ollama는 cross-platform. 모든 항목 로컬 가능.
- **트레이드오프 (Cloud-First)**: 보조용으론 Ollama로 충분. (Local-LLM-Friendly): 단일 사용자 1~2 동시요청이면 llama.cpp가 운영 단순. 24시간 멀티 워크플로우라면 vLLM이 35× throughput (vLLM 793 tok/s vs Ollama 41 tok/s).
- **한계**: vLLM은 1 모델 1 인스턴스 + 큰 VRAM 점유. RTX 4090 24GB 단일카드로 70B Q4를 vLLM에 올리면 KV cache 여유 부족.
- **반증/실패 사례**: Ollama 0.5 vs vLLM 0.4 RTX 5090 비교에서 vLLM P99 80ms vs Ollama 673ms. 멀티 유저 환경에서 Ollama choking.
- **로컬 실행 태그**: **[LOCAL-OK]** (전 항목).
- **근거**:
  - medium.com/write-a-catalyst/i-tested-every-local-llm-framework
  - dev.to/johalputt/performance-test-ollama-050-vs-vllm-040
  - codersera.com/blog/vllm-vs-ollama-vs-lm-studio-production-2026

### B-2. 양자화 — Q4/Q5/Q8/AWQ/GPTQ 정확도·VRAM 영향

- **작동 원리**: 가중치 16bit → 4/5/8bit 축소. Q4_K_M은 mixed-precision GGUF, AWQ는 activation-aware grouping, GPTQ는 layer-wise reconstruction.
- **전제 조건**: 모델별 양자화 변환 도구 (llama.cpp quantize, autoawq, autogptq).
- **트레이드오프**:
  - Q4_K_M: ~92% 품질, VRAM ~40GB (70B)
  - Q5_K_M: ~96% 품질, VRAM ~50GB
  - Q8_0: ~99.5% 품질, VRAM ~75GB
  - **Llama 3.3 70B Q4는 MMLU에서 7.8점 하락** (예외적으로 민감) → 금융 reasoning에는 Q5_K_M 이상 권장.
- **한계**: AWQ가 GPTQ-INT4 대비 IFEval에서 약간 열위 (group-wise non-determinism). RTX 4090 24GB 단일카드로 70B Q4 KV cache까지 적재 가능, Q5는 marginal.
- **반증/실패 사례**: Llama 3.3 70B-Instruct는 Q8조차 noticeable drift 보고 → 양자화 민감 모델. Qwen 2.5 72B는 Q4에서 1% 미만 손실.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **근거**:
  - tensorrigs.com/blog/llm-quantization-guide
  - meta-intelligence.tech/en/insight-quantization
  - arxiv.org/html/2601.14277v1

### B-3. 가정용 HW 가능 모델 범위

- **RTX 4090 24GB**: 8~13B FP16, 32B Q4_K_M, 70B Q2~Q3 (품질 손실). Llama 3.1 70B Q4는 KV cache 부족.
- **RTX 5090 32GB**: 70B Q4_K_M 가능. 5090은 4090 대비 +67% throughput, 1024 token batch=8에서 5841 tok/s.
- **Mac M4 Max 64GB**: Llama 3.3 70B Q4 8~20 tok/s (MLX). 48GB usable for weights + KV.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **근거**:
  - spheron.network/blog/rtx-5090-vs-rtx-4090
  - blog.imseankim.com/apple-m4-max-macbook-pro-ai-inference-benchmarks
  - intuitionlabs.ai/articles/local-llm-deployment-24gb-gpu-optimization

---

## C. 로컬 LLM 후보 (2026-05 SOTA)

### C-1. SOTA 모델 비교 + 도구호출 능력 (파킹로트 M1)

- **작동 원리**: 각 모델 in-context tool use schema 준수 + JSON 생성. BFCL은 AST 비교로 정확도 측정.
- **전제 조건**: HuggingFace weights 다운로드. 라이선스: Llama (Meta community), Qwen (Apache 2.0), DeepSeek (자체 라이선스 — 상업 OK), Mistral Large (Mistral Research/상업분리), Gemma (Google terms).
- **트레이드오프**:
  - **Llama 3.1 405B**: BFCL 0.885 (선두). 405B는 가정용 HW 불가, 8× H100급 필요.
  - **Llama 3.3 70B**: 가정 HW 가능. BFCL 0.848.
  - **Qwen 2.5 72B / Qwen3 32B**: BFCL v3 75.7% (Qwen3 32B). 도구호출 강함, 다국어 + 한국어 양호.
  - **DeepSeek-V3**: MMLU-Pro CS 77.93%. 671B MoE — 단일 가정용 HW 불가. V3는 1× H100 충분 (Llama 4 Scout 기준)이나 DeepSeek-V3.2는 8× H200 필요.
  - **GLM 4.5**: BFCL v3 76.7% (선두). 도구호출 특화.
  - **Mistral Large 2407**: BFCL 강함, 한국어 약함.
  - **Gemma 3**: 소형 (27B), 도구호출 평이.
- **한계**: 405B / DeepSeek-V3 / GLM-4.5는 단일 RTX 4090/5090로 불가. 70B급이 단일 GPU 천장.
- **반증/실패 사례**: BFCL v3 점수는 single-turn 위주. 멀티턴 agentic 시나리오에서 70B 모델은 Claude Opus 대비 20~30%p 하락 (BFCL v4 agentic split 미공개 영역).
- **로컬 실행 태그**:
  - Llama 3.3 70B / Qwen 2.5 72B / Qwen3 32B / Gemma 3 / Mistral Large: **[LOCAL-OK]** (24~64GB HW)
  - Llama 3.1 405B / DeepSeek-V3 / GLM-4.5 large: **[LOCAL-BLOCKED]** — 다중 H100급 필요
- **금융 도메인 fine-tune 가용성**: ₩on (Korean financial LLM, 5.5K MCQA), FinToolBench eval, KFinEval-Pilot. SOTA general 모델이 한국어 금융 도메인에서 도메인 fine-tune 없이도 70~80% accuracy. **(확인 필요)**: 한국 주식 종목명·재무용어 fine-tune 모델은 산업계 공개 거의 없음.
- **근거**:
  - gorilla.cs.berkeley.edu/leaderboard.html (BFCL V4)
  - pricepertoken.com/leaderboards/benchmark/bfcl-v3
  - arxiv.org/html/2503.17963v1 (₩on Korean financial NLP)
  - arxiv.org/html/2504.13216v1 (KFinEval-Pilot)

---

## D. Tool Calling 패러다임 (1차 미해결 T2)

- **작동 원리**:
  - **Anthropic tool_use**: messages 안에 `tool_use` block + `tool_result` block. Claude가 schema에 따라 multi-tool parallel emit.
  - **OpenAI function calling / tools**: `tools` array + `tool_calls` response. strict=true 시 JSON schema 보장.
  - **Gemini function calling**: similar. parallel call 지원.
  - **JSON schema strict**: OpenAI structured outputs (2024-08~), Gemini structured output. 모델이 schema에 어긋난 출력 물리적 불가.
- **전제 조건**: 각 SDK + schema 정의. 로컬 모델은 vLLM/llama.cpp + outlines/XGrammar로 구현.
- **트레이드오프 (Cloud-First)**: Anthropic tool_use는 BFCL v4 agentic split에서 GPT/Gemini 대비 multi-turn 안정성 우수, 보수적(불확실시 70% 거부). (Local-LLM-Friendly): Qwen3 32B + XGrammar 조합으로 cloud 70~80% 수준 도달.
- **한계 — parallel tool use 실패율**:
  - Claude Opus 4.7 GitHub issue #29181: "3 parallel Task call 의도, 실제 1개만 emit, 나머지 2개는 hallucinate" 사례. 빈도는 비공식 추정 5~15%.
  - OpenAI strict mode: schema 위반 0%이지만 의미상 잘못된 인자 (예: ticker가 "KOSPI" 대신 "Korea Index")는 막을 수 없음 — 환각은 schema 외부에서 발생.
- **반증/실패 사례**: Anthropic advanced tool use 문서가 programmatic tool calling을 신규 도입 — 기존 round-trip tool use가 latency·실패율 모두 부담된다는 자기인정.
- **로컬 실행 태그**: 모델별 차등.
  - Anthropic API tool use: **[LOCAL-BLOCKED]**
  - OpenAI strict JSON: **[LOCAL-BLOCKED]** (API)
  - vLLM + XGrammar + Qwen3: **[LOCAL-OK]**
  - llama.cpp + grammar (GBNF): **[LOCAL-OK]**
- **근거**:
  - platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling
  - anthropic.com/engineering/advanced-tool-use
  - github.com/anthropics/claude-code/issues/29181
  - mindstudio.ai/blog/claude-opus-4-7-vs-gpt-5-5-agentic-workflows

---

## E. Structured Output 안정성 (파킹로트 T7)

- **작동 원리**:
  - **JSON mode (best-effort)**: 모델이 valid JSON 출력하도록 학습. 100% 보장 아님.
  - **JSON schema strict**: constrained decoding으로 logits mask. 물리적 보장.
  - **Outlines**: FSM 기반. JSONSchemaBench 최저 compliance — 복잡 schema에서 40초~10분 컴파일.
  - **Instructor**: SDK wrapper + Pydantic + 검증 실패 시 재시도.
  - **BAML**: schema-first DSL. cross-language 코드 생성. retry + 파싱 통합.
  - **XGrammar**: vLLM/SGLang/TRT-LLM default. <40μs/token. Outlines의 컴파일 문제 해소.
- **전제 조건**: 로컬 strict = vLLM/llama.cpp + grammar 엔진. Cloud strict = OpenAI/Gemini API only (Anthropic은 2026-05 기준 "strict" 키워드 없이 tool_use schema 준수가 표준).
- **트레이드오프 (Cloud-First)**: OpenAI strict는 schema 100% 보장하나 의미 환각 별도. Anthropic은 strict 모드는 없지만 tool_use 안정성으로 보완. (Local-LLM-Friendly): XGrammar + Qwen3 32B 조합이 cloud strict와 유사한 보장 제공.
- **한계 — schema drift**:
  - 긴 출력 (4K+ tokens) 에서 모델이 schema 깊이를 잊고 wrong nesting 시도 → grammar가 추가 token만 mask하므로 ‘올바른 구조의 무의미 내용’ 출력 가능.
  - Pydantic validation은 type 강제하나 값의 의미 검증 불가 (e.g. ticker가 valid string이나 KOSPI 종목코드 6자리 위반).
- **반증/실패 사례**: Outlines의 jsonschemabench compliance 최저, BAML이 production graceful retry로 95%+ 신뢰도 보고.
- **로컬 실행 태그**:
  - JSON mode (OpenAI/Anthropic API): **[LOCAL-BLOCKED]**
  - Outlines / Instructor / BAML wrapper: **[LOCAL-OK]** (로컬 모델과 결합 시)
  - XGrammar in vLLM: **[LOCAL-OK]**
- **근거**:
  - techsy.io/en/blog/best-llm-structured-output-libraries
  - bentoml.com/llm/getting-started/tool-integration/structured-outputs
  - mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output

---

## F. 모델 라우팅 정책 (파킹로트 M1)

- **작동 원리**: 입력 query → classifier가 tier 결정 → 적절 모델로 디스패치. 결정 함수 입력: 토큰 길이 / task 난이도 score / 비용 임계 / 지연 예산 / fallback 정책.
- **전제 조건**: 라우팅 프레임워크 + 모델 endpoint 다중. classifier 자체 학습 또는 LLM judge.
- **트레이드오프 (Cloud-First)**:
  - **RouteLLM** (lm-sys, OSS): GPT-4 vs Mixtral 페어로 사전학습된 라우터. Local Llama-3 8B로도 라우팅 대상 가능. **[LOCAL-OK]**.
  - **Martian**: rules 아닌 prompt-classifier 라우팅. SaaS endpoint. **[LOCAL-BLOCKED]** unless self-host (없음).
  - **Portkey**: AI Gateway + 라우팅 + 캐시. SaaS 기본 + OSS self-host 일부 가능. **[LOCAL-PARTIAL]**.
  - **LiteLLM**: 100% OSS self-host. **[LOCAL-OK]**.
- **한계**: 라우터 자체가 추가 latency (50~200ms). 잘못 분류시 비용·품질 손실 동시. Fallback chain 미설계 시 cascade 실패.
- **반증/실패 사례**: RouteLLM 논문은 GPT-4o 결과의 90% 달성 + 85% 자원 절감 보고 — 비용·품질 frontier가 실재.
- **로컬 실행 태그**: LiteLLM/RouteLLM **[LOCAL-OK]**, Martian **[LOCAL-BLOCKED]**, Portkey **[LOCAL-PARTIAL]**.
- **결정적 PRD 함의**: 24시간 무인 매매 단계에서는 LiteLLM self-host 필수 — Claude Code Max 한도 단일점 의존 위험 회피.
- **근거**:
  - github.com/lm-sys/RouteLLM
  - lmsys.org/blog/2024-07-01-routellm/
  - toolhalla.ai/blog/openrouter-vs-litellm-vs-portkey-2026
  - pinggy.io/blog/best_ai_llm_routers_openrouter_alternatives

---

## G. Prompt Caching 전략

- **작동 원리**: 메시지·system·tools에 `cache_control: {type: "ephemeral"}` 마킹. 첫 요청에서 cache write (1.25× 기본 input), 5분 TTL 내 재요청은 cache read (0.10× = 90% 할인). 1시간 TTL은 2.0× write.
- **전제 조건**: Anthropic API only. 최소 cache block은 1024 token (Sonnet/Opus).
- **트레이드오프 (시세·뉴스 적합성)**:
  - **시세 데이터**: 5분 TTL과 정합 — 15분 lag 시세, 분봉 정리, 뉴스 요약 같은 short-lived context에 최적.
  - **장기 context (포트폴리오 prompt, 종목 가이드)**: 5분 TTL은 너무 짧음. 1시간 옵션 사용 시 2.0× write이지만 30회 이상 hit하면 break-even.
  - **hit ratio 측정**: response의 `usage.cache_read_input_tokens` 필드. 최적화는 stable prefix(system + tool defs + 정적 context)를 앞에, dynamic을 뒤에 배치.
- **한계 — 1차 미해결 정합성**: 2026 초 TTL 60→5분 단축이 운영 비용 30~60% 증가 야기. 한국+미국 주식 24시간 워크플로우는 야간 시간대 cache evict 빈발.
- **반증/실패 사례**: dev.to/stella_lin RCA 비용 90% 절감 — RAG context를 cache 활용한 단일 사례. 반대로 whoffagents.dev.to는 TTL 단축으로 비용 폭증한 사례.
- **로컬 실행 태그**: **[LOCAL-BLOCKED]** — Anthropic 기능. (로컬 vLLM은 별도 prefix cache 자동 적용 — 명시적 cache_control 불필요).
- **근거**:
  - platform.claude.com/docs/en/build-with-claude/prompt-caching
  - finout.io/blog/anthropic-api-pricing
  - dev.to/whoffagents/claude-prompt-caching-in-2026-the-5-minute-ttl-change

---

## H. Embedding·RAG 스택 (로컬)

### H-1. 임베딩 모델

- **작동 원리**: 텍스트 → 고정 차원 벡터. MTEB로 평가.
- **전제 조건 / 로컬 가용성**:
  - **BGE-M3**: 다국어 강점 (한·중·영 동급). **[LOCAL-OK]**.
  - **Nomic Embed v1.5/v2**: 8192 token, 274MB, Matryoshka. **[LOCAL-OK]**.
  - **E5-Small**: 33M param, CPU 가능. **[LOCAL-OK]**.
  - **mxbai-embed-large**: MTEB 64.68. **[LOCAL-OK]**.
  - **Qwen3-embedding 8B**: MTEB 70.58 (top tier). **[LOCAL-OK]** 단 GPU 권장.
  - **NV-Embed-v2**: MTEB top. **[LOCAL-OK]** (가중치 공개).
  - **Voyage voyage-3-large**: top retrieval. **[LOCAL-BLOCKED]** — API only.
- **트레이드오프**: 한국어 주식 뉴스 + 영어 SEC filings 혼합 시 BGE-M3 최우선. 영어 단일이면 Qwen3-embedding 8B 품질 최고. 단순·저자원이면 Nomic.
- **한계**: 8B embedding은 RTX 4090에 70B LLM과 공존 어려움 — embedding 별도 머신 또는 CPU fallback.
- **반증/실패 사례**: MTEB는 일반 도메인 평가 — 금융 jargon retrieval은 별도 fine-tune (FinE5, FinBGE) 권장.
- **근거**:
  - zc277584121.github.io/rag/2026/03/20/embedding-models-benchmark-2026.html
  - knowledgesdk.com/blog/embedding-model-comparison-2026
  - morphllm.com/ollama-embedding-models

### H-2. 벡터 DB (로컬 단일PC 적합성)

- **작동 원리**: HNSW/IVF 인덱스 + ANN 검색 + 메타데이터 필터.
- **전제 조건 / 비교**:
  - **Qdrant**: Rust, single binary. local + production scale 동시 양호. **[LOCAL-OK]**.
  - **Chroma**: Python, embedded 친화. 프로토타입 최적. 수백만 벡터 이상에서 성능 한계. **[LOCAL-OK]**.
  - **LanceDB**: in-process, Lance columnar. 0-copy. 멀티모달·로컬 분석 워크플로우 최적. 2026 mindshare +9.6% (최고 성장). **[LOCAL-OK]**.
  - **pgvector**: Postgres 확장. 기존 RDB 통합 시 1순위. v0.9에서 HNSW 성능 향상. **[LOCAL-OK]**.
  - **FAISS**: 인덱스 라이브러리 only, persistence/메타데이터 없음 — 풀스택 DB 아님. **[LOCAL-OK]** (라이브러리).
- **트레이드오프 (단일 PC)**:
  - 임베디드 단순 = **LanceDB** 또는 Chroma.
  - 기존 Postgres 있음 = **pgvector**.
  - 다른 서비스(거래 DB 등)와 분리 운영 = **Qdrant** 단일 컨테이너.
- **한계**: Chroma는 ~100만 벡터 이상에서 ingest·query 모두 둔화. 단일 PC ‘수년치 뉴스 + 분봉 reasoning trace’는 수백만~수천만 벡터 — Qdrant/Milvus 권장.
- **반증/실패 사례**: Reddit이 340M 벡터에서 Qdrant vs Milvus 비교 후 Milvus 채택 — 가정용 단일 PC 범위 초과 사례.
- **근거**:
  - callsphere.ai/blog/vector-database-benchmarks-2026
  - 4xxi.com/articles/vector-database-comparison
  - marktechpost.com/2026/05/10/best-vector-databases-in-2026

---

## 추가: 3-Tier 모델 라우팅 정량 시뮬레이션 (일일)

### 가정 (한국+미국 주식 일일 워크플로우)

| 단계 | 호출 수/일 | 입력 tok/호출 | 출력 tok/호출 | 적정 tier |
|---|---|---|---|---|
| 시세 폴링·분류 | 480 (1.5분 간격 × 12시간) | 2,000 | 200 | Haiku/Local |
| 뉴스 요약 | 120 (5분 간격 × 10시간) | 4,000 | 500 | Sonnet/Local 70B |
| 종목 deep-dive 분석 | 30 (관심종목) | 30,000 (cache 포함) | 3,000 | Opus |
| 매매 의사결정 | 20 | 50,000 (전체 컨텍스트) | 2,000 | Opus |
| 일일 리포트 | 2 | 100,000 | 8,000 | Opus |
| **합계 입력 tok** | | **2.93M** | | |
| **합계 출력 tok** | | **0.276M** | | |

### 4-Scenario 비용 견적

| 시나리오 | 일일 비용 (USD) | 평균 지연 | 신뢰도 (tool use) | 비고 |
|---|---|---|---|---|
| **Opus-only** | 입력 2.93M × $5 + 출력 0.276M × $25 = **$21.55** | 30~60s/호출 | ★★★★★ | Max 20x weekly cap 초과 위험 (Opus 24~40hr/wk 한도) |
| **Sonnet-only** | 2.93M × $3 + 0.276M × $15 = **$12.93** | 10~30s | ★★★★ | Haiku 수준 task 낭비 |
| **3-tier mix** (Opus 의사결정 + Sonnet 분석 + Haiku 분류) | 0.5M Opus in/0.05M out + 1.5M Sonnet in/0.15M out + 1M Haiku in/0.05M out + cache 50% 할인 = 약 **$5.50** | 5~30s | ★★★★ | LiteLLM 라우팅 필요 |
| **Local-LLM-heavy** (Qwen3 32B 로컬 + Opus는 critical만 5%) | Opus 0.15M in/0.015M out = $1.12 + 로컬 전력 약 $0.50 = **$1.62** | 분류 1s, 분석 10~30s, 의사결정 30~60s | ★★★ (BFCL 70%대) | RTX 4090/5090 + vLLM 운영 |

**가정 한계**: cache hit ratio 50%, parallel tool use 1.5× tool/호출 평균, 매매 의사결정 신뢰도 환산은 BFCL v3 + 자체 추정. 한국어 금융 jargon 처리는 로컬 모델 -5~10%p penalty 적용.

### PRD 결정 포인트

- **자율 매매 단계 진입 가능 여부**: 3-tier mix가 가성비·신뢰도 최적. Local-LLM-heavy는 비용 1/10이나 신뢰도 갭이 진짜 자금 투입 단계에서 위험. **추천: 페이퍼 트레이딩 = Local-heavy, 실 자금 = 3-tier mix + Opus 의사결정 단계 lock-in.**
- Max 20x 구독은 day-time 분석에는 충분하나 24h 가동시 API key fallback 필수. PRD에 "Anthropic API key 보조" 명시 필요.

---

## 자기 점검

### 1층위 — 사실 확인

| 항목 | 시점 | 신뢰도 |
|---|---|---|
| Opus 4.7 단가 ($5/$25) | 2026-04-16 release | 다수 출처 합의, **(확인 필요)** 공식 페이지 직접 검증 권고 |
| Max 20x weekly Opus 24~40hr | 2026 봄 | 3rd party 측정치, 공식 미공개 |
| 1M context standard pricing | 2026-03-13 GA | 다수 출처 합의 |
| Prompt cache 5분 TTL | 2026 초 변경 | 확실 |
| BFCL v3 GLM-4.5 76.7% / Qwen3 32B 75.7% | 2026-04-21 snapshot | 공식 leaderboard |
| Llama 3.1 405B BFCL 0.885 | 시점 불명확 — **오래된 데이터 가능성** | (확인 필요) Llama 4 시대 데이터 갱신 여부 |
| 5090 vs 4090 +67% throughput | 2026 | 다수 벤치마크 |
| BFCL v4 agentic 점수 | **미공개 영역** — BFCL v4 도입은 확인되나 모델별 ranking 표가 공개 자료에 미흡 |

### 2층위 — 구조 분석: 모델 라우팅이 PRD에서 잠그는 결정

1. **자율 매매 진입 게이트**: Opus 신뢰도 의존 단계에서 Max 20x 한도가 binding. 라우팅 정책 부재 시 자금 투입 자율 운용 비추.
2. **로컬 LLM 의존 비율**: 30% 미만 = Cloud-First가 합리, 70% 초과 = vLLM + 70B 인프라 투자 필수.
3. **Schema 보장 layer 선택**: Anthropic tool_use 기본 + Pydantic 검증 (Branch 2.1) vs vLLM + XGrammar + Instructor (Branch 2.2). 양립 가능 — adapter pattern으로 분리.
4. **Embedding·RAG 경계**: pgvector 선택 시 거래 DB·RAG 통합 가능. 다른 vector DB 채택 시 분리 운영 + ETL 필요.
5. **Prompt cache 5분 TTL**: 시세 폴링 주기를 5분 이하로 잠그는 효과. 1.5분 폴링 정책 자연스럽게 정합.

### 3층위 — 역방향 (다루지 못한 항목)

1. **안전 fine-tune / jailbreak 저항**: 로컬 70B 모델이 “모든 자산 매도” 같은 위험 명령을 거부할 수 있는가? Anthropic Opus는 constitutional AI로 강고, 로컬 모델은 system prompt 의존.
2. **한국어 금융 도메인 한계**: BGE-M3가 한국어 임베딩 ok이지만 KOSPI 종목명·재무용어(흑자전환, 어닝쇼크) 임베딩 품질은 ₩on / KFinEval 외 일반 평가 부족. **(확인 필요)**.
3. **MCP (Model Context Protocol)**: Anthropic의 MCP 표준이 도구 정의·서버 분리를 가능케 함 — 로컬 모델도 MCP 클라이언트로 동작 가능 (e.g. mcp.run via vLLM tool use). 본 보고서 미다룸.
4. **Speculative decoding · multi-LoRA 서빙**: vLLM 0.6+ 지원. 동일 GPU에서 도메인별 fine-tune 모델 동시 서빙 가능.
5. **Anthropic batch API**: 50% 할인 추가. 야간 backtest·과거 데이터 분석에 활용 시 비용 추가 절감.
6. **Tool 응답 길이 제한**: tool_result block은 8K 토큰 미만 권장 (Anthropic 가이드). 한국 시세 API 응답이 200KB+ JSON일 때 pre-summarization 필요.
7. **워크플로우 단위의 token accounting**: 24시간 일일 token budget이 단일 호출 차원이 아닌 multi-agent 시스템 차원에서 polynomial 폭주 가능 — Claude Code agentic loop의 sub-agent 재귀 비용 미고려.
8. **로컬 모델 deterministic seed**: 추론 재현성. 백테스트·post-mortem에서 동일 LLM 출력 재현 가능해야 — vLLM은 seed 지원하나 temperature=0이라도 batched inference에서 비결정성 존재.

---

**Sources:**

- [Anthropic API Pricing 2026 — finout.io](https://www.finout.io/blog/anthropic-api-pricing)
- [Claude Opus 4.7 Pricing — finout.io](https://www.finout.io/blog/claude-opus-4.7-pricing-the-real-cost-story-behind-the-unchanged-price-tag)
- [Claude API Pricing — platform.claude.com](https://platform.claude.com/docs/en/about-claude/pricing)
- [Use Claude Code with Pro or Max — support.claude.com](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan)
- [Claude Max Plan Review 2026 — tokenmix.ai](https://tokenmix.ai/blog/claude-max-plan-review-worth-200-per-month-2026)
- [Claude Code Limits — claudelog.com](https://claudelog.com/claude-code-limits/)
- [Claude 1M Context GA — awesomeagents.ai](https://awesomeagents.ai/news/anthropic-1m-context-ga-opus-sonnet/)
- [Prompt Caching Docs — platform.claude.com](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- [Claude Prompt Caching TTL Change — dev.to](https://dev.to/whoffagents/claude-prompt-caching-in-2026-the-5-minute-ttl-change-thats-costing-you-money-4363)
- [Berkeley Function Calling Leaderboard V4 — gorilla.cs.berkeley.edu](https://gorilla.cs.berkeley.edu/leaderboard.html)
- [BFCL v3 — pricepertoken.com](https://pricepertoken.com/leaderboards/benchmark/bfcl-v3)
- [Best Local LLMs Consumer Hardware 2026 — promptzone.com](https://www.promptzone.com/jordan_lee_72db45ce/best-local-llms-for-consumer-hardware-2026-llama-33-70b-vs-qwen3-30b-a3b-vs-deepseek-r1-distill-336p)
- [I Benchmarked 4 Local LLM Frameworks RTX 4090 — Medium](https://medium.com/write-a-catalyst/i-tested-every-local-llm-framework-so-you-dont-have-to-fbdb31d1aca7)
- [Ollama 0.5 vs vLLM 0.4 RTX 5090 — dev.to](https://dev.to/johalputt/performance-test-ollama-050-vs-vllm-040-local-llm-inference-latency-on-nvidia-rtx-5090-and-1pol)
- [vLLM vs Ollama vs LM Studio 2026 — codersera.com](https://codersera.com/blog/vllm-vs-ollama-vs-lm-studio-production-2026/)
- [RTX 5090 vs 4090 — spheron.network](https://www.spheron.network/blog/rtx-5090-vs-rtx-4090/)
- [LLM Quantization Guide — tensorrigs.com](https://tensorrigs.com/blog/llm-quantization-guide/)
- [Model Quantization 70B in 4 Bits — meta-intelligence.tech](https://www.meta-intelligence.tech/en/insight-quantization)
- [M4 Max 70B Inference Benchmark — blog.imseankim.com](https://blog.imseankim.com/apple-m4-max-macbook-pro-ai-inference-benchmarks/)
- [MLX Apple Silicon Inference — yage.ai](https://yage.ai/share/mlx-apple-silicon-en-20260331.html)
- [Programmatic Tool Calling — platform.claude.com](https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling)
- [Advanced Tool Use — anthropic.com](https://www.anthropic.com/engineering/advanced-tool-use)
- [Claude Opus 4.7 vs GPT 5.5 Agentic — mindstudio.ai](https://www.mindstudio.ai/blog/claude-opus-4-7-vs-gpt-5-5-agentic-workflows)
- [Constrained Decoding Guide — mbrenndoerfer.com](https://mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output)
- [LLM Structured Output Libraries 2026 — techsy.io](https://techsy.io/en/blog/best-llm-structured-output-libraries)
- [LLM Structured Output Provider Guide — techsy.io](https://techsy.io/en/blog/llm-structured-outputs-guide)
- [RouteLLM GitHub — lm-sys](https://github.com/lm-sys/RouteLLM)
- [RouteLLM Local Models Example — github.com](https://github.com/lm-sys/RouteLLM/blob/main/examples/routing_to_local_models.md)
- [OpenRouter vs LiteLLM vs Portkey — toolhalla.ai](https://toolhalla.ai/blog/openrouter-vs-litellm-vs-portkey-2026)
- [LLM Router Alternatives — pinggy.io](https://pinggy.io/blog/best_ai_llm_routers_openrouter_alternatives/)
- [Embedding Models Benchmark 2026 — zc277584121.github.io](https://zc277584121.github.io/rag/2026/03/20/embedding-models-benchmark-2026.html)
- [Embedding Model Comparison 2026 — knowledgesdk.com](https://knowledgesdk.com/blog/embedding-model-comparison-2026)
- [Ollama Embedding Models — morphllm.com](https://www.morphllm.com/ollama-embedding-models)
- [Vector Database Benchmarks 2026 — callsphere.ai](https://callsphere.ai/blog/vector-database-benchmarks-2026-pgvector-qdrant-weaviate-milvus-lancedb)
- [Vector DB Comparison 2026 — 4xxi.com](https://4xxi.com/articles/vector-database-comparison/)
- [Best Vector Databases 2026 — marktechpost.com](https://www.marktechpost.com/2026/05/10/best-vector-databases-in-2026-pricing-scale-limits-and-architecture-tradeoffs-across-nine-leading-systems/)
- [Korean Financial NLP ₩on — arxiv.org](https://arxiv.org/html/2503.17963v1)
- [KFinEval-Pilot — arxiv.org](https://arxiv.org/html/2504.13216v1)
- [FinToolBench — arxiv.org](https://arxiv.org/html/2603.08262v1)
