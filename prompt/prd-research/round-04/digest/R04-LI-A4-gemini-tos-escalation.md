---
id: R04-LI-A4-gemini-tos-escalation
round: 4
teammate: LI
axis_id: A4
axis_name: Gemini ToS 위반 + 사용자 escalation (옵션 A 채택)
canonical_axis: gemini-tos-escalation
kind: digest
extracted_from: R04-LI-full
extracts_sections: ["§4.4 Escalation 옵션", "§8 결론"]
tradeoffs: ["사용자 의지 (Gemini 포함) vs Google 계정 정지 위험"]
choices_count: 4  # A/B/C/D
created_at: 2026-05-19
status: final
confidence: high
source_question: "Gemini CLI oauth-personal 우회 = Google 2026-04 ToS 위반 발견. 사용자 escalation 4 옵션 + 결정."
sources: []
linked: [R04-LI-full, R04-LI-A1-subscription-cli-catalog, R04-LI-A2-multi-llm-bypass, R04-X-saas-flag-inventory]
saas_flag: true
critical_finding: "Gemini CLI oauth-personal 우회 = 2026-04 Google ToS 위반 enforcement 활성"
notes: "사용자 결정: 옵션 A 채택 (Codex add-on, Gemini 차단, round-05 Vertex AI 검토)"
---

# LI A4 — Gemini ToS Escalation

## Critical Finding

> **Gemini CLI oauth-personal 우회 = Google 2026-04 ToS 위반 enforcement 활성.**
> 사용자의 기존 의지 (OpenAI/Gemini 모두 구독 CLI 호출) 그대로 수용 시 Google AI Pro 계정 정지 위험.

근거:
- [Gemini CLI ToS - third-party 우회 위반 명시](https://geminicli.com/docs/resources/tos-privacy/)
- [Gemini CLI 우회 enforcement 사례 (2026)](https://discuss.ai.google.dev/t/urgent-mass-403-tos-bans-on-gemini-api-antigravity-for-open-source-cli-users-paid-tier/124508)
- Antigravity (Google) 의 third-party CLI 단속 케이스

## 사용자 escalation 4 옵션

### 옵션 A (채택 결정) — Branch 3.2 default + Codex 만 add-on
- 추가 결제: 0원 (Codex 는 기존 ChatGPT 구독)
- 리스크: 낮음
- 사용자 의지: **OpenAI 충족, Gemini 미충족** (Qwen3+Llama 로컬로 multi-vendor 효과 보완)
- 권장 ✓

### 옵션 B — Branch 3.2 only (Anthropic + 로컬만)
- 추가 결제: HW 투자 ₩3-5M 1회
- 리스크: 최저
- 사용자 의지: "OpenAI/Gemini 모두 미사용" 으로 의지 변경

### 옵션 C — Gemini round-05 deferred + Vertex AI API key 검토
- 옵션 A 채택 + Gemini 부분 round-05 deferred
- Vertex AI API key (사용량 과금) = 유일한 합법 경로
- 사용자가 운영 후 Gemini 모델 필요성 재평가

### 옵션 D — Gemini CLI 우회 강행 (비추천)
- ToS 위반 인지 후 강행
- 계정 정지 시 Google AI Pro + 연관 Google 자산 전체 영향
- 권장 X

## 본 라운드 결정 (사용자 합의)

> **옵션 A 채택**: Branch 3.2 default + Codex 부분 add-on. Gemini 차단 + round-05 Vertex AI 의지 변경 검토 옵션 C 보존.

## 신규 LOCAL 카테고리 도입

`[LOCAL-BLOCKED-POLICY]` — vendor ToS 위반으로 인한 차단 (기술적 [LOCAL-BLOCKED] 와 구분).

→ `_meta/axes-taxonomy.md` 의 round-04 신규 canonical axis 로 등록.

## Round-05 전달

- 05-1 Vertex AI API key 합법 경로 비용 모델 (사용자 의지 변경 시)
- LI-PL-9 Gemini 차단 결정 분기별 재검토 (Google 정책 변경 모니터링)
