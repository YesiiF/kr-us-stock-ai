---
id: R02-LM-A1-claude-pricing
round: 2
teammate: LM
axis_id: A1
axis_name: Claude 모델군 단가·한도·1M context
canonical_axis: model-pricing
kind: digest
created_at: 2026-05-17
source_question: |
  Opus 4.7 / Sonnet 4.6 / Haiku 4.5 단가, Claude Code Max 5x/20x 한도, 1M context 조건.
  1차 미해결 #1 (Max 한도) + #2 (API 단가) 검증.
sources:
  - https://www.finout.io/blog/anthropic-api-pricing
  - https://www.finout.io/blog/claude-opus-4.7-pricing-the-real-cost-story-behind-the-unchanged-price-tag
  - https://platform.claude.com/docs/en/about-claude/pricing
  - https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-or-max-plan
  - https://tokenmix.ai/blog/claude-max-plan-review-worth-200-per-month-2026
  - https://claudelog.com/claude-code-limits/
  - https://awesomeagents.ai/news/anthropic-1m-context-ga-opus-sonnet/
linked:
  - R02-LM-full
  - R01-SS-A1-token-efficiency
extracted_from: R02-LM-full
extracts_sections: ["§A Claude 모델군"]
tradeoffs:
  - "Cloud-First: 압도적 품질·tool use 신뢰도 vs Local-LLM-Friendly: 비용·프라이버시·rate limit 노출"
choices_count: 3  # Opus / Sonnet / Haiku
status: final
confidence: medium  # 단가 다수 출처 합의이나 공식 page 직접 검증 권고
unresolved:
  - "공식 platform.claude.com/pricing 페이지 직접 검증 (Opus 4.5 시절 $15/$75 → Opus 4.6에서 $5/$25 인하 해석 가능성)"
saas_flag: true
notes: |
  1차 #1 부분 verified: Max 20x weekly Opus 24~40hr 추정 (3rd party 측정, 공식 미공개).
  1차 #2 부분 verified: 다수 출처 합의 단가, 공식 페이지 재확인 권고.
  결정적 PRD 함의: Max 20x = 일일 4~6hr Opus → 24시간 무인 자율매매에 부족 → API key 병용 or 로컬 LLM 분담 필수.
---

# R02-LM-A1: Claude 모델군 단가·한도

## 실측치 (2026-05 다수 출처 합의)

| 모델 | input $/MTok | output $/MTok | context | 비고 |
|---|---|---|---|---|
| Opus 4.7 | $5 | $25 | 200K 기본 / 1M (4.6+ default) | 2026-04-16 release, 이미지 2576px 지원 |
| Sonnet 4.6 | $3 | $15 | 200K / 1M | 출력 32K cap |
| Haiku 4.5 | $1 | $5 | 200K | — |

**(확인 필요)**: 공식 platform.claude.com/pricing 직접 검증 권고. Opus 4.5 시절 $15/$75 → Opus 4.6에서 $5/$25 인하 해석 가능성.

## 1M context (2026-03-13 GA)

- Opus 4.6 / Sonnet 4.6 1M context GA, **별도 surcharge 없이 standard rate**. Opus 4.7도 동일.
- 사용: `betas: ["context-1m-2025-08-07"]` 또는 4.6+ default. Tier 4 이상 계정 권장.
- 출력 한계: Sonnet 32K, Opus 64K.
- needle-in-haystack 800K 회수율 100%, soft 추론(cross-reference)은 32K 대비 ~10%p 하락.

## Claude Code Max 5x / 20x 한도 (1차 #1)

- Pro/Max = **5시간 sliding window + 주간 cap** dual quota.
- 2026 초 5시간 window 한도 2배 확장, weekly bucket 유지.
- $200/월 Max 20x ≈ **weekly Opus 24~40hr + Sonnet 240~480hr** (3rd party 측정).
- 5x ≈ 225 msg/5h, 20x ≈ 900 msg/5h.
- cache miss 폭주 시 1시간 만에 한도 소진 사례 다수.

## 6-field

**작동 원리**: Anthropic Messages API. 3-tier 모델 패밀리. Pro/Max = OAuth, API = key.

**전제 조건**: API 키 또는 Anthropic OAuth + 인터넷.

**트레이드오프**:
- Cloud-First: 압도적 품질·tool use 신뢰도.
- Local-LLM-Friendly: 비용·프라이버시·rate limit 노출.

**한계**: 한도는 "메시지 수"가 아닌 token bucket. prompt cache TTL 2026 초 60분→5분 단축으로 실효 비용 30~60% 증가 (whoffagents.dev.to).

**반증/실패**: 5x → 약 225 msg/5h, 20x → 약 900 msg/5h. cache miss 폭주 시 1시간만에 한도 소진.

**로컬 실행 태그**: **[LOCAL-BLOCKED]** + **SaaS-FLAG** — Anthropic 인프라 추론.

## PRD 함의 (결정적)

- **Max 20x는 24h 무인 자율매매에 부족** → Anthropic API key 보조 + LiteLLM self-host fallback 필수 명문화.
- 정량 비용 예측 시 cache hit ratio 50% + 5분 TTL 가정 (시세 1.5분 폴링과 자연 정합).
- 1M context는 별도 비용 없으나 출력 32K(Sonnet) / 64K(Opus) cap 유의.
