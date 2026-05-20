---
id: R02-LM-A2-local-llm-inference
round: 2
teammate: LM
axis_id: A2
axis_name: 로컬 LLM 추론 엔진 + 양자화 + HW 가능 모델
canonical_axis: local-llm-inference
kind: digest
created_at: 2026-05-17
source_question: |
  vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM 비교. Q4/Q5/AWQ/GPTQ 양자화 영향.
  가정용 HW (4090 24GB / 5090 32GB / M4 Max 64GB) 가능 모델 범위.
sources:
  - https://medium.com/write-a-catalyst/i-tested-every-local-llm-framework-so-you-dont-have-to-fbdb31d1aca7
  - https://dev.to/johalputt/performance-test-ollama-050-vs-vllm-040-local-llm-inference-latency-on-nvidia-rtx-5090-and-1pol
  - https://codersera.com/blog/vllm-vs-ollama-vs-lm-studio-production-2026/
  - https://www.spheron.network/blog/rtx-5090-vs-rtx-4090/
  - https://tensorrigs.com/blog/llm-quantization-guide/
  - https://blog.imseankim.com/apple-m4-max-macbook-pro-ai-inference-benchmarks/
linked:
  - R02-LM-full
extracted_from: R02-LM-full
extracts_sections: ["§B 로컬 LLM 추론 엔진"]
tradeoffs:
  - "vLLM 35× throughput (멀티 동시요청) vs llama.cpp 단일 사용자 운영 단순"
  - "Q4_K_M ~92% / Q5_K_M ~96% / Q8 ~99.5%"
choices_count: 6  # vLLM / llama.cpp / Ollama / LM Studio / MLX / TensorRT-LLM
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Llama 3.3 70B Q4 MMLU 7.8점 하락 (양자화 민감) — 금융 reasoning에는 Q5_K_M 이상 권장.
  Qwen 2.5 72B Q4는 1% 미만 손실 (양자화 강건).
---

# R02-LM-A2: 로컬 LLM 추론 엔진

## 엔진 비교

| 엔진 | 특성 | 대상 |
|---|---|---|
| **vLLM** | PagedAttention + continuous batching, 다중 동시요청 최적화. RTX 5090 P99 80ms vs Ollama 673ms | NVIDIA GPU, 멀티 워크플로우 |
| **llama.cpp** | C++ + GGUF + Metal/CUDA/CPU. 단일 사용자 친화 | cross-platform |
| **Ollama** | llama.cpp wrapper + 모델 관리 + REST API. +10~30% throughput 손실 | cross-platform, 편의 |
| **LM Studio** | GUI + llama.cpp/MLX backend | GUI 선호 |
| **MLX** | Apple Silicon 전용, unified memory. llama.cpp Metal 대비 +5~25% | Apple Silicon |
| **TensorRT-LLM** | NVIDIA 전용 컴파일 엔진. 최고 throughput, 운영 복잡 | 프로덕션 NVIDIA |

vLLM vs Ollama: **35× throughput** (vLLM 793 tok/s vs Ollama 41 tok/s, 멀티 동시요청).

## 양자화 영향

| 형식 | 품질 보존 | VRAM (70B) | 권장 |
|---|---|---|---|
| Q4_K_M | ~92% | ~40GB | 양자화 강건 모델만 |
| Q5_K_M | ~96% | ~50GB | **금융 reasoning 권장** |
| Q8_0 | ~99.5% | ~75GB | 최고 품질, VRAM 부담 |
| AWQ | GPTQ-INT4 대비 IFEval 약간 열위 | — | activation-aware |
| GPTQ | INT4 | — | layer-wise reconstruction |

**민감 모델**: Llama 3.3 70B Q4 MMLU 7.8점 하락. Q8조차 noticeable drift 보고.
**강건 모델**: Qwen 2.5 72B Q4에서 1% 미만 손실.

## 가정용 HW 범위

| HW | 가능 모델 | 비고 |
|---|---|---|
| RTX 4090 24GB | 8~13B FP16, 32B Q4_K_M, 70B Q2~Q3 | Llama 3.1 70B Q4 KV cache 부족 |
| RTX 5090 32GB | 70B Q4_K_M | 4090 대비 +67% throughput, 1024 batch=8에서 5841 tok/s |
| Mac M4 Max 64GB | Llama 3.3 70B Q4 8~20 tok/s (MLX) | 48GB usable for weights+KV |

## 6-field

**작동 원리**: 가중치 16bit → 4/5/8bit. Q4_K_M = mixed-precision GGUF, AWQ = activation-aware grouping, GPTQ = layer-wise reconstruction. vLLM은 PagedAttention + continuous batching.

**전제 조건**: vLLM/TRT-LLM = NVIDIA GPU, MLX = Apple Silicon, llama.cpp/Ollama = cross-platform.

**트레이드오프**:
- Cloud-First: 보조용으론 Ollama 충분.
- Local-LLM-Friendly: 단일 사용자 1~2 동시요청 = llama.cpp 단순. 24h 멀티 워크플로우 = vLLM 35× throughput.

**한계**: vLLM 1 모델 1 인스턴스 + 큰 VRAM. RTX 4090 24GB로 70B Q4 vLLM 적재 시 KV cache 여유 부족.

**반증/실패**: 멀티 유저 환경에서 Ollama choking (P99 673ms vs vLLM 80ms).

**로컬 실행 태그**: **[LOCAL-OK]** 전 항목.

## PRD 함의

- 페이퍼 단계: RTX 4090/5090 + vLLM + Qwen3 32B 또는 Llama 3.3 70B Q5.
- 단일 사용자 + 1~2 동시 = Ollama 충분, 멀티 워크플로우 = vLLM 필수.
- 금융 reasoning은 Q5_K_M 이상 (Q4는 양자화 민감 모델에서 위험).
