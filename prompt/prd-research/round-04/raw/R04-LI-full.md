---
id: R04-LI-full
round: 4
teammate: LI
axis_id: X
axis_name: LLM Integration Specialist 전체 raw (Branch 3.1 Multi-LLM CLI + Branch 3.2 Anthropic + 로컬 LLM)
canonical_axis: subscription-cli-catalog  # 다축
kind: raw
raw_full: true
agent_id: aa17c7160793eb51e
agent_duration_ms: 242223
agent_output_tokens: 62321
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  사용자 합의 제약 (OpenAI/Gemini API key 금지, 구독 CLI 호출만) 하에 LLM 통합 평가.
  Subscription CLI catalog (2026-05 현실) + Multi-LLM CLI 우회 vs Anthropic + 로컬 LLM 비교 +
  Gemini ToS 위반 escalation + LLM 역할 매핑.
sources:
  - "Codex plugin for Claude Code (openai/codex-plugin-cc)"
  - "OpenAI Codex CLI 인증 문서"
  - "Codex with ChatGPT plan"
  - "Gemini CLI ToS — third-party 우회 위반 명시"
  - "Gemini CLI 우회 enforcement 사례 (2026)"
  - "Anthropic 의 third-party Claude OAuth 차단 정책 (2026-04-04)"
  - "Gemini CLI subagent in Claude Code 튜토리얼"
  - "Codex vs Claude Code 2026 비교"
linked:
  - R03-VQ-A6-judge-bias-controls
  - R02-LM-A2-local-llm-inference
  - R02-LM-A3-local-llm-models
  - R02-LM-A4-tool-calling-paradigms
  - R02-LM-A6-model-routing
saas_flag: false
unresolved:
  - "LI-PL-1 Vertex AI API key 합법 경로 비용 모델 (사용자 의지 변경 시)"
  - "LI-PL-2 OpenAI codex-plugin-cc ChatGPT 구독 burn rate 실측"
  - "LI-PL-3 Qwen3-32B Q5_K_M vs Q4_K_M 본 도메인 회귀 테스트"
  - "LI-PL-4 vLLM 멀티 모델 swap latency 측정 (24GB)"
  - "LI-PL-5 Anthropic 의 codex-plugin-cc 호환성 향후 정책 (역방향 차단)"
  - "LI-PL-6 로컬 LLM tool calling 정확도 자체 측정 (XGrammar+Qwen3, BFCL v4)"
  - "LI-PL-7 Llama 3.1 70B vs Qwen3 72B (multi-judge 2nd family 선택)"
  - "LI-PL-8 Langfuse self-host 에서 Claude Code + Codex CLI + Ollama 3채널 통합 추적"
  - "LI-PL-9 Gemini 차단 결정 정기 재검토 (Google 정책 변경 모니터링, 분기별)"
critical_finding: |
  Gemini CLI oauth-personal 우회 = Google 2026-04 ToS 위반 (계정 정지 enforcement 활성).
  사용자 의지 (OpenAI/Gemini 모두 구독 CLI 호출) 그대로 수용 시 Google AI Pro 계정 정지 위험.
  사용자 escalation 결과: 옵션 A 채택 (Codex add-on, Gemini 차단, round-05 Vertex AI 의지 변경 검토).
notes: |
  Compressed retry (first attempt 595s timeout). Max 600 lines, WebSearch 8 calls.
  본 raw = agent 회신 verbatim. 핵심 발견: Codex 공식 통합 OK, Gemini ToS 차단 필요.
---

# Round-04 / LI — LLM Integration (compressed retry)

## 0. 사용자 제약 재확인 (load-bearing constraint)

> **사용자 합의 (불변)**: OpenAI 와 Gemini 의 **API key 직접 호출은 [LOCAL-BLOCKED]**. 사용자는 본인의 ChatGPT 구독 계정 + Google AI Pro 구독 계정을 이미 보유 중이며, 추가 API 결제 의사 없음. 따라서 LLM 통합은 **(a) 구독 계정을 사용하는 외부 CLI 를 Claude Code 가 우회 호출**하거나 **(b) Anthropic 단일 벤더 + 로컬 LLM 보조** 두 경로 중 하나여야 함. Anthropic Claude Code 는 본 시스템의 호스트 CLI 이므로 별도 평가 대상이 아님 (이미 [LOCAL-PARTIAL] 즉 사용자 구독 호출).

