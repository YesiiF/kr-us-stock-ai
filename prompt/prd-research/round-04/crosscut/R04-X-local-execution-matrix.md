---
id: R04-X-local-execution-matrix
round: 4
teammate: X
axis_id: X
axis_name: Round-04 종합 LOCAL 실행 매트릭스 — 외부 연동 도구·서비스 전체
canonical_axis: local-architecture
kind: crosscut
inventory_type: local-execution-matrix
covers_teammates: [BI, DI, LI, AI, OI]
item_count: 0  # 매트릭스
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-04 5 teammate 가 식별한 모든 외부 연동 도구/서비스의 LOCAL 태그 종합.
  PRD §16 LOCAL 정책 "외부 연동 layer" 단일 진입점.
sources: []
linked:
  - R01-X-saas-flag-inventory
  - R02-X-local-execution-matrix
  - R03-X-local-execution-matrix
  - R04-X-saas-flag-inventory
saas_flag: true
notes: |
  Round-02 (플랫폼·LLM·이론·런타임·평가) + Round-03 (코딩·구현 layer) 매트릭스는 유효.
  본 매트릭스는 외부 연동 layer 한정. 신규 [LOCAL-BLOCKED-POLICY] 카테고리 도입.
---

# R04-X-local-execution-matrix: 종합 LOCAL 매트릭스 (외부 연동 layer)

## LOCAL 태그 카테고리 (round-04 확장)

| 태그 | 의미 |
|---|---|
| [LOCAL-OK] | 완전 로컬 — 외부 통신 없음 또는 broker 처럼 trading party 만 |
| [LOCAL-PARTIAL] | endpoint cloud + key/lib local — 트레이딩 결정 외 보조 채널 |
| [LOCAL-BLOCKED] | 기술적 SaaS 의존 또는 사용자 anchor ② 위반 |
| **[LOCAL-BLOCKED-POLICY]** (신규) | vendor ToS 위반 — 정책 위험으로 차단 |
| [LOCAL-HARDWARE] | 물리 토큰 (YubiKey 등) |
| [LOCAL-MEMORY-ONLY] | 디스크 저장 금지, 메모리만 |
| [LOCAL-OS] | OS-bound credential store |

## A. Broker Integration (BI)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| KIS REST API endpoint | [LOCAL-OK] | broker = trading party |
| Alpaca REST API endpoint | [LOCAL-OK] | 동일 |
| IBKR TWS/Gateway socket | [LOCAL-OK] | localhost daemon 경유 |
| 키움 REST API | [LOCAL-OK] | 동일 |
| 키움 OpenAPI+ (OCX) | [LOCAL-OK] | Windows local OCX (32-bit) |
| LS REST API | [LOCAL-OK] | 동일 |
| stdio MCP wrapper (Branch 1.1) | [LOCAL-OK] | 자식 process |
| Vendor library direct import (Branch 1.2) | [LOCAL-OK] | 단일 process |
| `mcp__claude_ai_*` SaaS connectors | [LOCAL-BLOCKED] + [SaaS-FLAG] | 트레이딩 핵심 경로 |
| HTTP/SSE MCP (vendor cloud) | [LOCAL-PARTIAL] | self-host 시 [LOCAL-OK] |
| broker key (sops + age + YubiKey) | [LOCAL-OK] | AI teammate 참조 |
| broker access_token (KIS 24h) | [LOCAL-OS] | OS keyring |
| dedup.sqlite (WAL) | [LOCAL-OK] | local file |
| Token cache (kis_token.json) | [LOCAL-PARTIAL] | local file, sops 권장 |
| NSSM/Windows Service supervisor | [LOCAL-OK] | local service |
| Telegram HITL channel | [LOCAL-PARTIAL] + [SaaS-FLAG] | 외부 fault domain |
| Claude Code permission prompt | [LOCAL-OK] | 내장 |
| 외부 dead-man receiver | [LOCAL-BLOCKED] | anchor ② |

## B. Data Integration (DI)

### Korean sources

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| DART OpenAPI (filings/XBRL) | [LOCAL-PARTIAL] | endpoint cloud, key local |
| KRX 직접 다운로드 (data.krx CSV) | [LOCAL-PARTIAL] | session OTP 30min |
| KRX Open API (openapi.krx) | [LOCAL-PARTIAL] | 10,000/day per key |
| PyKRX (lib) | [LOCAL-OK] | local lib, public scrape (ToS gray) |
| 한국은행 ECOS | [LOCAL-PARTIAL] | endpoint cloud, key local |
| KIS OpenAPI 시세 | [LOCAL-PARTIAL] | OAuth 24h, 20 req/s |

