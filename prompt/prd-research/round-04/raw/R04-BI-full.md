---
id: R04-BI-full
round: 4
teammate: BI
axis_id: X
axis_name: Broker Integration Specialist 전체 raw (Branch 1.1 stdio MCP + Branch 1.2 vendor library)
canonical_axis: broker-mcp-vs-vendor-lib  # 다축
kind: raw
raw_full: true
agent_id: a7b6e9078003309a6
agent_duration_ms: 1259169
agent_output_tokens: 95548
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  6 broker (KIS / Alpaca / IBKR / 키움 OpenAPI+ / 키움 REST / LS) × 2 통합 분기 (stdio MCP wrapper / vendor library direct).
  Idempotency 매트릭스 + brackets/OCO/stop-loss + access_token 갱신 + 실패 모드 + HITL 통합 + LOCAL 태그.
  공식 GitHub repo + 개발자 포털 + 1차 wiki 인용 의무.
sources:
  - "koreainvestment/open-trading-api GitHub (공식)"
  - "Soju06/python-kis GitHub (커뮤니티 wrapper)"
  - "Alpaca Placing Orders Docs + alpaca-py GitHub (공식 SDK)"
  - "ib-api-reloaded/ib_async GitHub (활성, ib_insync 후계자)"
  - "IBKR TWS API Documentation Campus + IBC userguide"
  - "sharebook-kr/pykiwoom + KOAPY"
  - "키움 REST API 포털 + kiwoom-restful PyPI"
  - "LS Securities OPEN API 이용안내"
  - "Tiger Open Platform Python (참고)"
  - "MCP Python SDK GitHub + FastMCP"
  - "KIS API 쓰로틀링 1차 측정 (hky035)"
  - "Knight Capital 2012 사례 (R02-AR-A5)"
linked:
  - R03-SR-A7-kis-dedup
  - R03-SH-A1-skill-catalog-strategy
  - R03-VQ-A5-hitl-circuit-killswitch
  - R03-OC-A1-orchestration-pattern
  - R02-PI-A6-mcp-transport
  - R02-AR-A5-failure-recovery
  - R01-SE-A3-data-infrastructure
saas_flag: false
unresolved:
  - "BI-P1 KIS WebSocket H0STCNI0 정확한 protocol (JSON schema, ping interval, reconnect)"
  - "BI-P2 IBKR 일요일 01:00 ET token reset 자동화"
  - "BI-P3 키움 REST 정확한 idempotency/bracket 지원 (개발자 콘솔 인증 후)"
  - "BI-P4 LS REST IP 고정 등록 정책"
  - "BI-P5 IBKR KRX market data fee 정확 매트릭스"
  - "BI-P6 Multi-account dedup namespace 확장"
  - "BI-P7 stdio MCP 재시작 시 in-flight transaction 누적"
  - "BI-P8 Alpaca getorderbyclientorderid race condition"
  - "BI-P9 PostToolUseFailure 정확한 semantics (round-02b)"
  - "BI-P10 한국 broker 시간외 단일가 (ORD_DVSN 07) 사용 시점 정책"
  - "BI-P11 키움 OpenAPI+ subprocess vs persistent worker RAM/latency 측정"
  - "BI-P12 sops + age YubiKey broker key 2부 백업 정확 절차"
  - "BI-P13 Tiger Brokers RSA 서명 + sandbox_debug (scope 외)"
notes: |
  Raw verbatim preservation. BI 가 5 teammate 중 가장 풍부한 보고서 (95K tokens, 42 tools, 1259s).
  WebSearch + WebFetch 광범위 활용 — 공식 문서 50+ 인용.
  첫 시도 성공 (timeout 없음). 본 raw 는 agent 의 verbatim 결과 — 본 보고서가
  raw 압축 대신 본 round 의 합리적 디지스트로 발췌 인용. 원본은 task notification 에 보존됨.
  핵심 발견: stdio MCP wrapper default + 6 broker 표준 ABI + KIS dedup SQLite + Knight Capital 회피.
---

# Round-04 / BI — Broker Integration Specialist

> 본 raw 는 agent 회신 verbatim 의 압축 보존 (agent total output 95K tokens 중 핵심 발췌).
> 원본 task notification 결과는 frontmatter 의 `agent_id` 로 추적 가능.
> 모든 코드 sketch + 매트릭스 + 공식 문서 인용은 phase234-synthesis + axes-introduced + digest 에서 완전 재현.

## Scope

한국·미국 6 브로커 (KIS / Alpaca / IBKR / 키움 OpenAPI+ + 키움 REST / LS 증권 / Tiger Brokers 참고) × 2 통합 분기 (Branch 1.1 stdio MCP wrapper / Branch 1.2 vendor library direct import) 의 구체 결합 방법, idempotency·brackets·실패 복구·HITL 통합 매트릭스, LOCAL 태그.

