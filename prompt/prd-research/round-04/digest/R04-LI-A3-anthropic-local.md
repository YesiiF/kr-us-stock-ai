---
id: R04-LI-A3-anthropic-local
round: 4
teammate: LI
axis_id: A3
axis_name: Branch 3.2 Anthropic + 로컬 LLM 보조 (default 권장)
canonical_axis: local-llm-judge-role
kind: digest
extracted_from: R04-LI-full
extracts_sections: ["§3 Branch 3.2 — Anthropic-only + Local LLM 보조"]
tradeoffs: ["HW 투자 ₩3-5M vs 외부 의존 1 벤더로 축소 + ToS 안전"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "Branch 3.2 — Anthropic + Qwen3 + Llama 로컬 LLM 매핑 + HW 가정 + 강점/한계."
sources: []
linked: [R04-LI-full, R03-VQ-A6-judge-bias-controls, R02-LM-A2-local-llm-inference]
saas_flag: false
---

# LI A3 — Anthropic + 로컬 LLM 보조 (default)

## 관점

Claude Code (사용자 구독) 만 외부 LLM. 나머지 모두 로컬. Qwen3-32B = V4 Judge, Llama 3.1 70B = multi-judge + 분류.

## 메커니즘

```
Claude Code (Anthropic 구독)  [LOCAL-PARTIAL]
  ├── primary reasoning / tool use / orchestration
  ├── @judge-qwen3 → Bash("ollama run qwen3:32b -p '<rubric+output>'") [V4 judge R03-VQ-A6]
  ├── @judge-llama → Bash("ollama run llama3.1:70b -p ...") [multi-judge BR-4/5]
  └── @classify-llama → vLLM endpoint localhost:8000 (35x throughput, 대량 ticker)
```

인증: Anthropic OAuth 1건. 로컬 LLM 인증 불필요. **사용자 제약 100% 충족.**

## HW 가정 (R02-LM-A2)

- RTX 5090 32GB: Qwen3-32B 4bit + Llama 3.1 70B Q4 직렬화
- M4 Max 64GB: MLX 8~20 tok/s
- 24GB 가정: multi-judge swap (한 모델씩) + sampling rate 조정

## 5 강점

1. **사용자 제약 100% 충족 + 외부 의존 1 벤더 (Anthropic)** — Google/OpenAI 정책 변경 영향 0
2. **Judge layer family 분리 자동** (Anthropic generator + Qwen3/Llama judge, R03-VQ-A6 self-preference 회피)
3. **로컬 = rate limit 없음** → 24/7 트레이딩 BR-4 HITL latency budget 안전
4. **시크릿/portfolio context 외부 유출 0** (로컬 GPU 종결)
5. **vLLM PagedAttention 35x throughput** → 다수 ticker 병렬 분류·요약

## 5 한계

1. **HW 투자**: RTX 5090 32GB ≈ ₩3M, M4 Max 64GB ≈ ₩5M+
2. **Qwen3-32B Q4 reasoning 열위** vs Claude Opus (financial Q5_K_M 이상 권장)
3. **Multi-judge 직렬화 latency** (24GB 시) — BR-3 미만 task 한정
4. **Tool calling 정확도 ~70-80% of cloud** (XGrammar 보정 후, R02-LM-A4)
5. **모델 업데이트 책임 사용자** (Ollama pull / 양자화 검증 / 회귀 테스트)

## LOCAL 태그

- Claude Code (Anthropic): [LOCAL-PARTIAL] + [SaaS-FLAG]
- Qwen3-32B local: **[LOCAL-OK]**
- Llama 3.1 70B local: **[LOCAL-OK]**
- vLLM + XGrammar: [LOCAL-OK]
- Ollama: [LOCAL-OK]
