---
id: R01-X-saas-flag-inventory
round: 1
teammate: X
axis_id: X
axis_name: SaaS-FLAG 차단 도구 인벤토리
canonical_axis: local-architecture
kind: crosscut
inventory_type: saas-flag
covers_teammates: [WA, SE, OA, SS]
item_count: 11
created_at: 2026-05-17
status: final
confidence: medium  # 일부 도구는 (확인 필요)
source_question: |
  4 teammate 보고서에서 anchor ② 위반 가능성 있어 명시 차단한 도구·서비스 통합 목록.
  PRD §1 또는 §9에서 차단 원칙 명시 시 본 표 인용.
sources: []
linked:
  - R01-X-anchor-check
  - R01-WA-full
  - R01-SE-full
  - R01-SS-full
saas_flag: true   # 이 파일 자체가 SaaS 위반 가능 도구를 다룸
notes: |
  본 인벤토리는 "절대 금지"가 아니라 "트레이딩 핵심 경로에서 금지" 라인. 보조 용도(개인 알림·
  메모 백업·일정) 일부는 사용자 명시 허용 시 가능. 신규 차수에서 도구 추가 시 본 표 갱신.
---

# SaaS-FLAG 차단 도구 인벤토리

본 표는 4 teammate 보고서에서 anchor ② 위반 가능성이 있다고 표시된 도구·서비스의 통합 목록이다.
**"트레이딩 핵심 경로(orchestration·신호·주문·SOT·시크릿·감사 로그)에서 사용 금지"** 라인이며,
보조 용도(개인 알림·일정·메모 백업) 일부는 사용자 명시 허용 시 가능.

## 차단 라인

| # | 도구·서비스 | 카테고리 | 출처 보고서 | 차단 사유 | 비고 |
|---|---|---|---|---|---|
| 1 | **QuantConnect Cloud Backtest** | 백테스트 SaaS | WA, SE | 백테스트 데이터·결과가 외부 거주 → SOT 위반 | Lean CLI **로컬 Docker**는 OK |
| 2 | **OctoBot Cloud** | 트레이딩 봇 호스팅 | SE | $9.99/mo 호스팅 SaaS | OSS 자체는 OK이지만 stock 미지원이라 도메인 외 |
| 3 | **Hummingbot Cloud** | 트레이딩 봇 호스팅 | SE | 호스팅 SaaS | OSS 자체는 OK이지만 stock 미지원이라 도메인 외 |
| 4 | **Heroku / Replit 24/7 호스팅** | 워크플로우 호스팅 | SE | Telegram bot 튜토리얼에서 자주 권장됨. 사용자 데이터 외부 거주 | 로컬 daemon으로 대체 |
| 5 | **n8n Cloud / Make.com / Zapier** | 워크플로우 엔진 SaaS | SS | 워크플로우 트리거를 SaaS에 위탁 | Prefect/Dagster 로컬 self-host로 대체 |
| 6 | **Pinecone Cloud** | 벡터 DB SaaS | SS | 데이터 외부 거주 | Chroma local / Qdrant local로 대체 |
| 7 | **MotherDuck** | 시계열 DB SaaS | SS | DuckDB의 cloud 호스팅판 | 로컬 DuckDB로 대체 |
| 8 | **Supabase / Firebase** | 백엔드 SaaS | SS | 사용자 데이터·인증 외부 거주 | 로컬 SQLite로 대체 |
| 9 | **Grafana Cloud / Prefect Cloud** | 관찰가능성·워크플로우 SaaS | SS | 메트릭·trace 외부 거주 | self-hosted Grafana/Prefect로 대체 |
| 10 | **GitHub Actions cron / Cloudflare Workers cron** | 스케줄링 SaaS | SS | 트리거 외부 위탁 | Windows Task Scheduler / `schedule` skill / launchd / cron으로 대체 |
| 11 | **`mcp__claude_ai_*` 도구군** (Gmail / Notion / Figma / Google Calendar 등) | MCP 경유 SaaS | WA | 명칭상 SaaS 백엔드 경유 가능성 (확인 필요) | **트레이딩 핵심 경로 금지**, 보조 알림·메모에만 허용 |

## 트레이딩 핵심 경로 정의

본 표가 가리키는 "핵심 경로"는:
- orchestration (워크플로우 실행 trigger·스케줄)
- 신호 계산 (스크리닝·백테스트·thesis 합성)
- 주문 송신 (브로커 API 호출)
- SOT (포지션·thesis·주문·체결)
- 시크릿 (API 키·OAuth·인증서)
- 감사 로그 (decision log·trace)

## 보조 용도 허용 가능 라인 (사용자 명시 동의 시)

- 텔레그램 봇 — 알림 outbound 발송 (사용자 데이터는 메시지 일부만)
- 이메일 SMTP — 알림 outbound
- 개인 클라우드(Dropbox/Google Drive) — 일별 압축 백업 매체 (사용자 본인 소유)

## 경계선 항목 (위반은 아니나 주의 필요)

| 도구 | 경계 이유 |
|---|---|
| Anthropic Claude API | LLM 추론은 외부에서 일어남. 그러나 사용자 데이터·SOT·체결은 로컬 유지하므로 anchor 의도와 부합 |
| 브로커 REST/WebSocket (KIS·LS·Alpaca·IBKR) | 외부 API의 로컬 호출이므로 OK. 단, 일부 브로커의 "고정 IP 등록"이 ISP·NAT 환경에서 불가능할 수 있음 |
| WebFetch / WebSearch | Claude Code 내장이지만 외부로 fetch함. 트레이딩 핵심 경로에서 잦은 호출은 의존성 표면 증가 |
| 외부 시계열 API (yfinance/FMP/Polygon/Finnhub 등) | 로컬에서 호출하면 OK. 단 SaaS 측 정책 변경(rate limit, 종료)에 종속 |

## 신규 round에서 새 도구 검토 시

본 표의 카테고리 매트릭스를 통과해야:
1. orchestration·실행은 로컬 프로세스인가?
2. 사용자 데이터·SOT는 로컬에 거주하는가?
3. 시크릿은 OS 키체인 또는 `.env`에만 있는가?
4. 도구가 종료되어도 사용자 자산이 보존되는가?

위 4개 모두 YES면 OK. 하나라도 NO면 본 표에 추가하고 차단.

## 변경 이력

- 2026-05-17: 초기 작성 (round-01 11개 항목).