본 차수는 이 단일 제약을 통과하는 두 분기 (3.1 / 3.2) 를 **2026-05 현실** 기준으로 평가하고 권장안을 보고한다.

---

## 1. Subscription CLI 카탈로그 (2026-05 현실)

| CLI | 벤더 | 구독 인증 메커니즘 | Headless / 외부 호출 | 2026-05 상태 |
|---|---|---|---|---|
| **Claude Code** | Anthropic | OAuth + local token cache (`~/.claude/`) | 호스트 본체 — 외부 호출 대상 아님 | 본 시스템 |
| **OpenAI Codex CLI** | OpenAI | `codex login` → ChatGPT Plus/Pro/Business 계정 OAuth, device-code 대안 (`codex login --device-auth`) | bash invocation OK, **`codex-plugin-cc` 공식 플러그인 존재** | **공식 통합 채널 가동** |
| **Gemini CLI** | Google | `oauth-personal` (브라우저 OAuth, Google AI Pro/Ultra) | bash invocation 기술적으로 가능 | **ToS 위반 — 2026-04 기준 third-party 호출 BAN 사례 발생** |
| **aider** | OSS | 본 시스템과 무관 (자체 API key 요구) | — | 본 제약에서 [LOCAL-BLOCKED] |
| **continue.dev** | OSS | IDE plugin, 구독 인증 없음 | — | 동일 |
| **OpenClaw / NanoClaw / OpenCode** | 3rd party | Claude OAuth 토큰 재사용 | — | **2026-04-04 Anthropic ToS 강제로 차단** (반면교사 사례) |
| **Antigravity (Google)** | Google | Google AI subscription | — | 2026 Google 측 ToS 단속 케이스 |

핵심 비대칭:
- **OpenAI** 는 2026-03~04 에 codex-plugin-cc 를 공식 릴리스하며 Claude Code 와의 cross-CLI 우회를 **공식 권장**.
- **Google** 은 같은 시기 third-party 도구의 Gemini OAuth 재사용을 **명시적 ToS 위반**으로 선언, 계정 정지 enforcement 진행 중.
- **Anthropic** 자신은 제3자 도구의 Claude OAuth 재사용을 차단 (2026-04-04) — 즉 본 시스템에서 Claude Code 는 호스트이지 게스트가 아님.

---

## 2. Branch 3.1 — Multi-LLM CLI 우회 (구독 계정 인증)

### 2.1 관점

"Claude Code 가 마스터 오케스트레이터로서 OpenAI Codex CLI 와 Gemini CLI 를 bash subprocess 또는 공식 플러그인으로 호출. 각 LLM 의 구독 인증은 해당 CLI 의 local token cache 가 담당. Claude Code 는 task 분배·결과 회수·SOT 갱신만 담당."

### 2.2 메커니즘 3종

**M1. 공식 플러그인 (Codex 전용)**
```
사용자 → Claude Code session
       → /codex:review, /codex:rescue, /codex:adversarial-review
       → codex-plugin-cc → 로컬 Codex CLI binary
       → ChatGPT 구독 OAuth token (~/.codex/) 자동 사용
       → OpenAI Codex 서버 → 결과 반환
       → Claude Code SOT 기록
```
인증: `codex login` 1회로 ChatGPT 구독 OAuth 연동. API key 불필요. **사용자 제약 100% 충족.**

**M2. Bash subprocess (Gemini)**
```
Claude Code → @gemini-analyzer subagent (.claude/agents/)
            → Bash("gemini -p '<prompt>' --yolo")
            → Gemini CLI OAuth-personal cache 사용
            → Gemini 서버 → stdout 반환
            → Claude Code 파싱 → SOT
```
인증: `gemini auth login` 1회. **그러나 2026-05 시점 ToS 위반** — 계정 정지 위험.

