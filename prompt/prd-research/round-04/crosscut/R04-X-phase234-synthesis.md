---
id: R04-X-phase234-synthesis
round: 4
teammate: X
axis_id: X
axis_name: Round-04 Phase 2 (4관점 토론) + Phase 3 (3시나리오) + Phase 4 (통합) 압축 보관
canonical_axis: hybrid-layered-architecture
kind: crosscut
inventory_type: phase234-synthesis
covers_teammates: [BI, DI, LI, AI, OI]
item_count: 4
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-04 5 teammate Phase 1 산출을 메인 스레드에서 종합한 Phase 2/3/4 결과 보관.
  anchor ③ 정신 — 선택지·근거·트레이드오프 형식.
  본 문서가 PRD §10 외부 연동 작성자의 단일 입력.
sources: []
linked:
  - R04-BI-full
  - R04-DI-full
  - R04-LI-full
  - R04-AI-full
  - R04-OI-full
  - R04-X-axes-introduced
  - R04-X-local-execution-matrix
saas_flag: false
notes: |
  사용자 escalation 결정: 옵션 A (Codex add-on, Gemini 차단) 반영.
  Balanced 시나리오를 본 PRD scope default 권장.
---

# R04-X-phase234-synthesis: Phase 2 / 3 / 4 통합

## Phase 2 — 4관점 토론 매트릭스

| 패턴 | 2.A 기능 극대화 | 2.B 안정성 | 2.C 단순성 | 2.D 자립성 | 합의 |
|---|---|---|---|---|---|
| **BI Centralized stdio MCP** | ✓ | ✓ | △ (6 process) | ✓ | **4/4** |
| BI vendor library direct | △ | △ | ✓ | ✓ | 3/4 (단일 broker only) |
| **DI Heavy cache (2.1)** | ✓ | ✓ | △ (디스크 80-150GB) | ✓ | **4/4** |
| DI On-demand (2.2) for live | ✓ | △ | ✓ | △ (네트워크 의존) | 3/4 (live 한정) |
| **LI Branch 3.2 Anthropic + 로컬** | △ | ✓ | △ (HW 투자) | ✓ | **4/4** (사용자 의지 완전 충족) |
| LI Branch 3.1 Codex 옵션 A | ✓ | △ (OpenAI 정책 변경) | ✓ | △ | 3/4 |
| **LI Gemini 우회 ❌** | ✓ | ✗ (ToS 위반) | ✗ | ✗ | **0/4 — 금지** |
| **AI Hybrid (sops T1 / keyring T2-3)** | ✓ | ✓ | △ | ✓ | **4/4** |
| **OI Hybrid (5.2 baseline + Prom light)** | △ | ✓ | ✓ | ✓ | **4/4** |
| **HITL 3대 절대 + multi-channel** | — | ✓ | ✓ | ✓ | **4/4** (불변) |
| **KIS dedup SQLite + kill-switch** | — | ✓ | ✓ | ✓ | **4/4** (Knight Capital 회피) |

## Phase 3 — 3개 연동 시나리오

### 3.A Full Integration

| 구성 | 선택 |
|---|---|
| Brokers | KIS + Alpaca + IBKR + 키움 REST + LS 모든 MCP wrapper |
| Data | 모든 source 2.1 cache + Polygon Advanced ($199-399/mo) + Tiingo Power ($50/mo) |
| LLM | Anthropic + Codex (옵션 A) + Qwen3 + Llama 3.1 multi-judge |
| Auth | sops + age + YubiKey 2부 + per-broker IP allowlist + audit log layer |
| Obs | Langfuse v3 풀스택 + Prom + Grafana + Loki + Alertmanager + ntfy self-host |

**비용**: HW NUC mini-server ₩300K + monthly ~$330 + 디스크 1TB SSD
**구현 기간**: 16-24주
**적합 조건**: 자본 ≥ ₩100M, 24/7 multi-market, multi-strategy, 별도 obs 서버

### 3.B Selective Integration — **본 PRD scope default 권장**

| 구성 | 선택 |
|---|---|
| Brokers | KIS + Alpaca MCP wrapper (paper 우선) — IBKR/키움/LS Phase 2 |
| Data | DART + KRX EOD + FRED + SEC EDGAR 2.1 cache + Finnhub Free WS + KIS WS |
| LLM | Anthropic + Qwen3-32B local + Llama 3.1 70B [+옵션 A Codex] |
| Auth | sops + age + YubiKey 2부 (T1) + Win Credential Manager (T2/T3) |
| Obs | 5.2 baseline + Prometheus light (~600MB) + Telegram bot + nightly HTML |

