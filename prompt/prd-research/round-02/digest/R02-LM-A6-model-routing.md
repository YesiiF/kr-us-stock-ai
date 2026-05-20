---
id: R02-LM-A6-model-routing
round: 2
teammate: LM
axis_id: A6
axis_name: 모델 라우팅 (RouteLLM/LiteLLM/Portkey/Martian, 3-tier mix)
canonical_axis: model-routing
kind: digest
created_at: 2026-05-17
source_question: |
  모델 라우팅 프레임워크 비교 + 3-tier mix (Opus/Sonnet/Haiku + Local) 일일 비용 정량.
  파킹로트 M1 (모델 라우팅 깊이).
sources:
  - https://github.com/lm-sys/RouteLLM
  - https://lmsys.org/blog/2024-07-01-routellm/
  - https://toolhalla.ai/blog/openrouter-vs-litellm-vs-portkey-2026
  - https://pinggy.io/blog/best_ai_llm_routers_openrouter_alternatives/
linked:
  - R02-LM-full
  - R02-LM-A1-claude-pricing
  - R02-AT-A2-planning-reflection  # M1 이론과 결합
extracted_from: R02-LM-full
extracts_sections: ["§F 모델 라우팅 정책 / 3-Tier 시뮬레이션"]
tradeoffs:
  - "Opus-only $21.55/일 vs Sonnet-only $12.93/일 vs **3-tier mix $5.50/일** vs Local-heavy $1.62/일"
choices_count: 4  # RouteLLM / Martian / Portkey / LiteLLM
status: final
confidence: medium  # 비용 견적 가정 의존 (cache hit 50%, parallel 1.5×)
unresolved: []
saas_flag: true
notes: |
  파킹로트 M1 verified: 3-tier mix가 비용·신뢰도 최적 frontier.
  LiteLLM self-host = [LOCAL-OK]. Martian = [LOCAL-BLOCKED] (SaaS only).
---

# R02-LM-A6: 모델 라우팅

## 프레임워크 비교

| 도구 | 방식 | 로컬 가능 |
|---|---|---|
| **RouteLLM** (lm-sys, OSS) | GPT-4 vs Mixtral 페어 사전학습 라우터. Local Llama-3 8B 라우터 가능 | **[LOCAL-OK]** |
| **Martian** | prompt-classifier 라우팅, SaaS endpoint | **[LOCAL-BLOCKED]** + SaaS-FLAG |
| **Portkey** | AI Gateway + 라우팅 + 캐시, SaaS 기본 + OSS self-host 일부 | [LOCAL-PARTIAL] |
| **LiteLLM** | 100% OSS self-host | **[LOCAL-OK]** |

## 3-Tier 일일 비용 시뮬레이션

### 가정 (한국+미국 일일 워크플로우)

| 단계 | 호출/일 | 입력 tok/호출 | 출력 tok/호출 | 적정 tier |
|---|---|---|---|---|
| 시세 폴링·분류 | 480 (1.5분 × 12h) | 2,000 | 200 | Haiku/Local |
| 뉴스 요약 | 120 (5분 × 10h) | 4,000 | 500 | Sonnet/Local 70B |
| 종목 deep-dive | 30 | 30,000 (cache 포함) | 3,000 | Opus |
| 매매 의사결정 | 20 | 50,000 | 2,000 | Opus |
| 일일 리포트 | 2 | 100,000 | 8,000 | Opus |
| **합계 입력** | | **2.93M tok** | | |
| **합계 출력** | | **0.276M tok** | | |

### 4-Scenario

| 시나리오 | 일일 USD | 지연 | 신뢰도 | 비고 |
|---|---|---|---|---|
| Opus-only | **$21.55** | 30~60s | ★★★★★ | Max 20x weekly cap 초과 위험 |
| Sonnet-only | **$12.93** | 10~30s | ★★★★ | Haiku 영역 낭비 |
| **3-tier mix** | **$5.50** | 5~30s | ★★★★ | **권장** (LiteLLM 필요) |
| Local-heavy (Qwen3 32B + Opus 5%) | **$1.62** | 가변 | ★★★ (BFCL 70%대) | RTX 4090/5090 + vLLM |

가정 한계: cache hit 50%, parallel tool 1.5×, 한국어 금융 jargon 로컬 -5~10%p penalty.

## 6-field

**작동 원리**: 입력 query → classifier가 tier 결정 → 적절 모델 디스패치. 결정 함수: 토큰 길이 / task 난이도 / 비용 임계 / 지연 예산 / fallback.

**전제 조건**: 라우팅 프레임워크 + 모델 endpoint 다중. classifier 자체 학습 또는 LLM judge.

**트레이드오프**:
- Cloud-First: Anthropic 자체 tier (Haiku/Sonnet/Opus) 활용으로 충분, LiteLLM 보조.
- Local-LLM-Friendly: LiteLLM self-host 필수, 로컬 LLM 분담.

**한계**: 라우터 자체 latency 50~200ms. 잘못 분류 시 비용·품질 손실 동시. Fallback chain 미설계 시 cascade 실패.

**반증/실패**: RouteLLM 논문 — GPT-4o 결과의 90% 달성 + 85% 자원 절감. 비용·품질 frontier 실재.

**로컬 실행 태그**:
- LiteLLM/RouteLLM: **[LOCAL-OK]**
- Martian: **[LOCAL-BLOCKED] + SaaS-FLAG**
- Portkey: **[LOCAL-PARTIAL]**

## PRD 함의 (결정적)

- **자율 매매 진입 게이트**: 3-tier mix = 비용·신뢰도 최적. Local-heavy는 비용 1/10이나 신뢰도 갭 (실 자금 단계 위험).
- **추천**: 페이퍼 = Local-heavy, 실 자금 = 3-tier mix + **Opus 의사결정 lock-in**.
- Max 20x 한도 단일점 의존 위험 → LiteLLM self-host + API key fallback PRD 명문화.

## Sources

- https://github.com/lm-sys/RouteLLM
- https://lmsys.org/blog/2024-07-01-routellm/
- https://toolhalla.ai/blog/openrouter-vs-litellm-vs-portkey-2026