**M3. MCP 우회**
이론상 OpenAI/Google 이 stdio MCP 서버를 제공하면 Claude Code 가 mcp tool 로 호출 가능. 현재 두 벤더 모두 구독-인증 stdio MCP 서버 미제공. **현실 불가.**

### 2.3 현실 평가 (2026-05)

| 메커니즘 | OpenAI | Google | 비고 |
|---|---|---|---|
| 공식 플러그인 (M1) | **OK** (codex-plugin-cc, 2026-03 릴리스) | **없음** | 본 시스템에 직결 |
| Bash subprocess (M2) | OK (Codex CLI 단독) | **ToS 위반** | Google 측 enforcement 활성 |
| MCP 우회 (M3) | 미제공 | 미제공 | 양 벤더 모두 |

→ **OpenAI Codex 만 구독 인증으로 우회 호출 가능. Gemini 는 구독 인증 우회 자체가 정책 위반.**

### 2.4 강점

1. 사용자 제약 완전 충족 — 추가 API 결제 0원, 기존 ChatGPT 구독만 사용
2. Claude Code 가 본 시스템 헌법·hook·SOT 를 그대로 보존하면서 OpenAI 의 GPT-5.4 / Codex 모델을 secondary opinion 으로 호출 가능
3. 공식 플러그인이라 OpenAI 가 향후 schema/모델 변경 시 유지보수 책임 부담
4. `codex:adversarial-review` 가 LLM-as-Judge 의 self-preference bias 통제 (Anthropic generator + OpenAI judge = family 분리, R03-VQ-A6 §1 자동 충족)
5. 트레이딩 도메인에서 multi-vendor 검증 → BR-4/BR-5 단계 위험 감소 (한 벤더 환각이 다른 벤더에서 캐치될 확률 ↑)

### 2.5 한계

1. **Gemini 통합은 본 분기 내에서 불가능** (ToS 위반 + 계정 정지 위험) — Branch 3.1 은 실질적으로 "Anthropic + OpenAI" 2-벤더 분기로 축소됨
2. codex-plugin-cc 사용량이 ChatGPT 구독 한도 (Plus: 5x, Pro: 10x 2026-05까지) 를 소비 — 트레이딩 워크플로우의 24/7 운영시 부족 가능
3. 두 벤더 모두 클라우드 의존 → 네트워크 장애·rate limit 시 트레이딩 결정 지연 (BR-4 task 의 HITL latency budget 위반 가능)
4. 두 CLI 모두 별도 로그·관측성 → SOT 통합 추적 어려움 (Langfuse self-host 가 두 CLI 모두 hook 해야 함)
5. OpenAI 가 추후 codex-plugin-cc 정책 변경 시 본 시스템 의존성 깨짐 (Anthropic 의 2026-04 정책 변경이 선례)

---

## 3. Branch 3.2 — Anthropic-only + Local LLM 보조

### 3.1 관점

"Claude Code (사용자 구독) 만 외부 LLM. 나머지는 모두 로컬. Qwen3-32B 가 Judge layer, Llama 3.1 70B 가 multi-judge 보강 + 분류 task. 외부 API 0건."

### 3.2 메커니즘

```
Claude Code (Anthropic 구독)  [LOCAL-PARTIAL]
    │
    ├── primary reasoning / tool use / orchestration
    │
    ├── @judge-qwen3 (subagent)
    │   → Bash("ollama run qwen3:32b -p '<rubric+output>'")
    │   → V4 judge layer (R03-VQ-A6)
    │
    ├── @judge-llama (subagent, multi-judge only)
    │   → Bash("ollama run llama3.1:70b -p ...")
    │   → multi-judge κ 계산 (BR-4/5 task)
    │
    └── @classify-llama (대량 분류 task)
        → vLLM endpoint (localhost:8000) → 35x throughput
```

인증: Anthropic OAuth 1건. 로컬 LLM 인증 불필요. **사용자 제약 100% 충족.**

### 3.3 HW 가정 (R02-LM-A2)

- RTX 5090 32GB: Qwen3-32B 4bit + Llama 3.1 70B Q4 직렬화 가능
- 또는 M4 Max 64GB: MLX 백엔드 8~20 tok/s
- Multi-judge 시 한 모델씩 swap (24GB 가정에서) — sampling rate 조정으로 흡수