**비용**: HW 로컬 GPU 24GB ₩3-5M 1회 + monthly $0 (FMP 옵션 $22 추가) + 디스크 256-512GB SSD
**구현 기간**: 6-10주
**적합 조건**: **자본 ₩10-50M, 1인 운영, KR+US EOD 위주, 16-32GB RAM PC**

### 3.C Self-Contained

| 구성 | 선택 |
|---|---|
| Brokers | KIS REST + paper trading 만 |
| Data | DART + KRX EOD + PyKRX (US 미포함) |
| LLM | Anthropic Claude Code only |
| Auth | OS keyring only |
| Obs | File JSONL + win11toast |

**비용**: 0 (HW 추가 X)
**구현 기간**: 1-3주
**적합 조건**: 검증 단계, 자본 < ₩5M, paper trading, KR only

### 시나리오 비교

| 기준 | Full | **Balanced** (권장) | Self-Contained |
|---|---|---|---|
| 외부 의존 수 | 14+ | 6-8 | 3-4 |
| 설정 복잡도 | 매우 높음 | 중 | 낮음 |
| 기능 범위 | 최대 | 핵심 (KR+US EOD) | 최소 (KR only paper) |
| 실패 지점 수 | 14+ | 6-8 | 3-4 |
| 관리 부담 | 높음 | 중 | 낮음 |
| 오프라인 작동 | 제한적 | 부분 | 대부분 |
| 일일 비용 | ~$15-25 | ~$5-10 | ~$3-5 |
| HW 투자 | ₩300K-1M | ₩3-5M 1회 | 0 |

## Phase 4 — 통합 + 팀 서명

### 5개 영역별 권장 (Balanced 기준)

| 영역 | 권장 접근 | 핵심 근거 |
|---|---|---|
| Broker | stdio MCP wrapper (KIS+Alpaca P0, 나머지 P2-3) | R03-OC-A1 격리, 6 broker 표준 ABI, R03-SR-A7 dedup 통합 |
| Data | Heavy cache (2.1) default + 2.2 live whitelist | SEC EDGAR ban 회피 + R03-VQ-A7 4 시나리오 replay 의무 |
| LLM | Anthropic + 로컬 LLM (3.2) default + Codex 옵션 A | 사용자 제약 + R03-VQ-A6 family 분리 + ToS 안전 |
| Auth | Hybrid (sops + age T1, OS keyring T2-3) | R02-AR-A8 RPO 5m/RTO 30m + 5분 revoke runbook |
| Obs | 5.2 baseline + Prom light + Telegram bot | 1인 16-32GB PC 적합 + R03-VQ-A5 HITL 다중화 |

### 발견 사항

**예상보다 쉬운**:
- AgenticWorkflow + round-03 인프라가 50%+ 흡수
- KIS dedup SQLite 패턴 6 broker 균질 적용
- python-telegram-bot v21 standalone (telegram MCP 우회)
- Qwen3-32B local = V4 judge family 분리 자동
- **OpenAI Codex CLI 공식 우회 지원** (`codex-plugin-cc` 2026-03)

**예상보다 어려운**:
- ⚠️ **Gemini 우회 = Google 2026-04 ToS enforcement** — 계정 정지 위험
- KIS/키움/LS native bracket 미지원 → 클라이언트 시뮬레이션 의무
- IBKR 일요일 01:00 ET 수동 개입 필수
- 키움 OpenAPI+ Win32 COM 32-bit 격리
- Langfuse v3 ~14GB RAM peak → 16GB PC 부적합
- KRX OTP 세션 ~30min lifetime

**현재 불가능**:
- Gemini CLI 합법 우회 (Vertex AI API key 만 합법, 사용자 의지 외)
- Anthropic Claude Code 본체 OTel export
- yfinance 장기 안정 의존 (2026-05 rate clamp)
- 외부 dead-man receiver / Cloud secret manager

**예상치 못한 가능성**:
- BI 6 broker MCP = R03-SH 4-Layer L3 specific 1:1 매핑
- Loki + JSONL 통합 (run_id/task_id/agent label 검색)
- IBKR 2024-07+ KRX 지원 → 단일 SDK
- 키움 REST API (2025-2026 신설) → Win32 COM 탈피

### 팀 서명

| Teammate | 충실도 | 근거 |
|---|---|---|
| BI | 충실 | 6 broker × 2 branch + 공식 문서 50+ 인용 + 의사코드 5종 |
| DI | 충실 | 30+ source matrix + 4 replay sourcing + rate/cost 정량 |
| LI | 충실 + 사용자 escalation 해결 | Codex 공식 통합 발견 + Gemini ToS 위반 식별 + 옵션 A 결정 |
| AI | 충실 | 8 시크릿 × 매트릭스 + sops + age 2부 + 5분 revoke + DR 30분 |
| OI | 충실 | 36 metric + Langfuse v3 정확 사양 + 1인 PC 적합성 + HITL 4-channel |

