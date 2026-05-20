---
id: R04-X-axes-introduced
round: 4
teammate: X
axis_id: X
axis_name: Round-04 신규 canonical axis + round-05/02b/06 전달 사항
canonical_axis: scenario-landscape  # 다축
kind: crosscut
inventory_type: axes-introduced
covers_teammates: [BI, DI, LI, AI, OI]
item_count: 20  # 신규 canonical 후보
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Round-04 5 teammate × 34 digest 가 새로 도입한 외부 연동 layer canonical axis 정리.
  `_meta/axes-taxonomy.md` 의 round-04 매핑 입력. round-05 (법·세·규제) + round-02b
  (Claude Code 미해소) + round-06 (이론 보충) + round-04b (보조 미해결) 전달 사항.
sources: []
linked:
  - R03-X-axes-introduced
  - R04-BI-full
  - R04-DI-full
  - R04-LI-full
  - R04-AI-full
  - R04-OI-full
saas_flag: false
notes: |
  본 인벤토리가 `_meta/axes-taxonomy.md` 의 "### 외부 연동 (round-04에서 도입)" 카테고리 입력.
  round-05 발주 시 §C "round-05 전달 사항" 절을 그대로 사용.
---

# R04-X-axes-introduced: Round-04 신규 canonical axes + 후속 round 전달

## A. 본 차수에서 도입된 canonical axes (외부 연동 카테고리)

`_meta/axes-taxonomy.md` 의 "### 외부 연동 (round-04에서 도입)" 절에 추가될 항목.

### A.1 Broker Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `broker-mcp-vs-vendor-lib` | Broker 통합 방식 (stdio MCP vs vendor library direct) | 6 broker 표준 ABI 통합 |
| `broker-idempotency-matrix` | Broker idempotency 매트릭스 | native 지원 (Alpaca) vs 클라이언트 dedup 필수 (KIS/키움/LS/IBKR) |
| `broker-brackets-oco-matrix` | Brackets / OCO / stop-loss 매트릭스 | Alpaca/IBKR native vs KIS/키움/LS 시뮬레이션 |
| `broker-token-refresh` | Broker 인증·토큰 갱신 | KIS 24h / Alpaca none / IBKR daily restart / LS 익일 07:00 |
| `mcp-supervisor` | Stdio MCP 재연결 supervisor | R02-PI-A6 stdio no auto-reconnect 보완 |
| `hitl-broker-integration` | HITL 3대 절대 + broker integration | R02-AT-A8 + R03-VQ-A5 broker layer 매핑 |

### A.2 Data Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `data-source-survey` | 시장 데이터 source matrix | 30+ source × LOCAL × rate × 비용 |
| `data-caching-strategy` | Cache 전략 (Heavy vs On-demand) | Parquet/SQLite cache vs API 호출 |
| `data-rate-limit-budget` | Rate limit budget 매트릭스 | SEC 10/s ban / FRED 2/s / AV 25/day / Polygon unlimited 등 |
| `data-replay-sourcing` | 4 시나리오 replay sourcing | GFC/COVID/2022/2024-08-05 데이터 sourcing |
| `data-redundancy-failover` | 소스 redundancy + failover | FMP vs Polygon vs Tiingo vs Stooq |

### A.3 LLM Integration layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `subscription-cli-catalog` | Subscription-based CLI catalog | Anthropic / OpenAI Codex / Gemini CLI / aider 등 인증 메커니즘 |
| `multi-llm-cli-bypass` | Multi-LLM CLI 우회 호출 패턴 | Claude Code → 외부 CLI Bash subprocess / MCP / 공식 plugin |
| `local-llm-judge-role` | 로컬 LLM judge 역할 (Qwen3-32B / Llama 3.1) | R03-VQ-A6 family 분리 자동 충족 |
| `llm-role-mapping-domain` | LLM 역할 매핑 (per task) | Anthropic main / Codex review / Qwen3 judge / Llama multi-judge |
| **`gemini-tos-escalation`** | **Gemini ToS 위반 escalation** | Google 2026-04 enforcement, 옵션 A 차단 결정 |