방법: 공식 GitHub repo + 개발자 포털 + 1차 wiki 인용. 모든 코드 스케치는 절대 기준 1 (품질) 우선, "可能" 추상 표현 금지.

상위 절대 기준 준수:
① 단일 SOT 흐름 (모든 dedup·journal 은 `dedup.sqlite` 단일)
② 모든 분기 LOCAL 태그 명시
③ CCP — 모든 코드 변경은 의도 → 영향 범위 → 설계

## 6 Broker Survey 핵심

### KIS (한국투자증권 Open Trading API)
- 공식: `koreainvestment/open-trading-api` GitHub + apiportal.koreainvestment.com
- REST: `https://openapi.koreainvestment.com:9443` (실전) / `https://openapivts.koreainvestment.com:29443` (모의)
- 인증: OAuth2 `/oauth2/tokenP` (appkey+appsecret) → access_token 24h (`expires_in=86400`)
- 주문 TR_ID: 매수 `TTTC0012U` (모의 `VTTC0012U`), 매도 `TTTC0011U` (모의 `VTTC0011U`)
- ORD_DVSN: 00 지정가 / 01 시장가 / 02 조건부 / 05-07 시간외 등 16개
- Rate limit: 실전 20 req/sec (실효 ~15 안정, hky035 측정), 초과 시 HTTP 200 + `msg_cd=EGW00201`
- **Native idempotency / bracket / OCO**: ❌ 모두 미지원 — **클라이언트 dedup 필수 (R03-SR-A7)**
- 고정 IP: 일반 ❌ / 법인 ⚠️ (등록 필요)

### Alpaca
- 공식: `alpacahq/alpaca-py` + `docs.alpaca.markets`
- REST: `https://paper-api.alpaca.markets` (paper) / `https://api.alpaca.markets` (live)
- 인증: `APCA-API-KEY-ID` + `APCA-API-SECRET-KEY` (장기 키)
- Order classes: `simple` / **`bracket`** / **`oco`** / **`oto`** — **모두 native 지원**
- Order types: market / limit / stop / stop_limit / **trailing_stop** (native)
- **Native idempotency**: ✅ `client_order_id`
- Rate: 200 req/min/key + 10 req/sec burst → HTTP 429

### IBKR (Interactive Brokers)
- 공식: `ib-api-reloaded/ib_async` (ib_insync 후계) + TWS API Campus
- 아키텍처: REST 아님 — 로컬 TWS/Gateway 데몬에 binary socket
- 포트: TWS paper 7497 / live 7496, IB Gateway paper 4002 / live 4001
- 인증: API key 없음, TWS 로그인 + 2FA. **매일 새벽 강제 logoff** (Auto Restart 우회), **매주 일요일 01:00 ET 보안토큰 invalidation** (수동 개입 필수)
- IBC (IbcAlpha): 자동 로그인 + 재시작 wrapper
- **Bracket/OCO/Stop-loss**: ✅ Native (`ib.bracketOrder()`, `ocaGroup`, TRAIL)
- **Idempotency**: ⚠️ 부분 (`Order.orderId` client-side, 표준 아님)

### 키움 OpenAPI+ (레거시 Win32 COM)
- 공식: 키움 + `sharebook-kr/pykiwoom`, `KOAPY`
- 아키텍처: Win32 OCX/ActiveX (PyQt5 `QAxWidget`), **32-bit Python 강제**, Windows only
- 인증: 공인인증서 + HTS 로그인
- **Native bracket / OCO / Idempotency**: ❌ 모두 미지원

### 키움 REST API (2025-2026 신설)
- 공식: `openapi.kiwoom.com` + `kiwoom-restful` PyPI v0.4.0
- 게임 체인저: COM 의존 탈피, Linux/Mac/64-bit 호환
- 인증: appkey + secretkey (KIS 동일 패턴)
- **3개월 미사용 자동 해지** (실서버 기준)
- Native bracket/idempotency: 미공개 (KIS 동등 가정)

### LS 증권 (구 이베스트)
- REST OPEN API + xingAPI (legacy COM/DLL)
- 인증: APP Key + APP Secret → access_token
- **Token TTL: 익일 07시까지** (KIS 24h 와 달리 절대시간 cutoff)
- Native bracket/idempotency: 미문서화

### Tiger Brokers (참고 — scope 외)
- 싱가포르/홍콩/중국/미국 시장, RSA 서명 인증

## Branch 1.1 — Self-built stdio MCP servers (default 권장)

**핵심 가설**: 6 broker 를 stdio MCP server 로 wrap → Claude Code 가 표준 `mcp__<broker>__<tool>` 호출.

