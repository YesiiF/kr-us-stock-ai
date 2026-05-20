---
id: R04-AI-A7-secret-filter-extension
round: 4
teammate: AI
axis_id: A7
axis_name: output_secret_filter.py 확장 (+8 broker 패턴)
canonical_axis: output-secret-filter-extension
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§output_secret_filter.py 확장"]
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "기존 output_secret_filter.py (25+ 패턴) 에 broker 8 패턴 추가 + entropy gate."
sources: []
linked: [R04-AI-full, R03-SH-A4-hook-event-mapping]
saas_flag: false
---

# AI A7 — output_secret_filter.py 확장

기존 `output_secret_filter.py` (3-tier 추출, 25+ 패턴, 2-패스 스캔, 131 테스트). 본 round 에서 broker 8 패턴 추가 → 33+ 패턴 / 181 테스트.

```python
BROKER_PATTERNS = {
    "kis_appkey":    r"\bP[A-Z0-9]{35}\b",
    "kis_appsecret": r"\b[A-Za-z0-9+/=]{170,200}\b(?=[\s\"',]|$)",  # entropy ≥ 4.5
    "kis_token":     r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\b",
    "alpaca_key_id":     r"\b(?:PK|AK)[A-Z0-9]{18}\b",
    "alpaca_secret":     r"\b[A-Za-z0-9/+]{40}\b(?=[\s\"',]|$)",
    "alpaca_header":     r"APCA-API-KEY-ID[\"':\s]+[A-Z0-9]{20}",
    "alpaca_secret_hdr": r"APCA-API-SECRET-KEY[\"':\s]+[A-Za-z0-9/+]{40}",
    "ibkr_pwd_ctx":  r"(?i)(?:ibkr|interactive[_-]?brokers).{0,30}(?:password|pwd)[\"':\s=]+[^\s\"']{8,}",
    "google_oauth_refresh": r"\b1//0[A-Za-z0-9_-]{40,80}\b",
    "openai_oauth_refresh": r"\brt_[A-Za-z0-9_-]{32,}\b",
    "anthropic_api": r"\bsk-ant-api03-[A-Za-z0-9_-]{80,120}\b",
    "telegram_bot": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
}

def _shannon_entropy(s: str) -> float:
    from math import log2; from collections import Counter
    if not s: return 0.0
    counts = Counter(s); n = len(s)
    return -sum((c/n) * log2(c/n) for c in counts.values())

# 2-패스: pass1 = prefix 패턴, pass2 = entropy ≥ 4.0 generic
# 마스킹: `KIS_APPSECRET[REDACTED:e=5.42,len=180]`
```

## 테스트 추가 (+50 케이스 → 131 → 181)

- 양성 5/broker: 실제 형식 모방 → redact 확인
- 음성 5/broker: base58 비트코인 주소, base64 이미지 데이터 → entropy 통과해도 prefix 미스매치로 통과

## Telegram 채널 outgoing 적용

`telegram_bot.py` 의 send_message wrapper 가 `output_secret_filter.py` 사전 호출 → 메시지에 시크릿 포함 시 차단 (R04-AI-A6 메모).
