---
id: R04-AI-A5-token-rotation
round: 4
teammate: AI
axis_id: A5
axis_name: Token rotation 매트릭스
canonical_axis: token-rotation-matrix
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Token rotation 매트릭스"]
tradeoffs: []
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "8 시크릿 × rotation 트리거 + 메커니즘 + 실패 시 행동."
sources: []
linked: [R04-AI-full, R04-AI-A1-secret-inventory, R04-AI-A6-emergency-revoke]
saas_flag: false
---

# AI A5 — Token Rotation Matrix

| 시크릿 | 트리거 | 메커니즘 | 실패 시 |
|---|---|---|---|
| KIS access_token (24h) | 만료 1h 전 OR 401 응답 | `update_kis_token.py` hook → POST /oauth2/tokenP → keyring | 3회 재시도 (5/15/60s) → Telegram alert + 거래 중단 |
| Alpaca key (manual) | 분기 1회 캘린더 | 새 키 발급 → sops 갱신 → 구 키 5일 유예 → revoke | 알림만, 자동 회전 없음 |
| OAuth refresh Codex (30d sliding) | CLI 내장 (매 호출) | `codex` CLI 자체 처리 | CLI re-auth 프롬프트 |
| OAuth refresh Gemini (30d) | CLI 내장 | `gcloud auth` 자체 처리 | (옵션 A 채택으로 사용 안함) |
| Anthropic API key | 분기 or leak 감지 | 콘솔 발급 → sops 갱신 → 구 키 revoke | sops re-encrypt + 즉시 배포 |
| Telegram bot token | leak 시 즉시 | @BotFather `/revoke` → 새 토큰 → keyring | 봇 일시 정지, 새 토큰 배포 |
| KIS appkey/appsecret | 분기 or leak | 포털 재발급 → sops 갱신 | 5분 brokerage 중단 |
| IBKR password | 90d (IBKR 강제) | Client Portal 변경 → sops 갱신 | 자동화 일시 중단 |

## KIS access_token 갱신 hook (구체 예)

```python
# .claude/hooks/scripts/update_kis_token.py
import httpx, keyring, json, os, time

EXPIRY_MARGIN = 3600  # 만료 1h 전 갱신

def needs_refresh() -> bool:
    issued_at_str = keyring.get_password("agenticworkflow.kis", "access_token_issued_at")
    if not issued_at_str: return True
    issued_at = float(issued_at_str)
    return (time.time() - issued_at) > (86400 - EXPIRY_MARGIN)

def refresh():
    appkey = keyring.get_password("agenticworkflow.kis", "appkey")  # from sops via ENV
    appsecret = keyring.get_password("agenticworkflow.kis", "appsecret")
    for attempt in (1, 2, 3):
        try:
            r = httpx.post(f"{KIS_BASE_URL}/oauth2/tokenP",
                json={"grant_type":"client_credentials","appkey":appkey,"appsecret":appsecret},
                timeout=10)
            r.raise_for_status()
            data = r.json()
            keyring.set_password("agenticworkflow.kis", "access_token", data["access_token"])
            keyring.set_password("agenticworkflow.kis", "access_token_issued_at", str(time.time()))
            return
        except Exception as e:
            if attempt == 3:
                telegram_alert(f"KIS token refresh failed 3 times: {e}")
                raise
            time.sleep([5, 15, 60][attempt-1])
```

## Calendar reminder

- IBKR 90d password: Google Calendar + Telegram alert (D-7)
- Alpaca / KIS / Anthropic 분기 rotation: Calendar + Telegram (분기 시작 D+1)
- (round-04 파킹 AI-PL-8: 시크릿 만료 캘린더 자동화)
