---
id: R04-LI-A1-subscription-cli-catalog
round: 4
teammate: LI
axis_id: A1
axis_name: Subscription CLI 카탈로그 (2026-05 현실)
canonical_axis: subscription-cli-catalog
kind: digest
extracted_from: R04-LI-full
extracts_sections: ["§1 Subscription CLI 카탈로그"]
tradeoffs: ["벤더 ToS 비대칭 — OpenAI 공식 vs Google ToS 위반"]
choices_count: 7  # 7 CLI
created_at: 2026-05-19
status: final
confidence: high
source_question: "Claude Code 외부에서 구독 인증 가능한 LLM CLI catalog 2026-05 상태."
sources: []
linked: [R04-LI-full, R04-LI-A2-multi-llm-bypass]
saas_flag: true
---

# LI A1 — Subscription CLI 카탈로그 (2026-05)

| CLI | 벤더 | 구독 인증 | Headless | 2026-05 상태 |
|---|---|---|---|---|
| **Claude Code** | Anthropic | OAuth + `~/.claude/` | 호스트 본체 | 본 시스템 |
| **OpenAI Codex CLI** | OpenAI | `codex login` → ChatGPT Plus/Pro OAuth | bash invocation OK + **codex-plugin-cc 공식** | **공식 통합 가동** |
| **Gemini CLI** | Google | `oauth-personal` (Google AI Pro/Ultra) | bash invocation 기술적 가능 | **ToS 위반 — 2026-04 enforcement BAN** |
| aider | OSS | 자체 API key 필요 | — | [LOCAL-BLOCKED] (사용자 제약) |
| continue.dev | OSS | IDE plugin | — | 동일 |
| OpenClaw / NanoClaw / OpenCode | 3rd party | Claude OAuth 재사용 | — | **2026-04-04 Anthropic ToS 차단** (반면교사) |
| Antigravity | Google | Google AI subscription | — | 2026 Google ToS 단속 케이스 |

## 핵심 비대칭

- **OpenAI** 2026-03~04 `codex-plugin-cc` 공식 릴리스 → Claude Code cross-CLI 우회 **공식 권장**
- **Google** 동기 third-party Gemini OAuth 재사용을 명시적 ToS 위반 선언 + 계정 정지 enforcement
- **Anthropic** 자신은 제3자 Claude OAuth 재사용 차단 (2026-04-04). Claude Code 는 본 시스템 호스트, 게스트 아님.

## LOCAL 태그

- Claude Code: [LOCAL-PARTIAL] + [SaaS-FLAG]
- OpenAI Codex CLI (codex-plugin-cc): **[LOCAL-PARTIAL]** — 사용자 ChatGPT 구독 호출
- Gemini CLI oauth-personal 우회: **[LOCAL-BLOCKED-POLICY]** (신규 카테고리)
- aider/continue (API key 요구): [LOCAL-BLOCKED] (사용자 제약)
