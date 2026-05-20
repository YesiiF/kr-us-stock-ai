---
id: R02-LM-A7-prompt-caching
round: 2
teammate: LM
axis_id: A7
axis_name: Prompt caching 전략 (5분 TTL · 시세 정합성)
canonical_axis: prompt-caching
kind: digest
created_at: 2026-05-17
source_question: |
  Anthropic ephemeral cache 5분 TTL의 시세·뉴스 데이터와의 정합성. hit ratio 최적화.
sources:
  - https://platform.claude.com/docs/en/build-with-claude/prompt-caching
  - https://dev.to/whoffagents/claude-prompt-caching-in-2026-the-5-minute-ttl-change-thats-costing-you-money-4363
linked:
  - R02-LM-full
  - R02-LM-A1-claude-pricing
extracted_from: R02-LM-full
extracts_sections: ["§G Prompt Caching 전략"]
tradeoffs:
  - "5분 TTL = 시세 5분 폴링과 정합 vs 1시간 TTL은 2.0× write (30+ hit 시 break-even)"
choices_count: 2  # 5min ephemeral / 1hour
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  2026 초 TTL 60분→5분 단축으로 실효 운영 비용 30~60% 증가 (whoffagents.dev.to).
  로컬 vLLM은 별도 prefix cache 자동 적용 — cache_control 명시 불필요.
---

# R02-LM-A7: Prompt Caching

## 6-field

**작동 원리**
메시지·system·tools에 `cache_control: {type: "ephemeral"}` 마킹. 첫 요청 cache write (1.25× 기본 input), 5분 TTL 내 재요청은 cache read (0.10× = **90% 할인**). 1시간 TTL 옵션은 2.0× write.

**전제 조건**: Anthropic API only. 최소 cache block 1024 token (Sonnet/Opus).

**트레이드오프 (시세·뉴스 적합성)**:
- **시세 데이터**: 5분 TTL과 자연 정합 — 15분 lag 시세, 분봉 정리, 뉴스 요약 같은 short-lived context에 최적.
- **장기 context** (포트폴리오 prompt, 종목 가이드): 5분 TTL 너무 짧음. 1시간 옵션 사용 시 2.0× write이지만 30회 이상 hit 시 break-even.
- **hit ratio 측정**: response의 `usage.cache_read_input_tokens`. 최적화 = stable prefix(system + tool defs + 정적 context) 앞, dynamic 뒤.

**한계**:
- 2026 초 TTL 60→5분 단축이 운영 비용 30~60% 증가 (whoffagents.dev.to)
- 한국+미국 24h 워크플로우는 야간 시간대 cache evict 빈발

**반증/실패**: dev.to/stella_lin은 RAG context cache 활용으로 비용 90% 절감 사례. 반대로 whoffagents는 TTL 단축으로 비용 폭증 사례.

**로컬 실행 태그**: **[LOCAL-BLOCKED]** (Anthropic 기능). 로컬 vLLM은 별도 prefix cache 자동 적용 — `cache_control` 명시 불필요.

## PRD 함의

- 시세 폴링 주기를 **5분 이하**로 잠그면 prompt caching 효과 극대화 (1.5분 폴링과 자연 정합).
- 정적 context (system prompt + tool defs + 종목 메타데이터)를 앞에, dynamic data 뒤에 배치.
- 장기 context (1시간+)는 1시간 TTL 옵션 검토 (30+ hit 시 break-even).
- 로컬 모델 사용 시 cache_control 코드를 추상화 (adapter 패턴).

## Sources

- https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- https://dev.to/whoffagents/claude-prompt-caching-in-2026-the-5-minute-ttl-change-thats-costing-you-money-4363
