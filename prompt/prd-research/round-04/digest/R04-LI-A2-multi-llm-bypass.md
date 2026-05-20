---
id: R04-LI-A2-multi-llm-bypass
round: 4
teammate: LI
axis_id: A2
axis_name: Branch 3.1 Multi-LLM CLI 우회 (Codex 공식 / Gemini 차단)
canonical_axis: multi-llm-cli-bypass
kind: digest
extracted_from: R04-LI-full
extracts_sections: ["§2 Branch 3.1 — Multi-LLM CLI 우회"]
tradeoffs: ["사용자 제약 충족 (Codex OK) vs Gemini 정책 위험 (계정 정지)"]
choices_count: 3  # M1/M2/M3
created_at: 2026-05-19
status: final
confidence: high
source_question: "Claude Code 외부 CLI 우회 호출 메커니즘 3종 + 2026-05 현실 평가."
sources: []
linked: [R04-LI-full, R04-LI-A1-subscription-cli-catalog, R04-LI-A4-gemini-tos-escalation]
saas_flag: true
---

# LI A2 — Multi-LLM CLI 우회 (Branch 3.1)

## 3 메커니즘

### M1. 공식 플러그인 (Codex 전용)
```
Claude Code → /codex:review / /codex:rescue / /codex:adversarial-review
            → codex-plugin-cc → 로컬 Codex CLI
            → ChatGPT 구독 OAuth (~/.codex/)
            → OpenAI Codex 서버 → 결과
            → Claude Code SOT 기록
```
인증: `codex login` 1회. API key 불필요. **사용자 제약 100% 충족.**

### M2. Bash subprocess (Gemini)
```
Claude Code → @gemini-analyzer subagent
            → Bash("gemini -p '<prompt>' --yolo")
            → Gemini CLI oauth-personal cache
            → Gemini 서버 → stdout
```
인증: `gemini auth login` 1회. **2026-05 ToS 위반** — 계정 정지 위험.

### M3. MCP 우회
OpenAI/Google 이 구독 인증 stdio MCP server 제공 시 가능. **현재 두 벤더 미제공 → 현실 불가**.

## 2026-05 현실 평가

| 메커니즘 | OpenAI | Google |
|---|---|---|
| 공식 플러그인 (M1) | **OK** (codex-plugin-cc 2026-03) | **없음** |
| Bash subprocess (M2) | OK (Codex CLI 단독) | **ToS 위반** |
| MCP 우회 (M3) | 미제공 | 미제공 |

→ **OpenAI Codex 만 구독 인증 우회 OK. Gemini 는 정책 위반.**

## 5 강점 (Codex 만)

1. 사용자 제약 완전 충족 — 추가 API 결제 0원
2. Claude Code 시스템 헌법·hook·SOT 보존 + GPT-5.4/Codex secondary opinion
3. 공식 플러그인 → OpenAI 의 schema/모델 변경 시 OpenAI 유지보수 책임
4. **adversarial-review 가 self-preference bias 회피** (Anthropic generator + OpenAI judge = family 분리, R03-VQ-A6)
5. Multi-vendor 검증 → BR-4/5 위험 감소

## 5 한계

1. **Gemini 통합 불가** (ToS 위반) — Branch 3.1 이 사실상 "Anthropic + OpenAI" 2-벤더로 축소
2. codex-plugin-cc 사용량이 ChatGPT 구독 한도 (Plus 5x, Pro 10x) 소비 — 24/7 부족 가능
3. 두 벤더 클라우드 의존 → 네트워크/rate limit 시 BR-4 HITL latency budget 위반
4. 두 CLI 별도 로그 → SOT 통합 추적 어려움 (Langfuse 가 두 CLI hook)
5. OpenAI 향후 codex-plugin-cc 정책 변경 시 의존성 깨짐 (Anthropic 2026-04 선례)

## LOCAL 태그

- M1 Codex via codex-plugin-cc: [LOCAL-PARTIAL] (사용자 ChatGPT 구독)
- M2 Gemini bash subprocess: **[LOCAL-BLOCKED-POLICY]** (ToS 위반)
- M3 MCP 우회: 미제공