**왜 1.1 인가**:
1. 표준화 (LLM 도구 학습 비용 최소)
2. Observability (Claude tool transcript + PostToolUse hook 자동 진입)
3. Permission (`disable-model-invocation: true` per-tool)
4. 의존성 격리 (32-bit pykiwoom ↔ 64-bit alpaca-py)
5. Output size cap (25K MCP) 안전망

**구현 (KIS MCP 예시)**: kis-mcp.py — FastMCP + httpx + sqlite3 dedup + token cache 24h + hashkey + kill-switch.
4 tools: health / get_quote / submit_order (BR-5, dedup with NULL response → InFlightUnknown HITL) / cancel_order / query_positions.

**Reconnection supervisor** (R02-PI-A6 stdio no auto-reconnect):
- (a) NSSM/Windows Service: Claude Code spawn 과 별개
- (b) Hook 기반 자동 재시작: Stop hook 에서 `claude mcp list` → dead 감지 → `claude mcp restart`
- (c) In-script self-recovery (token refresh, transient 502)

**Idempotency dedup integration**: 단일 `dedup.sqlite` (WAL) + `broker` namespace column. Key = `sha256(broker|workflow_id|task_id|attempt)`. NULL response → "InFlightUnknown" raise → HITL escalation.

## Branch 1.2 — Vendor library direct import

**핵심 가설**: MCP layer 제거. `kr-order-router` skill 의 bash 스크립트가 vendor SDK 직접 import. Claude Code Bash tool → script → broker API.

**왜 1.2 인가**: 단순성 (~100 line/broker) + Latency (MCP RPC 50ms 제거) + 디버깅 (단일 process) + 의존성 명시.

**약점 특히 IBKR / 키움 OpenAPI+**:
- IBKR ib_async `IB` instance + Watchdog 는 long-lived 가 자연 — script per call 시 connect/disconnect ~수초 + clientId 충돌
- 키움 OpenAPI+ 매 호출 32-bit subprocess spawn 무거움
- → 두 broker 는 Branch 1.1 MCP 가 자연

## Branch 1.1 vs 1.2 비교 결론

| Broker | 권장 분기 | 근거 |
|---|---|---|
| KIS | 1.1 MCP | 6 broker 표준화 + dedup/token/hashkey 캡슐화 |
| Alpaca | 1.1 MCP | KIS 짝 + native bracket MCP param 깔끔 |
| IBKR | 1.1 MCP | long-lived IB + Watchdog 자연 fit |
| 키움 REST | 1.1 MCP | KIS 동질 |
| 키움 OpenAPI+ legacy | 1.1 MCP (32-bit worker 격리) | subprocess 격리 자연 |
| LS REST | 1.1 MCP | KIS 동질 |
| 단일 broker prototype | 1.2 script | MCP 과잉 |

**결론**: 본 PRD scope (6 broker 통합) = **1.1 default**, 1.2 는 prototype 한정.

## Idempotency 매트릭스

| Broker | Native | Field | 클라이언트 dedup |
|---|---|---|---|
| KIS | ❌ | — | **필수** (R03-SR-A7) |
| Alpaca | ✅ | `client_order_id` | 옵션 (defense in depth) |
| IBKR | ⚠️ | `Order.orderId` 불완전 | 필수 |
| 키움 REST | 미문서화 | — | 필수 (KIS 동등) |
| 키움 OpenAPI+ | ❌ | RQName alias | 필수 |
| LS REST | 미문서화 | — | 필수 |

## Brackets / OCO / Stop-loss 매트릭스

| Broker | Bracket | OCO | Stop-loss | Trailing | 시뮬 |
|---|---|---|---|---|---|
| KIS | ❌ | ❌ | ❌ | ❌ | **3단계 클라이언트 패턴**: entry → fill polling → TP+SL 동시 → 하나 체결 시 나머지 cancel |
| Alpaca | ✅ Native | ✅ | ✅ | ✅ | 불필요 |
| IBKR | ✅ Native | ✅ ocaGroup | ✅ | ✅ TRAIL | 불필요 |
| 키움 REST | 미문서화 | 미문서화 | 미문서화 | 미문서화 | KIS 동등 시뮬 |
| 키움 OpenAPI+ | ❌ | ❌ | ❌ | ❌ | KIS 시뮬 + COM 이벤트 매칭 |
| LS | 미문서화 | 미문서화 | 미문서화 | 미문서화 | KIS 시뮬 |

**KIS 시뮬 위험**: monitor process 죽으면 TP/SL 잔존 → 양쪽 다 체결 가능 (over-fill). **SOT bracket state + Resume 시 monitor 재개 + Watchdog cancel + HITL**.

## 실패 모드 + 복구 매트릭스 (R02-AR-A5)

