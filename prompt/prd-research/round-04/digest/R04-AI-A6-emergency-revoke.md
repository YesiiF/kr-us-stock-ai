---
id: R04-AI-A6-emergency-revoke
round: 4
teammate: AI
axis_id: A6
axis_name: 5분 응급 revoke runbook
canonical_axis: emergency-revoke-runbook
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Emergency revoke 절차"]
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "compromised key leak 의심 시 5분 내 revoke + 새 키 + smoke test."
sources: []
linked: [R04-AI-full, R04-AI-A5-token-rotation, R03-VQ-A5-hitl-circuit-killswitch]
saas_flag: false
---

# AI A6 — 5분 응급 revoke runbook

**전제**: GitHub push 우발 commit / 로그 노출 / Telegram 오송신 등 leak 의심 → 5분 내 완료.

| 단계 | 시간 | 행동 | 도구 |
|---|---|---|---|
| 0:00 | T+0 | leak 인지, Telegram 운영 알림 | `notify-leak.sh` |
| 0:00-0:30 | T+30s | 영향 broker 자동 매매 중단 | kill switch `.HALT_TRADING` → strategy loop 감시 |
| 0:30-2:00 | T+90s | broker portal 로그인 → API key revoke | KIS / Alpaca / IBKR / @BotFather `/revoke` |
| 2:00-3:00 | T+1m | 새 키 발급 + 복사 | broker portal |
| 3:00-4:00 | T+1m | sops 또는 keyring 갱신 | `sops secrets.sops.yaml` (in-place re-encrypt) / `keyring set` |
| 4:00-5:00 | T+1m | 변경 검증 → kill switch 해제 → smoke test 1 매수/취소 | `python -m broker.healthcheck` |
| 사후 | T+5m~ | git filter-repo, GitHub secret scanning, leak root cause | `git filter-repo --replace-text leaked.txt` |

## 핵심 사전 조건

1. **Telegram 알림 봇 사전 설정** (R04-OI 참조)
2. **kill switch 파일 감시 strategy 코드** 사전 구현 (R03-VQ-A5)
3. **broker별 revoke URL bookmark** 사전 정리 (`docs/runbook/emergency-revoke.md`)