### A.4 Auth & Security layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `secret-inventory` | 8 시크릿 inventory + TTL + rotation | KIS/Alpaca/IBKR/OAuth/Anthropic/Telegram |
| `sops-age-yubikey` | sops + age + YubiKey 2부 백업 | T1 정적·고가치 시크릿 |
| `os-keychain-cross-platform` | OS keyring (Win/macOS/Linux) | T2/T3 동적·저가치 시크릿 |
| `hybrid-secret-storage` | Hybrid secret storage (sops + keyring) | T1 vs T2/T3 분리 |
| `token-rotation-matrix` | Token rotation 매트릭스 | KIS 24h auto / Alpaca manual quarter / OAuth 30d sliding |
| `emergency-revoke-runbook` | 5분 응급 revoke runbook | leak 감지 → kill switch → revoke → 새 키 → smoke test |
| `output-secret-filter-extension` | output_secret_filter.py 확장 (8 broker 패턴) | entropy gate + 25+ → 33+ 패턴 |
| `dr-rpo-rto-secret` | DR RPO 5m / RTO 30m (시크릿 부분) | YubiKey #2 + sops + 분기 mock drill |

### A.5 Observability & Notification layer

| canonical ID | 이름 | 설명 |
|---|---|---|
| `metric-inventory-trading` | 36 metric inventory (LLM + workflow + trading + infra) | Prometheus + Langfuse |
| `langfuse-self-host` | Langfuse v3 self-host (6 컨테이너) | Postgres+Clickhouse+Redis+MinIO ~14GB RAM peak |
| `prometheus-grafana-self-host` | Prometheus + Grafana + node-exporter + cadvisor | OSS, ~600MB |
| `loki-log-aggregation` | Loki + Promtail log aggregation | JSONL journal 통합 검색 |
| `telegram-bot-standalone` | python-telegram-bot v21 standalone (MCP 우회) | HITL 2nd channel |
| `desktop-notification-cross-platform` | win11toast / pync / notify-send | HITL 3rd channel |
| `sqlite-html-dashboard` | SQLite + jinja2 + matplotlib HTML | 1인 PC minimal stack |
| `hitl-multi-channel` | HITL channel 4단계 다중화 | Claude permission + Telegram + Desktop + SMTP |
| `obs-stack-comparison` | Full stack vs Minimal stack 비교 매트릭스 | 1인 16-32GB PC 적합 평가 |

### A.6 메타 패턴 (round-04)

| canonical ID | 이름 | 설명 |
|---|---|---|
| `local-blocked-policy` | LOCAL-BLOCKED-POLICY (신규 카테고리) | vendor ToS 위반 → 정책 차단 |

## B. 본 차수 teammate × axis 매핑 (axes-taxonomy.md 입력)

### Round-04 axis ID → canonical 매핑