### 3.4 강점

1. 사용자 제약 100% 충족 + **벤더 의존성 1개로 축소** (Anthropic only) — Google/OpenAI 정책 변경 영향 0
2. Judge layer 가 family 분리 자동 충족 (Anthropic generator + Qwen3/Llama judge) — R03-VQ-A6 §1 의 self-preference bias 회피
3. 로컬 LLM 이라 rate limit 없음 → 24/7 트레이딩에서 지속 호출 가능, BR-4 HITL latency budget 안전
4. 시크릿/계정 데이터 외부 유출 0 (Qwen3 가 portfolio context 처리해도 로컬 GPU 에서 종결)
5. vLLM PagedAttention 으로 35x throughput → 다수 ticker 병렬 분류·요약 가능

### 3.5 한계

1. HW 투자 필요 (RTX 5090 32GB ≈ ₩3M, 또는 M4 Max 64GB ≈ ₩5M+) — 초기 비용 큼
2. Qwen3-32B Q4 가 reasoning 측면에서 Claude Opus 대비 열위 (financial reasoning 에서 Q5_K_M 이상 권장, R02-LM-A2 §양자화)
3. Multi-judge 직렬화로 V4 layer latency 증가 (24GB 가정) — BR-3 미만 task 만 적용 권장
4. Tool calling 정확도가 vLLM+XGrammar 적용해도 cloud 의 70~80% 수준 (R02-LM-A4)
5. 모델 업데이트 책임이 사용자 (Ollama 풀, 양자화 검증, 회귀 테스트) — Anthropic 단일 벤더와 달리 자체 운영 부담

---

## 4. Branch 3.1 vs 3.2 비교

### 4.1 사용자 의지 부합 평가

| 차원 | 3.1 | 3.2 |
|---|---|---|
| API key 0건 | OK (Codex 만, Gemini 제외) | OK |
| 기존 구독만 사용 | OK | OK (Anthropic 만) |
| 멀티 벤더 검증 | 부분 (Anthropic+OpenAI) | 별도 (Anthropic+local family 분리) |
| 사용자 의지 정합도 | **부분 충족** — "OpenAI/Gemini 모두" 의지에서 Gemini 누락 | **완전 충족** — 단일 외부 벤더, 나머지 로컬 |

### 4.2 현실적 작동 가능성

| 항목 | Branch 3.1 | Branch 3.2 |
|---|---|---|
| OpenAI Codex 호출 | OK (codex-plugin-cc 공식) | N/A |
| Gemini 호출 | **불가 (ToS 위반, 2026-05)** | N/A |
| HW 추가 비용 | 0 | ₩3-5M 초기 |
| 운영 복잡도 | 중 (2 외부 + 1 호스트 CLI) | 중-고 (vLLM/Ollama 운영) |
| 24/7 가용성 | 클라우드 rate limit 의존 | 로컬 GPU 가동률만 의존 |
| ToS 리스크 | 중 (OpenAI 정책 변경 가능성) | 낮음 (Anthropic 1건) |
| Judge family 분리 | OK (Claude vs GPT) | OK (Claude vs Qwen3/Llama) |
| Tool calling 정확도 | 고 (cloud-grade) | 중-고 (XGrammar 보정 후) |
| 시크릿 외부 노출 | 두 벤더 모두 | Anthropic 만 |
| 본 PRD 절대기준 1 (품질) | 고 | 중-고 (양자화 손실 트레이드오프) |

### 4.3 권장 (현실해)

> **권장: Branch 3.2 를 default, Branch 3.1 (OpenAI 부분) 을 optional add-on 으로 채택.**