## PRD §10 외부 연동 골격 권장

| PRD subsection | 본 round-04 결과 반영 |
|---|---|
| §10.1 Broker integration | BI 6 broker 매트릭스 + MCP wrapper P0 KIS+Alpaca + Idempotency + Bracket 시뮬 |
| §10.2 Data sources | DI 30+ source + Heavy cache 2.1 default + live whitelist 2.2 + 4 시나리오 |
| §10.3 LLM stack | LI Anthropic + 로컬 default + Codex 옵션 A + Gemini 차단 + LLM 역할 매핑 |
| §10.4 Authentication & secret | AI Hybrid + 8 시크릿 inventory + Token rotation + 5분 revoke + filter 확장 |
| §10.5 Observability & notification | OI 5.2 baseline + Prom light + Telegram + 36 metric + Dashboard 4종 + HITL 4-channel |
| §10.6 LOCAL 정책 통합 | round-02/03/04 매트릭스 통합. 누적 16 SaaS-FLAG 차단 + 신규 [LOCAL-BLOCKED-POLICY] |
| §10.7 실패 모드 + 복구 | 각 영역 failure matrix + 5분 revoke + 30분 DR + circuit breaker |
| §10.8 운영 SOP | KIS 24h refresh + IBKR 일요일 + 분기 mock drill + 분기 secret rotation + Langfuse 한시 |

## PRD 가 반드시 명시해야 할 신규 정량 임계 (round-04)

- **KIS dedup SQLite 5초 윈도우** + deterministic key, NULL response = InFlightUnknown → HITL.
- **Broker circuit breaker**: consecutive_failures ≥ 3 OR error_rate_5m > 30% → OPEN + order block.
- **KIS access_token refresh**: 만료 1h 전 자동 또는 401 응답 시, 3회 재시도 (5/15/60s) → Telegram alert.
- **Data rate limit budgets**: SEC EDGAR 10/sec / FRED 2/sec / Polygon Starter unlimited / Finnhub Free 60/min / AV Free 25/day (2.2 incompatible).
- **Bulk-cache job 초기**: 80-150GB 디스크, 24-72h wallclock.
- **DR RTO 30분**: OS+sops 5min → YubiKey 5min → git clone 5min → keyring 5min → smoke test 5min → kill switch 5min. **분기 1회 mock drill 의무**.
- **5분 응급 revoke**: 0-30s alert → 30s-2min revoke → 3-4min sops/keyring → 5min smoke test.
- **Langfuse v3 시스템 요구**: Clickhouse 2 vCPU + 4-8GB RAM 최소 + 100GB+ 디스크. **16GB RAM PC 부적합**.
- **Telegram bot 운영**: 토큰 + `TELEGRAM_ALLOWED_USERS` whitelist + 2FA + outgoing message secret filter.

## PRD 가 피해야 할 함정 (round-04 신규 반증)

1. **Gemini CLI oauth-personal 우회 강행 금지** — Google 2026-04 ToS, 계정 정지.
2. **Cloud sync 폴더 내 secrets.sops.yaml 평문 디코딩 금지** — 암호문은 OK, 평문 [LOCAL-MEMORY-ONLY].
3. **macOS LaunchDaemon user keychain 접근 가정 금지** — LaunchAgent 의무.
4. **KIS dedup row 작성 ↔ broker call 사이 process 죽음 → cached NULL response 오해 금지** — NULL = "in-flight unknown" HITL.
5. **Langfuse 풀스택 16GB RAM 트레이딩 PC 공존 금지** — Clickhouse OOM swap → 주문 지연.
6. **yfinance 장기 의존 금지** — 2026-05 rate clamp + ToS gray. Tiingo+Stooq+FMP 마이그레이션.
7. **KIS access_token 을 sops 평문 저장 금지** — 24h 자동 회전, OS keyring 만.
8. **단일 YubiKey 운영 금지** — #1 + #2 + software fallback 3중 의무.
9. **IBKR daily restart 무시 금지** — Auto Restart + IBC + 일요일 alert.
10. **Telegram 메시지에 raw response/prompt 포함 금지** — output_secret_filter outgoing 적용.

## Round-05 (법·세·규제) 전달 사항 → 별도 문서

`R04-X-axes-introduced.md` §C "Round-05 전달 사항" 절 참조 (10 항목 + Gemini Vertex AI 의지 변경).
