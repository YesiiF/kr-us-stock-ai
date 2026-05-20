---
id: R04-AI-A4-hybrid-storage
round: 4
teammate: AI
axis_id: A4
axis_name: Hybrid Secret Storage (T1 sops+age / T2-T3 OS keyring) — 권장
canonical_axis: hybrid-secret-storage
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Branch 4.1 vs 4.2 비교 — 혼합 패턴 권장"]
tradeoffs: []
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "8 시크릿별 적합 저장소 매트릭스 + Hybrid 부팅 흐름."
sources: []
linked: [R04-AI-full, R04-AI-A1-secret-inventory, R04-AI-A2-sops-age-yubikey, R04-AI-A3-os-keychain]
saas_flag: false
notes: |
  본 PRD scope (1인 운영자 + 1-2 디바이스 + 로컬 + Telegram) 의 최적해.
---

# AI A4 — Hybrid Secret Storage (권장)

## 시크릿별 적합 저장소

| 시크릿 | 권장 | 근거 |
|---|---|---|
| KIS appkey/appsecret (T1) | **sops + age** | 분기 회전, Git 감사, DR 필수 |
| KIS access_token (T2, 24h auto) | **OS keyring** | 빈번 갱신, sops 마찰 회피 |
| Alpaca API key/secret (T1) | **sops + age** | KIS 동일 패턴 |
| IBKR username/password (T1) | **sops + age + YubiKey touch** | 최고 민감, 매 호출 touch 정당 |
| OAuth refresh (Codex, T3, 30d) | **OS keyring** | CLI 자체 저장소 자율, sync 부담 회피 |
| Anthropic API key (T3) | **sops + age** | 정적, 비용 감사 |
| Telegram bot token (T3) | **OS keyring** | 단발성, 즉시 revoke 가능 |

## 혼합 권장

> **정적·고가치(T1) = sops + age 중앙화 / 동적·자동회전(T2)·저가치(T3) = OS keyring 분산**

```
secrets.sops.yaml  ← KIS appkey/secret, Alpaca k/s, IBKR u/p, Anthropic
OS keyring         ← KIS access_token, OAuth refresh (Codex), Telegram
```

## 부팅 흐름

1. SessionStart hook → `sops -d secrets.sops.yaml` → 정적 ENV 주입 (메모리)
2. 첫 KIS 호출 → keyring access_token 조회 → 만료 시 appkey/secret 으로 갱신 → keyring 저장
3. OAuth CLI 는 자체 저장소 자율 관리, AgenticWorkflow 는 keyring read-only 참조

## 절대 기준 2 (단일 SOT) 완화 정당화

시크릿은 사용 데이터가 아닌 **환경 자격증명** → SOT 규칙 예외. DR 관점에서 T1 (sops 중앙화) vs T2/T3 (keyring 분산) 분리가 자연.

## 본 PRD scope 가정

- 단일 사용자 + 1-2 디바이스 (노트북·데스크탑)
- 로컬 전용 + Telegram 알림
- 멀티 사용자/팀/클라우드 시 sops `key_groups` 다중화 + KMS 통합 (별도 재설계)