근거:
1. **Gemini 통합은 본 round 시점 (2026-05) 에 사실상 불가능** — Google ToS 위반으로 사용자의 Google AI Pro 계정 정지 위험. 사용자 의지를 그대로 받아들이면 사용자 자산을 위험에 노출시킴. 안전을 위해 차단 결정 보고 필요.
2. **OpenAI Codex 는 안전하게 통합 가능**하지만 본 시스템 헌법 (단일 SOT, hook 무결성, 24/7 트레이딩 latency) 관점에서 secondary opinion / adversarial review 역할로 제한하는 것이 안전.
3. **로컬 LLM 이 V4 judge layer 의 family 분리 요구 (R03-VQ-A6)** 를 가장 깔끔하게 충족 — Qwen3-32B 는 Anthropic family 와 완전 분리.
4. 트레이딩 도메인에서 외부 의존성 최소화가 작동 신뢰성·운영 비용·시크릿 보호 모두에 유리.

### 4.4 Escalation 옵션 (사용자 결정 필요)

사용자에게 다음 중 선택 요청:

**옵션 A**: Branch 3.2 default + Branch 3.1 의 Codex 만 추가 (Gemini 제외).
- 추가 결제: 0원 (Codex 는 기존 ChatGPT 구독)
- 리스크: 낮음
- 사용자 의지 충족도: **OpenAI 충족, Gemini 미충족** (대신 Qwen3+Llama 로 multi-vendor 효과 보완)

**옵션 B**: Branch 3.2 only (Anthropic + 로컬만).
- 추가 결제: HW 투자 ₩3-5M 1회
- 리스크: 최저
- 사용자 의지 충족도: "OpenAI/Gemini 모두 미사용" 으로 의지 자체 변경

**옵션 C**: Gemini 부분만 round-05 로 deferred + Vertex AI API key 허용 의지 변경 검토.
- Gemini CLI OAuth 우회는 ToS 위반이므로, 사용자가 정말 Gemini 모델을 사용하려면 Vertex AI API key (사용량 과금) 가 유일한 합법 경로.
- 사용자가 이 변경 의지 가지면 round-05 에서 Vertex AI 통합 평가.

**옵션 D**: Gemini CLI 우회를 ToS 리스크 인지 후 강행 (비추천, 보고만).
- 계정 정지 시 Google AI Pro 구독 + 연관 Google 자산 모두 영향
- 권장하지 않음. 사용자 명시 의지가 있을 때만 round-05 검토.

---

## 5. 각 LLM 역할 매핑 (본 도메인 — KR+US 트레이딩 워크플로우)

| LLM | 역할 | 호출 방식 | LOCAL 태그 |
|---|---|---|---|
| Claude Opus (host) | Orchestrator, primary reasoning, tool use, SOT writer | Claude Code CLI (구독) | [LOCAL-PARTIAL] |
| Claude Sonnet | 대량 subagent task (translator, classifier) | Claude Code subagent (구독) | [LOCAL-PARTIAL] |
| GPT-5.4 / Codex (3.1 채택 시) | Adversarial code review, second-opinion strategy review, BR-5 주문 직전 sanity check | `codex-plugin-cc` (ChatGPT 구독) | [LOCAL-PARTIAL] |
| **Qwen3-32B (local)** | **V4 Judge — pACS scoring, length/position-normalized** | Ollama / vLLM | [LOCAL-OK] |
| **Llama 3.1 70B (local)** | **V4 Multi-judge 두번째 family (BR-4/5 의무)**, 대량 ticker 분류 | Ollama / vLLM | [LOCAL-OK] |
| Voyage embedding (optional) | RAG / semantic search | API (필요 시 별도 의지 확인) | [LOCAL-BLOCKED] |
| **Gemini (3.1 부분)** | **사용 불가 (ToS 위반)** | — | [LOCAL-BLOCKED-POLICY] |

### 호출 빈도 추정 (24h 트레이딩 1일)

| LLM | 호출/일 | 비고 |
|---|---|---|
| Claude Opus | 100~300 | orchestration, BR-4/5 결정 |
| Claude Sonnet | 500~2000 | translator, classifier subagent |
| Codex (옵션 A) | 10~50 | adversarial review 만 |
| Qwen3-32B | 200~800 | 거의 모든 task 의 V4 judge |
| Llama 3.1 70B | 50~200 | BR-4/5 만 multi-judge |