### US sources

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| SEC EDGAR | [LOCAL-PARTIAL] | User-Agent only, 10 req/s ban risk |
| FMP (Free / Starter / Premium) | [LOCAL-PARTIAL] | $0 / $22 / $50/mo |
| Polygon (Free / Starter / Developer / Advanced) | [LOCAL-PARTIAL] | $0 / $29 / $79 / $199-399/mo |
| Finnhub (Free / Premium) | [LOCAL-PARTIAL] | $0 / $11.99-99.99/mo, 60-unlimited |
| Alpha Vantage (Free / Premium) | [LOCAL-PARTIAL] | $0 (25/day, 2.2 incompatible) / $50-150/mo |
| yfinance | [LOCAL-PARTIAL] + fragility flag | unofficial, 2026-05 rate clamp, ToS gray |
| Tiingo (Free / Starter) | [LOCAL-PARTIAL] | $0 / $10-50/mo |
| Stooq (CSV) | [LOCAL-PARTIAL] | unofficial |

### Cross / Macro

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| FRED / ALFRED | [LOCAL-PARTIAL] | API key free, 120 req/min |
| USD/KRW BOK ECOS | [LOCAL-PARTIAL] | 공식 일중 fix |
| USD/KRW Yahoo (KRW=X) | [LOCAL-PARTIAL] | yfinance |
| Oil/Gold/UST10y/DXY (FRED) | [LOCAL-PARTIAL] | 동일 |
| VIX (FRED EOD / FMP intraday) | [LOCAL-PARTIAL] | |

### Cache storage

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Parquet (tick-cache/) | [LOCAL-OK] | pyarrow |
| SQLite WAL (dedup/journal/fundamentals) | [LOCAL-OK] | stdlib |
| filings/ raw blob | [LOCAL-OK] | local FS |
| Cloud sync 폴더 내 cache | [LOCAL-BLOCKED] | R02-AR-A2/A4 |

## C. LLM Integration (LI)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| Claude Code (Anthropic OAuth) | [LOCAL-PARTIAL] + [SaaS-FLAG] | 본 시스템 호스트 |
| Claude API (Opus/Sonnet/Haiku) | [LOCAL-BLOCKED] + [SaaS-FLAG] | 불가피, 본 시스템 작동 필수 |
| **OpenAI Codex CLI (codex-plugin-cc, ChatGPT 구독)** | **[LOCAL-PARTIAL]** | **2026-03 공식, 옵션 A 채택** |
| OpenAI API key 직접 호출 | [LOCAL-BLOCKED] | 사용자 의지 |
| **Gemini CLI oauth-personal 우회** | **[LOCAL-BLOCKED-POLICY]** (신규) | **Google 2026-04 ToS 위반** |
| Gemini Vertex AI API key | [LOCAL-BLOCKED] | 사용자 의지 (round-05 검토) |
| Qwen3-32B local (Ollama / vLLM) | [LOCAL-OK] | 24GB VRAM 가능 |
| Llama 3.1 70B local (Ollama / vLLM Q4) | [LOCAL-OK] | 직렬화 권장 |
| Mixtral 8x22B local | [LOCAL-OK] | VRAM 큰 |
| vLLM + XGrammar (structured output) | [LOCAL-OK] | constrained decoding |
| llama.cpp + GBNF | [LOCAL-OK] | |
| Voyage embedding (별도 API) | [LOCAL-BLOCKED] | 본 round 미사용 |
| BGE-M3 / Qwen3-embedding local | [LOCAL-OK] | |
| aider / continue / 기타 OSS CLI (API key 요구) | [LOCAL-BLOCKED] | 사용자 의지 |

## D. Auth & Security (AI)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| sops + age (encrypted YAML) | [LOCAL-OK] | OSS |
| YubiKey PIV (age-plugin-yubikey) | [LOCAL-HARDWARE] | 물리 토큰 |
| secrets.sops.yaml (암호문) | [LOCAL-OK] (+ remote OK 암호문) | Git/cloud 백업 가능 |
| sops 평문 디코딩 결과 | [LOCAL-MEMORY-ONLY] | 디스크 금지 |
| OS keyring (Win Credential Manager / macOS Keychain / libsecret) | [LOCAL-OS] | 디바이스 종속 |
| Python `keyring` library | [LOCAL-OK] | cross-platform 추상 |
| OAuth refresh token (CLI 저장) | [LOCAL-OS] | `~/.codex/`, `~/.config/gcloud/` |
| KIS access_token (24h auto) | [LOCAL-OS] | keyring |
| broker portal 비밀번호 | [LOCAL-PASSWORD-MANAGER] | 1Password/KeePass, AgenticWorkflow 분리 |
| `output_secret_filter.py` (확장 +8 패턴) | [LOCAL-OK] | local Python |
| `block_destructive_commands.py` 확장 | [LOCAL-OK] | local Python |
| Cloud sync 폴더 내 평문 시크릿 | [LOCAL-BLOCKED] | leak 위험 |
| AWS Secrets Manager / GCP KMS / Azure Key Vault | [LOCAL-BLOCKED] | cloud only |
| Pagerduty / 외부 dead-man | [LOCAL-BLOCKED] | anchor ② |
| sops + age + USB+pw_manager fallback | [LOCAL-OK] | offline 3중 backup |

