---
id: R04-BI-A1-broker-survey
round: 4
teammate: BI
axis_id: A1
axis_name: 6 Broker Survey (KIS / Alpaca / IBKR / 키움 OpenAPI+ / 키움 REST / LS / Tiger 참고)
canonical_axis: external-data-infra
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§1 Broker Survey"]
tradeoffs:
  - "KR broker idempotency 미지원 vs Alpaca/IBKR native"
  - "키움 OpenAPI+ 32-bit COM vs 키움 REST 신규 64-bit 호환"
  - "IBKR 일일/일요일 보안 이벤트 운영 부담"
choices_count: 7  # 7 brokers
created_at: 2026-05-19
status: final
confidence: high
source_question: "본 PRD scope 의 KR+US broker 6종 각각의 API endpoint·인증·rate limit·idempotency·bracket·LOCAL 태그."
sources: []
linked: [R04-BI-full, R04-BI-A4-idempotency-matrix, R04-BI-A5-brackets-matrix]
saas_flag: false
notes: |
  Tiger Brokers 는 scope 외 (싱가포르/홍콩/중국/미국). 본 PRD 핵심 = KR (KIS/키움/LS) + US (Alpaca/IBKR).
---

# BI A1 — 6 Broker Survey

## KIS (한국투자증권)
- Repo: `koreainvestment/open-trading-api`, 1차 wrapper: `Soju06/python-kis`
- REST: `https://openapi.koreainvestment.com:9443` (실전) / `:29443` (모의 `openapivts`)
- 인증: OAuth2 `/oauth2/tokenP`, access_token 24h (`expires_in=86400`), token 발급 자체 rate "1분당 1회"
- 주문: `POST /uapi/domestic-stock/v1/trading/order-cash`, TR_ID `TTTC0012U` (실전 매수) / `VTTC0012U` (모의)
- 추가 hashkey: `POST /uapi/hashkey` (일부 주문 TR 강제)
- ORD_DVSN 16종: 00 지정 / 01 시장(price=0) / 02 조건부 / 03 최유리 / 04 최우선 / 05-07 시간외 / 11-16 IOC/FOK
- Rate: 실전 20 req/sec (실효 ~15, hky035 측정), 초과 시 HTTP 200 + `msg_cd=EGW00201`
- **Native idempotency / bracket / OCO / stop-loss: ❌ 모두 미지원**
- 고정 IP: 일반 ❌ / 법인 ⚠️ (등록)

## Alpaca
- Repo: `alpacahq/alpaca-py`
- REST: `https://paper-api.alpaca.markets` (paper) / `https://api.alpaca.markets` (live) / `https://data.alpaca.markets` (data)
- 인증: `APCA-API-KEY-ID` + `APCA-API-SECRET-KEY` (장기 키)
- Order classes: `simple` / **`bracket`** (OTOCO) / **`oco`** / **`oto`** — **모두 native**
- Order types: market / limit / stop / stop_limit / **trailing_stop**
- TIF: day / gtc / opg / cls / ioc / fok. Extended hours = limit + day/gtc 만
- **Native idempotency: ✅ `client_order_id`** (422 또는 기존 반환)
- Rate: 200 req/min/key + 10 req/sec burst → 429, multi-key ToS 위반

## IBKR
- Repo: `ib-api-reloaded/ib_async` (ib_insync 후계, 활성)
- 아키텍처: REST 아님. 로컬 TWS/Gateway daemon binary socket
- 포트: TWS paper 7497 / live 7496, Gateway paper 4002 / live 4001
- 인증: API key 없음. TWS 로그인 + 2FA. **매일 새벽 강제 logoff** (Auto Restart 우회), **매주 일요일 01:00 ET 보안토큰 invalidation** (수동 개입)
- IBC (IbcAlpha): 자동 로그인 + 재시작 wrapper. `tradingMode='paper'|'live'`. IBC + ib_async Watchdog 가 24/7 표준
- Watchdog: `clientId=1, connectTimeout=2, appStartupTime=30, appTimeout=20, retryDelay=2`
- **Native bracket / OCO / stop-loss / trailing: ✅ 모두**
- Bracket: `ib.bracketOrder(action, qty, limit, tp, sl)` → 3 orders (parent + tp + sl)
- OCA: `ocaGroup` + `ocaType` (Order Cancel Other)
- **Idempotency: ⚠️ `Order.orderId` client-side, 표준 아님**
- Rate: TWS gateway 50 msg/sec
- 2024-07+ KRX 지원 (별도 market data fee)

## 키움 OpenAPI+ (레거시 Win32 COM)
- 공식: 키움 + `sharebook-kr/pykiwoom`, `KOAPY`
- 아키텍처: OCX/ActiveX (PyQt5 `QAxWidget`), **32-bit Python 강제**, Windows only
- conda: `CONDA_FORCE_32BIT=1 conda create -n kiwoom32 python=3.10`
- 인증: 키움 계정 + 공인인증서 (HTS 로그인)
- `SendOrder("자동매매", "0101", account, 1/2, code, qty, price, hoga, originorder)`
- **Native bracket / OCO / idempotency: ❌ 모두 미지원** (HTS 스탑로스도 API 미공개)

## 키움 REST API (2025-2026 신설, 게임 체인저)
- 포털: `openapi.kiwoom.com`. Wrapper: `kiwoom-restful` PyPI v0.4.0 (2026-05-10)
- 아키텍처: COM 의존 탈피, Linux/Mac/64-bit 호환
- 인증: `appkey` + `secretkey` (KIS 동일 패턴)
- REST prefix: `/api/dostk/rkinfo` 등 (KIS 와 다름)
- **3개월 미사용 자동 해지** (실서버 기준)
- Native bracket / idempotency: 미공개 (개발자 콘솔 인증 필요)

## LS 증권 (구 이베스트)
- 포털: `openapi.ls-sec.co.kr`. xingAPI (legacy COM/DLL) + REST OPEN API
- REST 인증: `APP Key` + `APP Secret` → access_token
- **Token TTL: 신청일 익일 07시까지** (KIS 24h 와 다른 절대시간 cutoff)
- 고정 IP 등록: 미문서화 (신청 시 확인)
- xingAPI: Win32 COM, deprecation 가정

## Tiger Brokers (참고)
- 싱가포르/홍콩/중국/미국. RSA 서명 + sandbox_debug. 본 PRD scope 외, Phase 2 검토.

## 핵심 발견 요약

1. **KR 3종 (KIS / 키움 / LS) 모두 native idempotency/bracket 미지원** → 클라이언트 dedup + 시뮬레이션 의무 (R03-SR-A7)
2. **Alpaca 가 가장 깔끔** (native bracket/OCO + client_order_id + 단순 API key)
3. **IBKR 가 가장 복잡** (TWS daemon + IBC + Watchdog + 일요일 수동), 단 native bracket 우수 + KR+US 단일 SDK 옵션
4. **키움 OpenAPI+ 는 deprecation 가정** — 키움 REST 신설로 64-bit 호환 가능, COM 부담 회피

## LOCAL 태그 매트릭스

모든 broker REST endpoint = [LOCAL-OK] (broker = trading party, anchor ② SaaS 정의 외).
키움 OpenAPI+ = [LOCAL-OK] (Win local OCX).
broker key = [LOCAL-OK] (sops + age YubiKey, AI A2/A3).
KIS access_token = [LOCAL-OS] (OS keyring, AI A4).