| teammate | round-04 ID | round-04 이름 | canonical_axis |
|---|---|---|---|
| BI | A1 | Broker survey (KIS/Alpaca/IBKR/키움/LS) | `external-data-infra` (다축) |
| BI | A2 | Branch 1.1 stdio MCP wrapper 디자인 | `broker-mcp-vs-vendor-lib` |
| BI | A3 | Branch 1.2 vendor library direct import | `broker-mcp-vs-vendor-lib` |
| BI | A4 | Idempotency 매트릭스 + dedup integration | `broker-idempotency-matrix` |
| BI | A5 | Brackets/OCO/stop-loss 매트릭스 | `broker-brackets-oco-matrix` |
| BI | A6 | 실패 모드 + 복구 + supervisor | `mcp-supervisor` + `failure-recovery` |
| BI | A7 | HITL broker integration | `hitl-broker-integration` |
| DI | A1 | Source matrix (30+ KR/US/macro) | `data-source-survey` |
| DI | A2 | Branch 2.1 Heavy cache | `data-caching-strategy` |
| DI | A3 | Branch 2.2 On-demand | `data-caching-strategy` (다축) |
| DI | A4 | Rate limit budget + 비용 매트릭스 | `data-rate-limit-budget` |
| DI | A5 | 4 시나리오 replay sourcing | `data-replay-sourcing` |
| LI | A1 | Subscription CLI catalog (2026-05 현실) | `subscription-cli-catalog` |
| LI | A2 | Branch 3.1 Multi-LLM CLI 우회 | `multi-llm-cli-bypass` |
| LI | A3 | Branch 3.2 Anthropic + 로컬 LLM | `local-llm-judge-role` + `llm-role-mapping-domain` |
| LI | A4 | Gemini ToS 위반 + 사용자 escalation | `gemini-tos-escalation` |
| LI | A5 | LLM 역할 매핑 (per task per BR) | `llm-role-mapping-domain` |
| AI | A1 | 시크릿 inventory (8개) | `secret-inventory` |
| AI | A2 | Branch 4.1 sops + age + YubiKey | `sops-age-yubikey` |
| AI | A3 | Branch 4.2 OS keychain cross-platform | `os-keychain-cross-platform` |
| AI | A4 | Hybrid (T1 sops / T2-3 keyring) | `hybrid-secret-storage` |
| AI | A5 | Token rotation 매트릭스 | `token-rotation-matrix` |
| AI | A6 | 5분 응급 revoke runbook | `emergency-revoke-runbook` |
| AI | A7 | output_secret_filter.py 확장 | `output-secret-filter-extension` |
| AI | A8 | DR RPO 5m / RTO 30m | `dr-rpo-rto-secret` |
| OI | A1 | 36 metric inventory | `metric-inventory-trading` |
| OI | A2 | Branch 5.1 Langfuse self-host | `langfuse-self-host` |
| OI | A3 | Prometheus + Grafana + Alertmanager | `prometheus-grafana-self-host` |
| OI | A4 | Loki + Promtail | `loki-log-aggregation` |
| OI | A5 | Branch 5.2 Minimal (file + SQLite + HTML) | `sqlite-html-dashboard` |
| OI | A6 | Telegram bot standalone (MCP 우회) | `telegram-bot-standalone` |
| OI | A7 | Desktop notification cross-platform | `desktop-notification-cross-platform` |
| OI | A8 | HITL multi-channel 4단계 | `hitl-multi-channel` |
| OI | A9 | 5.1 vs 5.2 비교 + 1인 PC 적합 | `obs-stack-comparison` |

## C. Round-05 (법·세·규제) 전달 사항

본 차수가 round-05 로 미룬 항목 (사용자 결정 또는 법규 검토 필요):

| ID | 항목 | 출처 | 우선순위 |
|---|---|---|---|
| 05-1 | **Gemini Vertex AI API key 합법 경로 비용 모델** (사용자 의지 변경 시) | LI A4 escalation 옵션 C | High (사용자 결정 의존) |
| 05-2 | 자본시장법 audit trail 5년 보존 의무 | OI A2 retention 정책 | High |
| 05-3 | 개인정보 국외이전 (Telegram 자동매매 메타데이터) | OI A6, AI 메모 | Med |
| 05-4 | KR 양도세 + ISA + 연금계좌 분기 자동 적용 | (R03-SH S19 tax-account-locator-kr) | Med |
| 05-5 | US qualified dividend + REIT/BDC + W-8BEN 자동 분류 | (R03-SH S20 tax-account-locator-us) | Med |
| 05-6 | 자동매매 등록 의무 (개인 vs 법인) | R01 파킹 R-* | High |
| 05-7 | 변호사 자문 시점 결정 (자본 규모별) | R01 파킹 R-* | Med |
| 05-8 | OpenAI Codex burn rate 실측 + ChatGPT 구독 한도 운영 | LI 후속 | Med |
| 05-9 | broker IP allowlist + 동적 IP/DDNS 자동화 (KIS 법인) | BI A1 KIS IP 정책 | Low (개인 계좌 우선 무관) |
| 05-10 | 다중 PC 동기화 시 시크릿 매니지먼트 | AI 메모 + 운영 환경 | Med |