## E. Observability & Notification (OI)

| 컴포넌트 | LOCAL 태그 | 비고 |
|---|---|---|
| **Langfuse self-host** (v3, 6 containers) | [LOCAL-OK] | MIT, ~14GB RAM peak |
| Langfuse cloud | [LOCAL-BLOCKED] | |
| LangSmith | [LOCAL-BLOCKED] + [SaaS-FLAG] | round-02 재확인 |
| Helicone self-host | [LOCAL-PARTIAL] | Claude Code MCP 가로채기 어려움 |
| Helicone cloud | [LOCAL-BLOCKED] | |
| Arize Phoenix self-host | [LOCAL-OK] | OTel native, Langfuse 대안 |
| **Prometheus** | [LOCAL-OK] | OSS Apache 2.0 |
| Grafana OSS | [LOCAL-OK] | AGPLv3 |
| Grafana Cloud | [LOCAL-BLOCKED] | |
| Datadog | [LOCAL-BLOCKED] + [SaaS-FLAG] | round-02 재확인 |
| Loki self-host | [LOCAL-OK] | OSS AGPLv3 |
| Promtail | [LOCAL-OK] | |
| Alertmanager | [LOCAL-OK] | |
| node-exporter / cadvisor | [LOCAL-OK] | |
| Postgres / Clickhouse / Redis / MinIO | [LOCAL-OK] | OSS |
| Telegram Bot API | [LOCAL-PARTIAL] + [SaaS-FLAG] | 외부 fault domain |
| Telegram bot daemon (python-telegram-bot) | [LOCAL-OK] | local Python |
| ntfy self-host | [LOCAL-OK] | OSS Apache 2.0 |
| Pushover | [LOCAL-PARTIAL] + [SaaS-FLAG] | $5 one-time + cloud |
| Apprise (Python lib) | [LOCAL-OK] | 채널 라우팅 |
| SMTP (postfix self-host) | [LOCAL-OK] | 운영 부담 |
| SMTP (gmail relay) | [LOCAL-PARTIAL] + [SaaS-FLAG] | |
| **win11toast** | [LOCAL-OK] | Windows OS API |
| pync / osascript (macOS) | [LOCAL-OK] | OS native |
| notify-send (libnotify, Linux) | [LOCAL-OK] | OS native |
| Python `logging` + JSONL | [LOCAL-OK] | stdlib |
| SQLite + sqlite-utils | [LOCAL-OK] | stdlib + OSS |
| jq | [LOCAL-OK] | OSS |
| OTel SDK / Collector | [LOCAL-OK] | OSS, GenAI spec experimental |
| OTel cloud backends (Honeycomb/Lightstep) | [LOCAL-BLOCKED] | |
| Tempo / Jaeger self-host | [LOCAL-OK] | |

## F. 공통 LOCAL-BLOCKED 명시 목록 (round-04 종합)

본 차수에서 5 teammate 가 모두 합의한 BLOCKED 항목 (R03 13건 + 신규):

1. Single Claude Code session 24h+ (R02-PI-A7 / R02-AR-A2)
2. Cloud sync 폴더 내 SOT / 시크릿 (R02-AR-A2/A4)
3. Agent Teams 24/7 production backbone (R02-PI-A2 EXPERIMENTAL)
4. Worker-to-worker direct messaging (R02-PI-A2 격리)
5. LLM seed 기반 결정성 가정 (R02-AT-A6)
6. `mcp__claude_ai_*` connectors (트레이딩 결정 경로)
7. **Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY]** (신규, LI A2)
8. OpenAI / Gemini / Anthropic API key 직접 호출 (사용자 의지)
9. WebFetch / WebSearch for 시세 fetch
10. LLM 직접 표·CSV/JSON raw dump 해석 (R02-AT-A4)
11. Self-Refine 매매 판단 (Huang 2024)
12. LATS / GoT 트레이딩 적용 (R02-AT-A1)
13. Submission of live orders 자동 (HITL 없이) (R02-AT-A8)
14. **Cloud secret manager (AWS/GCP/Azure)** (AI 재확인)
15. **외부 dead-man receiver / Pagerduty** (OI 재확인)
16. **LangSmith / Datadog / Pushover (Pushover 만 PARTIAL)** (OI 재확인)
17. **QuantConnect cloud backtest** (DI 재확인)

## G. PRD §16 LOCAL 정책 진입점

본 매트릭스 + round-02/03 매트릭스를 PRD §16 의 "외부 연동 layer / 모델 layer / 시크릿 layer / 관측 layer" 4 절로 흘려 사용 권장.
