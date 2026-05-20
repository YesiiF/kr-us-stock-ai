---
id: R04-LI-A5-llm-role-mapping
round: 4
teammate: LI
axis_id: A5
axis_name: 각 LLM 역할 매핑 (per task per BR)
canonical_axis: llm-role-mapping-domain
kind: digest
extracted_from: R04-LI-full
extracts_sections: ["§5 각 LLM 역할 매핑", "§6 본 PRD 입력"]
tradeoffs: ["벤더 의존성 vs family 분리"]
choices_count: 0  # 매핑
created_at: 2026-05-19
status: final
confidence: high
source_question: "본 도메인 (KR+US EOD) 의 LLM 역할 분담 + 호출 빈도 + LOCAL 태그."
sources: []
linked: [R04-LI-full, R03-VQ-A6-judge-bias-controls, R03-OC-A1-orchestration-pattern]
saas_flag: false
---

# LI A5 — LLM 역할 매핑

| LLM | 역할 | 호출 방식 | LOCAL | 일일 호출 |
|---|---|---|---|---|
| Claude Opus (host) | Orchestrator + primary reasoning + tool use + SOT writer | Claude Code CLI (구독) | [LOCAL-PARTIAL] | 100~300 |
| Claude Sonnet | 대량 subagent (translator, classifier) | Claude Code subagent (구독) | [LOCAL-PARTIAL] | 500~2000 |
| GPT-5.4 / Codex (옵션 A 채택) | Adversarial code review + second-opinion + BR-5 sanity | codex-plugin-cc (ChatGPT 구독) | [LOCAL-PARTIAL] | 10~50 |
| **Qwen3-32B local** | **V4 Judge — pACS + length/position-normalized** | Ollama / vLLM | **[LOCAL-OK]** | 200~800 |
| **Llama 3.1 70B local** | **V4 Multi-judge 2nd family (BR-4/5 의무) + 대량 ticker 분류** | Ollama / vLLM | **[LOCAL-OK]** | 50~200 |
| Voyage embedding | RAG / semantic search (선택) | API | [LOCAL-BLOCKED] | — |
| **Gemini** | **사용 불가 (ToS 위반)** | — | **[LOCAL-BLOCKED-POLICY]** | 0 |

## 호출 빈도 추정 (24h 트레이딩)

- Codex 사용량 = ChatGPT Plus 한도 (5x 기본) 내 충분히 안전
- 옵션 A 채택 시 추가 비용 0원

## PRD §8 (Verification Layer) 입력

```yaml
verification:
  V4_judge:
    primary: qwen3-32b-local        # [LOCAL-OK], Anthropic family 분리
    multi_judge:
      enabled_for: [BR-4, BR-5]
      models:
        - qwen3-32b-local
        - llama3.1-70b-local        # [LOCAL-OK], 두번째 family
      kappa_threshold: 0.4
      on_below: hitl_escalation
    adversarial_review:             # 옵션 A 채택 시
      enabled_for: [BR-5]
      model: codex (gpt-5.4)        # [LOCAL-PARTIAL], ChatGPT 구독
      via: codex-plugin-cc
```

## PRD §13 (Outbound 인증) 입력

```yaml
llm_auth:
  anthropic_claude_code:
    method: oauth_subscription
    storage: ~/.claude/
    backup: sops + age YubiKey 2부 (R04-AI-A2)
  openai_codex:                     # 옵션 A 채택
    method: codex_login_chatgpt
    storage: ~/.codex/
    api_key: forbidden              # 사용자 제약
  google_gemini:
    status: BLOCKED                 # ToS 위반
    reason: oauth-personal 우회는 ToS 위반 (2026-04 enforcement)
  local_llm:
    auth: none
    runtime: ollama + vllm
    secret_exposure: 0
```