## D. Round-04b (외부 연동 보조 미해결) 전달 사항

본 차수에서 부분 다뤘으나 추가 조사 필요한 항목:

| ID | 항목 | 출처 |
|---|---|---|
| 04b-1 | KIS WebSocket H0STCNI0 정확한 protocol (JSON schema/ping interval/reconnect) | BI 파킹 P-1 |
| 04b-2 | 키움 REST API 정확한 idempotency/bracket 지원 (개발자 콘솔 인증 후) | BI 파킹 P-3 |
| 04b-3 | LS REST IP 고정 등록 정책 | BI 파킹 P-4 |
| 04b-4 | IBKR 일요일 01:00 ET 보안토큰 reset 자동화 가능성 모니터링 | BI 파킹 P-2 |
| 04b-5 | IBKR KRX market data fee 정확 매트릭스 | BI 파킹 P-5 |
| 04b-6 | Multi-account dedup namespace 확장 | BI 파킹 P-6 |
| 04b-7 | BOK ECOS 정확한 rate limit (support ticket) | DI 파킹 |
| 04b-8 | KRX 직접 다운로드 OTP 세션 lifetime 정확 측정 | DI 파킹 |
| 04b-9 | yfinance 대체 (Tiingo+Stooq+FMP 삼각) 마이그레이션 절차 | DI 파킹 |
| 04b-10 | Polygon vs Finnhub WS 정량 비교 (latency / completeness) | DI 파킹 |

## E. Round-02b (Claude Code 미해소 사양) 추가 후보

본 차수에서 발견된 round-02b 후보 (round-03 누적 + 추가):

| ID | 항목 | 출처 |
|---|---|---|
| 02b-26 | Claude Code 자체 OpenTelemetry export 추가 여부 (Anthropic 미문서화) | OI 파킹 P-2 |
| 02b-27 | Claude Code 와 codex-plugin-cc 의 호환성 향후 정책 (Anthropic 의 차단 가능성) | LI 파킹 LI-PL-5 |
| 02b-28 | Anthropic Console API key usage endpoint 폴링으로 cache stats / ratelimit 관측 가능 여부 | OI 메모 |
| 02b-29 | Claude Code v? `PostToolUseFailure` 정확한 semantics (R03-SH-A4 보강) | round-03 누적 |
| 02b-30 | `disableSkillShellExecution` managed flag (round-03 누적) | round-03 누적 |

## F. Round-06 (이론 보충) 추가 후보

| ID | 항목 | 출처 |
|---|---|---|
| 06-1 | causal inference for trade attribution | (round-02 누적) |
| 06-2 | multi-armed bandit for strategy allocation | (round-02 누적) |
| 06-3 | adversarial robustness against prompt injection | (round-02 누적) |
| 06-4 | LLM training cutoff leakage in backtest | (round-02 누적) |
| 06-5 | false negative cost evaluation framework | (round-02 누적) |
| 06-6 | Langfuse v3 → v4 migration plan (RAM 2배 증가 패턴) | OI 파킹 P-3 |
| 06-7 | Per-symbol FSM (idle→watching→entered→exit) 도입 ROI (R03-SR 파킹) | round-03 누적 |
| 06-8 | Guard DSL 표준 (AST whitelist 검증) (R03-SR 파킹) | round-03 누적 |

## G. INDEX.md + axes-taxonomy.md 갱신 후 round-05 발주 시 사용

본 문서 §C 그대로 round-05 의 `source_question` 입력. §D 는 round-04b 발주 시 입력.