→ Codex 사용량은 ChatGPT Plus 한도 (5x 기본) 내 충분히 안전. 옵션 A 권장 시 추가 비용 0원.

---

## 6. 본 PRD 입력 (§8 / §13 권장)

### §8 (Verification Layer) 입력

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

### §13 (Outbound 인증) 입력

```yaml
llm_auth:
  anthropic_claude_code:
    method: oauth_subscription
    storage: ~/.claude/
    backup: sops + age YubiKey 2부 (04-24)
  openai_codex:                     # 옵션 A 채택 시
    method: codex_login_chatgpt
    storage: ~/.codex/
    api_key: forbidden              # 사용자 제약
  google_gemini:
    status: BLOCKED                 # ToS 위반, round-05 escalation
    reason: oauth-personal 우회는 ToS 위반 (2026-04 enforcement)
  local_llm:
    auth: none
    runtime: ollama + vllm
    secret_exposure: 0
```

---

## 7. 파킹 로트 (round-05 / 추가 조사)

| ID | 항목 | 우선순위 |
|---|---|---|
| LI-PL-1 | Vertex AI API key 합법 경로 비용 모델 (사용자 의지 변경 시) | High (사용자 결정 의존) |
| LI-PL-2 | OpenAI codex-plugin-cc 의 ChatGPT 구독 사용량 burn rate 실측 | High (옵션 A 채택 시) |
| LI-PL-3 | Qwen3-32B Q5_K_M vs Q4_K_M 본 도메인 회귀 테스트 (financial reasoning) | High |
| LI-PL-4 | vLLM 멀티 모델 swap latency 측정 (24GB 환경) | Med |
| LI-PL-5 | Anthropic 의 codex-plugin-cc 호환성 향후 정책 (역방향 차단 가능성) | Med |
| LI-PL-6 | 로컬 LLM tool calling 정확도 자체 측정 (XGrammar+Qwen3, BFCL v4 agentic) | Med |
| LI-PL-7 | Llama 3.1 70B vs Qwen3 72B (multi-judge 2nd family 선택) | Med |
| LI-PL-8 | Langfuse self-host 에서 Claude Code + Codex CLI + Ollama 3채널 통합 추적 | Med |
| LI-PL-9 | Gemini 차단 결정 정기 재검토 (Google 정책 변경 모니터링, 분기별) | Low |

---

## 8. 결론 (3줄 요약)

1. **OpenAI Codex 는 구독 인증으로 우회 호출 가능** (codex-plugin-cc 공식, 2026-03 릴리스). 사용자 제약 충족.
2. **Gemini 는 구독 인증 우회가 ToS 위반** (2026-04 Google enforcement). 사용자 의지 그대로 수용 시 계정 정지 위험 — **차단 결정 보고 + 사용자 escalation 필요**.
3. **권장**: Branch 3.2 (Anthropic + 로컬 LLM) 를 default, Branch 3.1 의 Codex 부분만 옵션 A 로 add-on. Gemini 는 round-05 deferred + Vertex AI API key 허용 의지 변경 검토.

Sources:
- [Codex plugin for Claude Code (OpenAI 공식 repo)](https://github.com/openai/codex-plugin-cc)
- [OpenAI Codex CLI 인증 문서](https://developers.openai.com/codex/auth)
- [Codex with ChatGPT plan](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)
- [Gemini CLI ToS - third-party 우회 위반 명시](https://geminicli.com/docs/resources/tos-privacy/)
- [Gemini CLI 우회 enforcement 사례 (2026)](https://discuss.ai.google.dev/t/urgent-mass-403-tos-bans-on-gemini-api-antigravity-for-open-source-cli-users-paid-tier/124508)
- [Anthropic 의 third-party Claude OAuth 차단 정책 (2026-04-04)](https://kersai.com/anthropic-killed-third-party-claude-access-heres-every-workaround-that-still-works/)
- [Gemini CLI subagent in Claude Code 튜토리얼 (기술적 메커니즘 참고)](https://egghead.io/create-a-gemini-cli-powered-subagent-in-claude-code~adkge)
- [Codex vs Claude Code 2026 비교](https://www.morphllm.com/comparisons/codex-vs-claude-code)
