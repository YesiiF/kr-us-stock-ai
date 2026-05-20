---
id: R04-AI-A1-secret-inventory
round: 4
teammate: AI
axis_id: A1
axis_name: 시크릿 inventory (8 종) + 민감도 등급
canonical_axis: secret-inventory
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§시크릿 inventory"]
tradeoffs: []
choices_count: 8
created_at: 2026-05-19
status: final
confidence: high
source_question: "본 PRD 운영 시 관리해야 할 시크릿 8 종 + TTL + rotation + 민감도."
sources: []
linked: [R04-AI-full, R04-AI-A4-hybrid-storage, R04-AI-A5-token-rotation]
saas_flag: false
---

# AI A1 — Secret Inventory (8)

| # | 시크릿 | 출처 | TTL | Rotation | Risk if leaked | 등급 |
|---|---|---|---|---|---|---|
| 1 | KIS appkey + appsecret | apiportal.koreainvestment.com | none | 분기 수동 | 한국 주식 거래·인출 | **T1** |
| 2 | KIS access_token | `/oauth2/tokenP` | 24h hard | 자동 매일 | 24h내 거래, 자동 만료 | **T2** |
| 3 | Alpaca API key+secret | alpaca.markets | none | 분기 수동 | 미국 주식 거래 | **T1** |
| 4 | IBKR username+password | IBKR Client Portal | none (90d 강제) | 수동 | 전체 계좌 통제 | **T1** |
| 5 | OAuth refresh (Codex CLI) | OpenAI | ~30d sliding | 자동 (CLI 내장) | ChatGPT 사용량 도용 | **T3** |
| 6 | OAuth refresh (Gemini CLI) | Google | ~30d sliding | 자동 (gcloud) | Gemini API 호출 | T3 (사용 안함) |
| 7 | Anthropic API key/OAuth | console.anthropic.com | varies | 수동/자동 | Claude 비용 발생 | **T3** |
| 8 | Telegram bot token | @BotFather | none | 즉시 revoke 가능 | 봇 메시지 송수신 | **T3** |

## 민감도 등급

- **T1 (거래 가능)**: {1, 3, 4} — sops + age 필수, YubiKey 2부 백업
- **T2 (24h 위험)**: {2} — OS keyring (자동 회전 잦음)
- **T3 (과금/도용)**: {5, 7, 8} — OS keyring (단발성 revoke 쉬움)
- **사용 안함**: {6} (옵션 A 채택)