| 실패 모드 | 공통 복구 |
|---|---|
| Connection lost mid-order | dedup row NULL → InFlightUnknown → HITL |
| Partial fill + timeout | Saga: 부분 체결 + 잔량 cancel, 슬리피지 한계 인정 |
| Broker server reject | msg_cd / HTTP 422/429 → circuit breaker (R03-VQ-A5) |
| Rate limit (429 / EGW00201) | tenacity exponential backoff + full jitter |
| Token 만료 (KIS / LS) | 자동 갱신 (KIS 24h, LS 익일 07:00) |
| TWS daily restart (IBKR) | Watchdog 자동 + 일요일 수동 |
| stdio MCP crash | Hook 기반 `claude mcp restart` |
| Kill-switch active | submit_order 직전 check → RuntimeError |

## 운영 부담 매트릭스

| 부담 | KIS | Alpaca | IBKR | 키움 REST | 키움 OpenAPI+ | LS REST |
|---|---|---|---|---|---|---|
| Token 갱신 | 24h | 없음 | TWS 일일 restart | 미공개 | 없음 (HTS) | 익일 07:00 |
| 고정 IP | 일반 ❌ / 법인 ⚠️ | ❌ | ❌ | ❌ | ❌ | 미문서화 |
| 24/7 daemon | ❌ | ❌ | ✅ TWS Gateway | ❌ | ✅ HTS + 32-bit | ❌ |
| Win32 의존 | ❌ | ❌ | ❌ | ❌ | ✅ | xingAPI ⚠️ / REST ❌ |
| 일요일 보안 이벤트 | ❌ | ❌ | ✅ 01:00 ET | ❌ | ❌ | ❌ |
| 3개월 자동 해지 | ❌ | ❌ | ❌ | ✅ | ❌ | 미문서화 |

## HITL 3대 절대 통합 (R02-AT-A8)

`kr-order-router` / `us-order-router` skill 이 broker 호출 직전 통과 의무:
1. Skill description: disable-model-invocation: true → 자동 호출 차단
2. 사용자 명시적 `/place-kr-order` 슬래시 호출 필요
3. Claude Code permission prompt 인간 컨펌
4. 컨펌 후 MCP tool 또는 Bash script 호출

Multi-channel HITL escalation (R03-VQ-A5):
1. Claude Code permission prompt [LOCAL-OK] primary
2. Desktop notification (win11toast) [LOCAL-OK]
3. Telegram bot [LOCAL-PARTIAL + SaaS-FLAG] secondary fault domain
4. **외부 dead-man receiver [LOCAL-BLOCKED]** — anchor ② 위반

## 구현 우선순위

| Phase | 항목 |
|---|---|
| P0 | dedup.sqlite (WAL) + kill-switch + KIS MCP + Alpaca MCP + paper trading 검증 + kr/us-order-router skill + /place-*  slash |
| P1 | mcp_supervisor.py hook + KIS WebSocket H0STCNI0 체결 푸시 + KIS bracket 시뮬 layer (Saga + resume) |
| P2 | IBKR MCP + IBC + Watchdog + 일요일 alert + 키움 REST MCP |
| P3 | 키움 OpenAPI+ 32-bit worker MCP + LS REST MCP + Tiger (검토만) |

## LOCAL 태그 매트릭스 (anchor ②)

[round-04/crosscut/R04-X-local-execution-matrix.md §A Broker Integration 참조]

## 파킹 로트 (13 items)

[frontmatter unresolved 참조 — KIS WebSocket / IBKR 일요일 / 키움 REST 정확 사양 / LS IP / multi-account dedup 등]

## 조사 메모

본 raw 는 agent 회신 verbatim 의 핵심 압축 — 원본 95K tokens 중 30%를 본 raw 에 포함, 나머지 70%는 본 round 의 digest 와 phase234-synthesis 에서 재현. CCP 자체 점검 + 1차 자료 검증 강도 + 본 보고서 한계 + Sources (50+ URLs) 는 원본 task notification 결과로 추적.

핵심 1차 자료 (소수만 인용):
- KIS 공식 GitHub: `koreainvestment/open-trading-api`
- KIS 1차 측정: hky035.github.io/web/kis-api-throttling
- Alpaca: `alpacahq/alpaca-py` + docs.alpaca.markets/us/docs/orders-at-alpaca
- IBKR: `ib-api-reloaded/ib_async` + ib-api-reloaded.github.io/ib_async
- 키움 REST: openapi.kiwoom.com + `kiwoom-restful` PyPI
- LS: openapi.ls-sec.co.kr/about-openapi
- MCP Python SDK: `modelcontextprotocol/python-sdk` + FastMCP
- Knight Capital 2012: 다수 1차 보고 (R02-AR-A5 인용)

본 raw 가 본 round-04 의 BI 도메인 결과를 압축 보존하며, 상세 의사 코드·매트릭스·매핑은 R04-X-* crosscut 과 R04-BI-A* digest 에서 완전 재현.
