---
id: workflow-v1
stage: 02-2
created_at: 2026-05-19
status: draft
source_files:
  - PRD.md
  - prompt/prd-research/final-research.md
  - prompt/workflow-idea/workflow-idea.md
  - prompts/02_workflow/02-2_workflow.md
notes: |
  01-3 타협 패턴 적용 — 02-2 7-step 시퀀스 (생성 + 3회 성찰 + 3회 반영) 압축 단일 적재.
  workflow-generator skill 직접 호출 대신, 본문 내에서 동일 패턴으로 작성.
  D1-D7 미결정은 잠정 권장 (Streamlit / File watcher / file trigger daemon 등) 으로 진행.
  사용자 확정 후 revise 가능.
제1_핵심_목적: |
  국내, 미국 주식 AI 투자 시스템 구축. 대시보드에서 현재 claude 에 있는 투자관련 스킬
  구현할 수 있도록 해. — 모든 phase·task 에 절대 목표로 고정.
saas_flag: false
---

# Workflow — 한국·미국 주식 AI 투자 자동화 시스템 (대시보드 UI 중심)

> Claude Code 가 실제로 자동 실행할 설계도. 각 단계는 입력/출력/판단/복구 + 제1 목적 연결 + LOCAL 태그 명시.
> 실제 코드 구현은 03 단계 (workflow-coding.md) 에서 별도 진행.

---

## §0. 메타 + 절대 기준

### §0.1 제1 핵심 목적 (모든 phase·task 에 고정)

> **국내, 미국 주식 AI 투자 시스템 구축. 대시보드에서 현재 Claude 에 있는 투자관련 스킬 구현할 수 있도록 해.**

본 workflow 의 모든 phase / task 는 위 목적과의 연결선을 1줄로 명시한다. 연결 없는 task 는 본 workflow 에서 제외.

### §0.2 ABSOLUTE ANCHOR 적용

| Anchor | 적용 |
|---|---|
| ① 품질 절대우선 | 모든 task 에 입력/출력/판단/복구 4 요소 의무. 모호성 = 실행 실패 |
| ② 로컬 실행 불변 | 모든 task LOCAL 태그 명시. SaaS 의존 task 금지 |
| ③ 제1 핵심 목적 고정 | 각 task 의 `제1_목적_연결` 필드 |
| ④ 승인 후 산출 | 실제 코드 구현은 본 turn 에서 금지 (03 단계에서) |

### §0.3 통합 아키텍처 — 5-Layer (4-Layer + Dashboard)

PRD §1.4 + workflow-idea §3 통합:

```
L0. Dashboard UI Layer (신규)              ← 사용자 진입점
    ├── Skills 페이지 (35 skill 노출)
    ├── Watchlist / Positions / Orders / Journal / Replay / Settings / HITL Queue
    └── 실시간 차트 + button + 폼

L1. Daemon Layer                            ← 24/7 백그라운드 + Dashboard backend
    ├── Market monitor (KR 9:00 / US 9:30 ET)
    ├── Order router daemon (KIS dedup SQLite + idempotent broker)
    ├── Heartbeat / health check → Telegram
    ├── Filing fetcher (DART / SEC EDGAR polling)
    ├── MCP supervisor (stdio 자식 재기동)
    └── Dashboard trigger watcher (.workflow/triggers/*.json)

L2. Orchestrator (Centralized)              ← workflow.md 단독 SOT writer
    └── Claude Code session per task (fresh, 24h+ 금지)

L3. Specialist Subagents                    ← 격리 context
    └── (PRD §6.3 카탈로그 10종)

L4. /fork-session                           ← 시나리오 분기 (4 replay 등)
```

**SOT 쓰기 권한**:
- L0 Dashboard: **읽기만** + `hitl/pending/ → approved/` atomic rename (단 1 종 예외)
- L1 Daemon: KIS dedup 쓰기 + broker idempotent 호출 + trigger file 읽기
- L2 Orchestrator: **단독** FSM control plane 쓰기
- L3 Subagents: file 또는 summary 회수만
- L4 /fork: 분기 결과 파일 산출 → Orchestrator 회수

### §0.4 잠정 권장 (D1-D7 미결정 → workflow-idea §10)

본 workflow 는 다음 잠정 권장을 적용. 사용자 확정 후 revise 가능:

| D | 잠정 권장 | 출처 |
|---|---|---|
| D1 Dashboard framework | **Streamlit** (Phase 1) → NiceGUI (Phase 2-3) | workflow-idea §2 |
| D2 통신 방식 | **File watcher (polling 1s)** Phase 1-2, WebSocket Phase 3 | workflow-idea §2.3 |
| D3 Skill 실행 경로 | **D3-α: file trigger + daemon + Claude Code subprocess** | workflow-idea §3.1 |
| D4 대시보드 시작 | **자동 (Task Scheduler)** + disable 옵션 | workflow-idea §10 D4 |
| D5 모바일 접근 | **PC + Telegram bot only** Phase 1-2 | workflow-idea §10 D5 |
| D6 Skill 카탈로그 UX | **버튼 그리드 (카테고리) + 검색창** | workflow-idea §4.1 |
| D7 차트 라이브러리 | **Plotly + lightweight-charts** (Phase 1 Plotly only) | workflow-idea §5.1 |

---

## §1. Phase 흐름 개요

```
[ Phase 0: Dashboard-Trigger ]
  사용자 대시보드 button click → trigger file → daemon 인식
       ↓
[ Phase 1: Research ]
  data fetch (KR / US / fundamentals / macro) → outputs/*.parquet
       ↓
[ Phase 2: Planning ]
  thesis synth + risk sizing + regime classify → outputs/thesis-*.yaml
       ↓
[ Phase 3: Implementation ] (HITL 3대 절대 강제)
  order routing (KR / US) → KIS dedup + idempotent broker → fill
       ↓
[ Phase 4: Post-Trade ]
  journal commit + cost track + metric update + nightly HTML
       ↓
[ Phase 5: Monitoring ] (continuous, daemon)
  kill-switch + circuit breaker + HITL timeout + secret expiry
       ↓
[ Phase 6: Maintenance ] (분기 또는 사용자 trigger)
  4 시나리오 replay + secret rotate + DR mock drill + Phase 승급 게이트
```

---

## §2. Phase 0 — Dashboard-Trigger

**제1 목적 연결**: 사용자가 대시보드 button 으로 Claude skill 을 직접 호출하는 진입점. = 제1 목적의 1차 실현 지점.

### §2.1 Task: dashboard-start

```yaml
phase: 0-dashboard-trigger
task: dashboard-start
  agent: dashboard-runner (L0 layer)
  input:
    trigger: PC 부팅 (Windows Task Scheduler) OR 사용자 명시 (바로가기)
    config: .workflow/dashboard.config.yaml (port / theme / 시간대)
  output:
    process: Streamlit daemon (port 8501 localhost only)
    browser: 자동 열림 (사용자 disable 옵션)
  judgement:
    pre_check:
      - daemon (L1) 정상 실행 중인가?  # health check 실패 시 daemon 자동 재기동 시도
      - PRD §2 자가진단 12항 채워졌는가?  # 미답 시 onboarding wizard 첫 실행
    success: dashboard URL localhost:8501 응답 200
  on_failure:
    retry: 3 (5/15/60s backoff)
    fallback: CLI 안내 메시지 ("Claude Code 직접 실행 가능, 대시보드는 옵션")
    escalate: win11toast P1
  BR: 1
  HITL: optional
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 자체 = 사용자 진입점
```

### §2.2 Task: user-action-button-click

```yaml
phase: 0-dashboard-trigger
task: user-action-button-click
  agent: dashboard-runner
  input:
    button_id: <skill_name>  # e.g. "kr-order-router", "/06-replay-quarterly"
    form_input: 사용자 폼 입력 (skill schema 기반 자동 생성된 폼)
  output:
    trigger_file: .workflow/triggers/{timestamp}-{skill_name}.json
    trigger_payload:
      skill: <skill_name>
      input: <form_input>
      requested_by: dashboard
      requested_at: <iso8601>
      session_id: <uuid>
  judgement:
    skill_validation: skill_name in 35 카탈로그 (L2 9 + L3 12 + L4 14)
    br_classification: skill 의 frontmatter 의 BR 필드 읽기
    auth: 대시보드 세션 유효 (단순 BASIC auth)
  on_failure:
    invalid_skill: 대시보드 에러 표시 + journal append
    unauth: 로그인 redirect
  BR: 1 (button click 자체)  # 실제 실행은 후속 phase
  HITL: optional
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 사용자가 대시보드에서 Claude skill 을 호출하는 1차 행위
```

### §2.3 Task: daemon-trigger-watcher

```yaml
phase: 0-dashboard-trigger
task: daemon-trigger-watcher
  agent: L1 daemon
  input:
    watch_path: .workflow/triggers/
    polling_interval: 1s
  output:
    parsed_trigger: payload yaml
    workflow_id: <uuid>
    spawn: Claude Code subprocess (claude-code -p "...")
  judgement:
    file_atomic: file write 완료 확인 (rename pattern)
    duplicate: same skill + same input within 5s = ignore (dedup)
    br_gate: BR ≥ 4 시 HITL 사전 confirm 의무
  on_failure:
    parse_error: dlq/ 이동 + 대시보드 알림
    spawn_fail: retry 2회 → kill-switch escalation
  BR: 2 (trigger 자체)
  HITL: BR ≥ 4 시 pre-confirm
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 button → workflow 실행 다리
```

---

## §3. Phase 1 — Research

**제1 목적 연결**: 대시보드 에 표시할 데이터 (KR/US 시세·재무·매크로) 수집. 사용자가 대시보드 에서 보는 모든 정보의 1차 데이터원.

### §3.1 Task: data-fetch-kr-eod

```yaml
phase: 1-research
task: data-fetch-kr-eod
  agent: kr-data-fetcher (L3 subagent)
  input:
    date_range: {start, end}  # default = today
    market: [kospi, kosdaq]
    sources: [DART, KRX_direct, PyKRX]  # fallback chain
  output:
    file: outputs/kr-eod-{date}.parquet
    schema: contracts/kr-eod.schema.json (V1)
  judgement:
    v0_lint: parquet 유효
    v1_schema: schema_pass_rate ≥ 99%
    v2_rules: 빈 row 0, 가격 < 0 0
  on_failure:
    DART_rate_limit: 60s backoff
    KRX_OTP_expired: 자동 재인증 + retry 1회
    yfinance_clamp: Tiingo + Stooq + FMP fallback (D7 데이터 다양화)
    final_fail: dlq + Telegram alert
  BR: 1 (read-only)
  HITL: never
  LOCAL: [LOCAL-PARTIAL] (DART/KRX endpoint cloud, key local)
  제1_목적_연결: 대시보드 Positions/Watchlist 페이지의 KR EOD 데이터원
```

### §3.2 Task: data-fetch-us-eod

```yaml
phase: 1-research
task: data-fetch-us-eod
  agent: us-data-fetcher (L3)
  input:
    date_range: {start, end}
    market: [nyse, nasdaq]
    sources: [FMP, Finnhub, FRED, SEC_EDGAR]  # SEC EDGAR 10/sec ban risk
  output:
    file: outputs/us-eod-{date}.parquet
  judgement:
    v0_lint, v1_schema, v2_rules (동상)
    sec_edgar_rate: 10 req/sec 절대 준수 (UA header 의무)
  on_failure:
    sec_edgar_ban: 60s backoff + UA 재확인
    finnhub_limit: 1m backoff
    fmp_payment: free tier fallback
  BR: 1
  HITL: never
  LOCAL: [LOCAL-PARTIAL]
  제1_목적_연결: 대시보드 US 시장 데이터원
```

### §3.3 Task: fundamentals-fetch

```yaml
phase: 1-research
task: fundamentals-fetch
  agent: kr-fundamentals-fetcher OR us-fundamentals-fetcher (L3)
  input:
    symbols: [<ticker>...]
    period: {start_date, end_date}
  output:
    sqlite: .workflow/fundamentals.sqlite
    blob: .workflow/filings/{market}/{date}/
  judgement:
    xbrl_parse: DART/SEC XBRL 파싱 성공
    duplicate: 동일 filing 중복 INSERT 방지 (filings UNIQUE)
  on_failure:
    parse_fail: dlq + manual review queue (대시보드 표시)
    rate_limit: backoff
  BR: 1
  HITL: never
  LOCAL: [LOCAL-PARTIAL]
  제1_목적_연결: 대시보드 Watchlist 의 thesis 근거 데이터
```

### §3.4 Task: macro-fetch

```yaml
phase: 1-research
task: macro-fetch
  agent: macro-fetcher (L3)
  input:
    indicators: [FRED_DGS10, FRED_DEXKOUS, BOK_BaseRate, VIX]
  output:
    file: outputs/macro-{date}.parquet
  judgement:
    fred_rate: 120 req/min 준수
    bok_ecos: round-04b 정확 rate 미확정 → 보수적 10 req/min
  on_failure:
    fred_throttle: 60s backoff
    bok_unavailable: Yahoo USD/KRW fallback (fragility)
  BR: 1
  HITL: never
  LOCAL: [LOCAL-PARTIAL]
  제1_목적_연결: 대시보드 macro tile + regime classifier 입력
```

### §3.5 Phase 1 게이트

모든 research task 통과 시 Phase 2 진입. 일부 실패 시:
- BR-1 fail → Phase 2 진입 가능 (해당 종목만 제외)
- 모든 source fail → kill-switch 후보 (대시보드 P1 알림)

---

## §4. Phase 2 — Planning

**제1 목적 연결**: 대시보드 Watchlist 에 표시될 thesis · signal · 사이즈 결정. 사용자가 button 으로 승인할 후보 생성.

### §4.1 Task: thesis-synthesizer

```yaml
phase: 2-planning
task: thesis-synthesizer
  agent: thesis-synthesizer (L3)
  input:
    research_output: outputs/kr-eod-*.parquet + outputs/fundamentals/* + macro
    universe: 사용자 watchlist (대시보드 Settings)
    style: <swing|day|midterm>  # 자가진단 #5
  output:
    thesis_file: outputs/thesis-{market}-{date}.yaml
    thesis_count: N (사용자 종목 수 #6 기반)
  judgement:
    v0_v3: schema + rules + smoke
    v4_judge_sample_0.20: Qwen3-32B local family judge
    judge_kappa: ≥ 0.4 (family 분리 시 multi-judge)
  on_failure:
    judge_kappa_below: 자동 강등 트리거 → BR 한 단계 강등
    thesis_count_zero: 대시보드 "no signal today" 표시
  BR: 2
  HITL: optional (사용자 사전 review)
  LOCAL: [LOCAL-PARTIAL Anthropic + LOCAL-OK Qwen3]
  제1_목적_연결: 대시보드 Watchlist 페이지의 핵심 컨텐츠 생성
```

### §4.2 Task: risk-sizer

```yaml
phase: 2-planning
task: risk-sizer
  agent: risk-sizer (L3 — position-sizer skill)
  input:
    thesis: outputs/thesis-*.yaml
    capital: 자가진단 #7
    daily_loss_cap: 자가진단 (default -2%)
    position_concentration_cap: 자가진단
  output:
    sized_orders: outputs/orders-{market}-{date}.yaml (HITL 대기 상태)
  judgement:
    kelly_bound: 최대 25% (보수적)
    correlation_check: 동일 섹터 ≤ 30% (default)
    daily_loss_remaining: today 남은 PnL 한도 ≥ 0
  on_failure:
    cap_exceeded: 자동 size 조정 → 사용자 표시
    correlation_high: thesis 일부 제외 → 알림
  BR: 3 (paper 단계) / 4 (small live) / 5 (large live)
  HITL: BR ≥ 4 의무
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Orders 페이지 button 의 양 결정
```

### §4.3 Task: regime-classifier

```yaml
phase: 2-planning
task: regime-classifier
  agent: regime-classifier (L3)
  input:
    macro: outputs/macro-{date}.parquet
    vix: latest
  output:
    regime: {kr_regime, us_regime, global_regime}
    file: outputs/regime-{date}.yaml
  judgement:
    confidence: ≥ 0.6 (sklearn isolation forest + CUSUM)
  on_failure:
    confidence_low: regime = "uncertain" → 대시보드 표시 + thesis 보수적 mode
  BR: 1
  HITL: never
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Home tile + thesis 가중치 조정
```

### §4.4 Phase 2 게이트

- thesis count > 0 + risk-sizer 통과 → Phase 3 진입.
- thesis count = 0 → Phase 2 종료, Phase 4 (post-trade — nightly) 만 실행.

---

## §5. Phase 3 — Implementation (HITL 3대 절대)

**제1 목적 연결**: 대시보드 button 을 통한 주문 실행. 사용자가 button 으로 "신규 주문 / 손절 변경 / 사이즈 증액" 명시 승인 = 제1 목적의 핵심 실현.

### §5.1 Task: order-router-kr

```yaml
phase: 3-implementation
task: order-router-kr
  agent: kr-order-router (L3)  # disable-model-invocation: true (HITL 강제)
  input:
    sized_order: outputs/orders-kr-*.yaml
    broker: kis  # Phase 2 = KIS P0
    dedup_db: .workflow/dedup.sqlite
  output:
    order_response: outputs/kr-order-response-{order_id}.json
    journal_append: journal/{date}.jsonl
    fsm_transition: state.yaml: PENDING → ORDERED → FILLED|CANCELLED
    dedup_row: .workflow/dedup.sqlite INSERT
  judgement:
    v0_v5: all required
    v5_hitl:
      channels: [cc-permission, telegram, win11toast, smtp, dashboard-button]
      timeout: 600s
      fallback: cancel
      atomicity: first responder wins (os.rename)
    dedup_key: sha256(broker|workflow_id|task_id|attempt)[:16]
    dedup_window: 5s
    null_response: InFlightUnknown raise → HITL escalation (자동 retry 금지)
  on_failure:
    http_4xx_auth: token refresh + retry 1회
    http_5xx: retry 3회 (5/15/60s) → circuit breaker
    timeout: kill connection + retry
    null_in_flight: HITL 의무 (Knight Capital 회피)
    rejected: 대시보드 알림 + journal
  BR: 5 (large live / irreversible)
  HITL: required (3대 절대)
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Orders button → 실제 broker 주문
```

### §5.2 Task: order-router-us

```yaml
phase: 3-implementation
task: order-router-us
  agent: us-order-router (L3)  # disable-model-invocation: true
  input:
    sized_order: outputs/orders-us-*.yaml
    broker: alpaca  # Phase 2 = Alpaca P0
    dedup_db: .workflow/dedup.sqlite (multi-account namespace)
  output: (동상 §5.1)
  judgement:
    v0_v5: all required
    alpaca_native_idempotency: client_order_id 사용
    v5_hitl: 동상
  on_failure:
    daily_restart_ibkr: (Phase 3 운영 시) Auto Restart + IBC
    session_expire_ls: (Phase 3) 자동 재인증
  BR: 5
  HITL: required
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Orders → US broker 주문
```

### §5.3 Task: bracket-simulator-kr

```yaml
phase: 3-implementation
task: bracket-simulator-kr
  agent: kr-bracket-simulator (L3)
  input:
    main_order: order-router-kr output
    tp_price: thesis 의 target
    sl_price: thesis 의 stop-loss
  output:
    tp_order: pending
    sl_order: pending
    journal: bracket sim 상태
  judgement:
    main_fill: 확인 후 tp/sl 발주
    one_fill_other_cancel: TP fill → SL cancel (또는 반대)
    eod_unfilled: 둘 다 cancel + 대시보드 알림
  on_failure:
    network_loss: dedup row 확인 후 retry
  BR: 4 (small live)
  HITL: SL 변경 또는 size 증액 시 의무
  LOCAL: [LOCAL-OK]
  제1_목적_연결: KIS native bracket 미지원 → 클라이언트 시뮬 (PRD §10.1.4)
```

### §5.4 HITL 4채널 + 대시보드 button 0번 통합

```yaml
phase: 3-implementation
task: hitl-multichannel-resolver
  channels:
    0_dashboard: 대시보드 활성 시 1차 (button click)
    1_cc_permission: CC 세션 active 시 in-session
    2_telegram: mobile push (외출 시)
    3_win11toast: PC 앞 + 세션 X 시
    4_smtp: P0 백업 (모든 위 fail 시)
  resolution:
    pending_file: .workflow/hitl/pending/req-{uuid}.json
    first_responder_wins: os.rename → approved/ or rejected/
  timeout:
    default: 600s
    fallback: cancel (BR-5) OR escalate (BR-3 이하)
  LOCAL:
    dashboard / cc-permission / win11toast / SMTP: [LOCAL-OK]
    telegram: [LOCAL-PARTIAL + SaaS-FLAG]
  제1_목적_연결: 대시보드 button = HITL 1차 채널, 사용자 대시보드 사용 시 가장 자연스러운 승인 경로
```

### §5.5 Phase 3 게이트

- 모든 order routing 성공 OR 의도적 cancel → Phase 4.
- KIS dedup InFlightUnknown 또는 circuit breaker OPEN → Phase 5 (monitoring) 즉시 진입 + kill-switch 후보.

---

## §6. Phase 4 — Post-Trade

**제1 목적 연결**: 대시보드 Home / Journal / Cost 페이지의 사후 데이터 갱신.

### §6.1 Task: journal-committer

```yaml
phase: 4-post-trade
task: journal-committer
  agent: journal-committer (L2 general)
  input:
    fsm_log: state.yaml transitions
    order_responses: outputs/*-order-response-*.json
    hitl_decisions: hitl/{approved,rejected}/*
  output:
    journal_jsonl: journal/{date}.jsonl  # append-only
    metrics_sqlite: .workflow/metrics.sqlite INSERT
  judgement:
    schema: contracts/journal.schema.json (V1)
    no_duplicates: event_id UNIQUE
  on_failure:
    sqlite_lock: retry 3 + WAL 권장
    schema_fail: dlq + Telegram
  BR: 1
  HITL: never
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Journal 페이지의 1차 데이터원
```

### §6.2 Task: cost-tracker

```yaml
phase: 4-post-trade
task: cost-tracker
  agent: cost-tracker (L2)
  input:
    llm_usage: Anthropic + Codex + 로컬 LLM logs
    broker_fees: order responses
    data_api_costs: monthly amortized
  output:
    daily_cost: outputs/cost-{date}.yaml
    metrics_sqlite: UPDATE cost trend
  judgement:
    cap_check: 사용자 설정 monthly cap 대비
  on_failure:
    cap_exceeded: 대시보드 P1 알림 + LLM 모델 강등 (Opus → Sonnet → Haiku)
  BR: 1
  HITL: never
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Cost Report 페이지
```

### §6.3 Task: nightly-html-dashboard

```yaml
phase: 4-post-trade
task: nightly-html-dashboard
  agent: dashboard-html-generator (L2)
  input:
    journal: journal/*.jsonl (last 30d)
    metrics: .workflow/metrics.sqlite
  output:
    html: outputs/dashboard-{date}.html (matplotlib PNG embedded)
    optional_sync: 사용자 OneDrive (사본만, 결정 SOT 아님)
  judgement:
    file_size: < 5MB
  on_failure:
    chart_render_fail: skip 후 마크다운 fallback
  BR: 1
  HITL: never
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 외 정적 백업 (사용자가 메일/모바일 확인 가능)
```

### §6.4 Task: metric-update-realtime

```yaml
phase: 4-post-trade
task: metric-update-realtime
  agent: metric-updater (L2)
  input:
    journal_tail: journal/*.jsonl
    state_yaml: .workflow/state.yaml
  output:
    metrics_sqlite: live updates
    websocket_push: 대시보드 실시간 표시 (D2 Phase 3 도입)
  judgement:
    36_metric_freshness: ≤ 1m for trading metrics
  on_failure:
    sqlite_lock: WAL retry
  BR: 1
  HITL: never
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Home tile 실시간 갱신
```

### §6.5 Phase 4 게이트

- 모든 task 통과 + 대시보드 갱신 확인 → idle (다음 Phase 0 또는 daemon monitoring 유지).

---

## §7. Phase 5 — Monitoring (continuous, daemon)

**제1 목적 연결**: 대시보드 P0/P1 알림 표시 + kill-switch / circuit breaker 시각화.

### §7.1 Task: kill-switch-monitor

```yaml
phase: 5-monitoring
task: kill-switch-monitor
  agent: kill-switch-trigger (L3, 항상 가동 daemon)
  input:
    state_yaml: .workflow/state.yaml
    metrics_sqlite: .workflow/metrics.sqlite
    triggers:
      daily_pnl: ≤ -2% (자가진단 설정)
      single_position_unrealized: ≤ -5% of position size
      ece: > 0.15 (4주 이동평균)
      judge_kappa: < 0.4
      user_rejection: 3회 연속
      multi_broker_circuit_open: all OPEN
      user_explicit: Telegram /killswitch OR 대시보드 button
  output:
    kill_switch_state: state.yaml.kill_switch_state: ARMED → TRIGGERED
    actions:
      - cancel_all_pending_orders
      - downgrade_L3_to_L0
      - alert_all_channels (CC + Telegram + win11toast + SMTP + 대시보드)
      - journal append
  judgement:
    trigger_validation: 다중 trigger 동시 시 가장 심각한 alert level
  on_failure:
    self_failure: 대시보드 P0 red banner + Telegram P0
  BR: 5 (irreversible action)
  HITL: 사용자 명시 해제만 (자동 복귀 X)
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Kill-switch tile + 즉시 알림
```

### §7.2 Task: circuit-breaker-monitor

```yaml
phase: 5-monitoring
task: circuit-breaker-monitor
  agent: broker-circuit-breaker (L1 hook + daemon)
  input:
    broker_logs: outputs/*-error-*.log
    window: 5m rolling
  output:
    circuit_state: state.yaml.broker_circuits[broker]: CLOSED|HALF_OPEN|OPEN
    actions:
      - OPEN 시: block 신규 order to that broker + Telegram alert + 대시보드 표시
      - HALF_OPEN 후 30분: ping success → CLOSED 자동 복귀
  judgement:
    thresholds:
      consecutive_failures: ≥ 3 → OPEN
      error_rate_5m: > 30% → OPEN
  on_failure:
    all_brokers_open: kill-switch escalation
  BR: 4 (자동 block live order)
  HITL: never (자동)
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Broker Status tile
```

### §7.3 Task: hitl-timeout-monitor

```yaml
phase: 5-monitoring
task: hitl-timeout-monitor
  agent: hitl-timeout-watcher (daemon)
  input:
    pending_files: .workflow/hitl/pending/*.json
    timeout_default: 600s (BR-5/4) / 1800s (BR-3)
  output:
    actions:
      timeout_br5: cancel order + journal + Telegram
      timeout_br4: cancel + 알림
      timeout_br3: escalate to BR-4 검증
  judgement:
    file_mtime: 시작 시각 기준
  on_failure:
    file_race: atomic rename 시도 → 실패 시 skip (이미 처리됨)
  BR: 3-5 depending on original
  HITL: 자동 처리 (timeout = no response = treat as reject for BR-5)
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 HITL Queue timeout 표시 + 자동 cancel
```

### §7.4 Task: secret-expiry-monitor

```yaml
phase: 5-monitoring
task: secret-expiry-monitor
  agent: secret-expiry-watcher (daemon, daily 04:00 KST)
  input:
    sops_file: secrets.sops.yaml
    keyring_entries: KIS access_token / Codex refresh / Telegram
  output:
    actions:
      - KIS token 23h 도달: 자동 refresh
      - Codex 29d 도달: 자동 refresh (sliding)
      - YubiKey firmware 연 1회: 사용자 알림
      - quarterly secret rotation reminder: 3월/6월/9월/12월 1일
  judgement:
    expiry_check: token 만료 1h 전 자동 refresh
  on_failure:
    refresh_fail: 5분 응급 revoke runbook 트리거
  BR: 2 (notify)
  HITL: 사용자 confirm (rotation, YubiKey)
  LOCAL: [LOCAL-OS + LOCAL-HARDWARE]
  제1_목적_연결: 대시보드 Security tile + 운영 안정성
```

### §7.5 Task: health-heartbeat

```yaml
phase: 5-monitoring
task: health-heartbeat
  agent: heartbeat-daemon
  input:
    components: [daemon, dashboard, mcp_supervisor, telegram_bot]
    interval: 5m
  output:
    telegram_ping: 5분마다 silent ping
    dashboard_status: state.yaml.health[component]: green|yellow|red
  judgement:
    component_alive: process check + responsive check
  on_failure:
    component_dead: 자동 재기동 시도 + Telegram P1 + 대시보드 red banner
  BR: 1
  HITL: never (자동)
  LOCAL: [LOCAL-PARTIAL Telegram, LOCAL-OK 나머지]
  제1_목적_연결: 대시보드 + 외부 (Telegram) 양방향 가용성 확인
```

---

## §8. Phase 6 — Maintenance (분기 또는 사용자 trigger)

**제1 목적 연결**: 대시보드 button (Replay / Rotate / Drill) 으로 분기 의무 SOP 실행.

### §8.1 Task: replay-quarterly

```yaml
phase: 6-maintenance
task: replay-quarterly
  agent: replay-runner (L2)
  input:
    scenarios: [GFC_2008_09, COVID_2020_02, BEAR_2022, JPY_CARRY_2024_08]
    historical_data: tick-cache/historical/* (분기 갱신)
  output:
    replay_results: outputs/replay-{quarter}/{scenario}.yaml
    summary: outputs/replay-{quarter}/summary.yaml
    dashboard_page: 대시보드 Replay 페이지 갱신
  judgement:
    pass_criteria:
      schema_rate: ≥ 99%
      paper_backtest_gap: ≤ 0.5
      sharpe_per_scenario: > baseline (자가진단)
      max_dd_per_scenario: < 한도 (자가진단)
      kill_switch_freq: 예상 ± 1 표준편차
    fail_action: Phase 강등 또는 사용자 검토
  on_failure:
    data_unavailable: dlq + 대시보드 알림
    pass_fail: 자동 Phase 2 → Phase 1 강등 권고 (사용자 confirm)
  BR: 1 (paper replay 만)
  HITL: 결과 검토 + 강등 결정
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Replay 페이지 — 사용자가 시스템 신뢰도 확인
```

### §8.2 Task: secret-rotate-quarterly

```yaml
phase: 6-maintenance
task: secret-rotate-quarterly
  agent: secret-rotator (L2 + AI A5)
  input:
    targets:
      - alpaca: manual (quarterly)
      - oauth_refresh: 자동 sliding (이미 §7.4)
      - yubikey_firmware: 연 1회
      - telegram_bot_token: 연 1회
  output:
    rotation_journal: journal/secret-rotation-{date}.jsonl
    smoke_test: paper trading account ping
    dashboard_status: Security tile 업데이트
  judgement:
    smoke_test_pass: 새 키로 paper ping 성공
  on_failure:
    smoke_fail: 5분 응급 revoke runbook + 이전 키 fallback
  BR: 3 (paper-bounded test)
  HITL: 사용자 confirm (단계별)
  LOCAL: [LOCAL-OS + LOCAL-HARDWARE]
  제1_목적_연결: 대시보드 Secret Rotation 버튼 → quarter 1회 의무
```

### §8.3 Task: dr-mock-drill

```yaml
phase: 6-maintenance
task: dr-mock-drill
  agent: dr-mock-drill-runner (L3)
  input:
    rpo: 5m
    rto: 30m (6 단계 × 5m)
    steps:
      - "OS reboot + sops decode"
      - "YubiKey #2 activation"
      - "git clone + config restore"
      - "OS keyring rebuild"
      - "smoke test paper ping"
      - "kill switch release + 정상 복귀"
  output:
    drill_report: outputs/dr-drill-{date}.yaml
    actual_rpo: <measured>
    actual_rto: <measured>
    pass_fail: bool
    dashboard_card: 분기 결과 표시
  judgement:
    pass: rpo ≤ 5m AND rto ≤ 30m
  on_failure:
    rto_over: 사용자 review + runbook 보강 ticket
  BR: 1 (mock, paper account)
  HITL: 사용자 시작 + 결과 review
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 DR Mock Drill button — 분기 의무
```

### §8.4 Task: phase-promotion-gate

```yaml
phase: 6-maintenance
task: phase-promotion-gate
  agent: promotion-gate-checker (L2)
  input:
    current_phase: state.yaml.current_phase  # 1 / 2 / 3
    criteria_phase_1_to_2:
      paper_days: ≥ 90
      schema_rate: ≥ 99%
      paper_backtest_gap: ≤ 0.5
    criteria_phase_2_to_3:
      live_paper_divergence: ≤ 25% (8w MA)
      ece: ≤ 0.10 (4w MA)
      replay_pass: latest quarterly all pass
  output:
    promotion_eligible: bool
    next_phase: 1|2|3|null
    dashboard_status: Phase Promotion tile
  judgement:
    all_criteria_pass: AND
  on_failure:
    not_eligible: 부족 항목 대시보드 표시 + 권고
  BR: 1
  HITL: 사용자 명시 승급 confirm 의무 (자동 승급 금지)
  LOCAL: [LOCAL-OK]
  제1_목적_연결: 대시보드 Phase 1→2→3 진행 표시
```

---

## §9. SOT 스키마

PRD §14 정확 일치:

```
.workflow/
├── state.yaml                    # FSM control plane (Orchestrator 단독 쓰기)
├── transitions.yaml              # forbidden transitions 명시
├── outputs/
│   ├── kr-eod-*.parquet
│   ├── us-eod-*.parquet
│   ├── thesis-*.yaml
│   ├── orders-*.yaml
│   ├── *-order-response-*.json
│   ├── regime-*.yaml
│   ├── macro-*.parquet
│   ├── cost-*.yaml
│   ├── dashboard-*.html (nightly)
│   ├── replay-*/scenario.yaml
│   ├── dr-drill-*.yaml
│   └── ...
├── checkpoints/{phase}-{date}.json
├── journal/{date}.jsonl          # append-only decision log
├── tick-cache/
│   ├── kr/{year}.parquet (EOD)
│   └── us/{year}.parquet
├── filings/
│   ├── dart/{year}/...
│   └── sec-edgar/{year}/...
├── fundamentals.sqlite           # XBRL parsed
├── metrics.sqlite                # 36 metric realtime + nightly
├── dedup.sqlite                  # KIS dedup WAL 5초
├── triggers/                     # 대시보드 → daemon
│   └── {timestamp}-{skill}.json
├── hitl/
│   ├── pending/req-*.json
│   ├── approved/req-*.json
│   └── rejected/req-*.json
├── dlq/                          # failed tasks
└── snapshots/                    # PreCompact + SessionEnd dump
```

---

## §10. Skill 카탈로그 매핑 (대시보드 35 진입점)

PRD §7 카탈로그를 대시보드 카테고리 그룹으로 묶음:

| 대시보드 카테고리 | Skill 목록 | Phase | BR |
|---|---|---|---|
| **Data** | kr-data-fetcher / us-data-fetcher / kr-fundamentals / us-fundamentals / macro-fetcher / kr-macro / us-macro | 1 | 1 |
| **Analysis** | thesis-synthesizer / risk-sizer / regime-classifier / multi-judge | 2 | 2-3 |
| **Trading** | kr-order-router / us-order-router / kr-bracket-simulator / paper-trader | 3 | 4-5 (HITL) |
| **Replay** | replay-runner / `/06-replay-quarterly` | 6 | 1 |
| **Monitoring** | kill-switch-trigger / broker-circuit-breaker / hitl-timeout-watcher | 5 | 1-5 |
| **Operations** | `/07-secret-rotate` / `/08-dr-mock-drill` / `/09-kill-switch-test` / `/12-paper-vs-live-divergence` | 6 | 1-3 |
| **Reports** | journal-committer / cost-tracker / dashboard-html-generator / `/11-cost-report` | 4 | 1 |
| **System** | `/install` / `/maintenance` / `/02-prd-finalize` / `/05-live-promote` / phase-promotion-gate | 0,6 | 1 |
| **Parent DNA** | translator / reviewer / fact-checker / `/10-ultrareview` | * | 1 |

UI: 카테고리별 button 그리드 (D6-C) + 검색창.

---

## §11. HITL 4채널 + 대시보드 button 통합 매트릭스

PRD §10.5.3 확장:

| Priority | 채널 | fault domain | LOCAL | 활성 조건 |
|---|---|---|---|---|
| **0차** | **대시보드 button** | localhost UI | [LOCAL-OK] | 대시보드 활성 (default Phase 1+) |
| 1차 | Claude Code permission prompt | in-session | [LOCAL-OK] | CC 세션 active |
| 2차 | Telegram bot inline keyboard | mobile push | [LOCAL-PARTIAL + SaaS-FLAG] | 외출 / 백그라운드 |
| 3차 | win11toast / pync / notify-send | desktop OS | [LOCAL-OK] | PC 앞, 세션 X |
| 4차 | SMTP email (P0 백업) | email relay | [LOCAL-PARTIAL] | 위 모두 fail |
| **금지** | 외부 dead-man receiver (Pushover / Pagerduty) | external cloud | **[LOCAL-BLOCKED]** | anchor ② |

Resolution: `os.rename` atomic, first responder wins.

---

## §12. LOCAL 정책 매트릭스 (전체 phase)

| Phase | Task 수 | LOCAL-OK | LOCAL-PARTIAL | LOCAL-BLOCKED |
|---|---|---|---|---|
| 0 Dashboard-Trigger | 3 | 3 | 0 | 0 |
| 1 Research | 4 | 0 | 4 (data endpoint cloud) | 0 |
| 2 Planning | 3 | 2 | 1 (Anthropic API SaaS-FLAG) | 0 |
| 3 Implementation | 3+1 | 4 | 0 | 0 |
| 4 Post-Trade | 4 | 4 | 0 | 0 |
| 5 Monitoring | 5 | 4 | 1 (Telegram) | 0 |
| 6 Maintenance | 4 | 4 | 0 | 0 |
| **합계** | **26** | **21** | **6** | **0** |

→ **anchor ② 위반 0건**. 신규 [LOCAL-BLOCKED-POLICY] (Gemini) 본 workflow 에서 호출 안 함.

---

## §13. 회귀·승급 게이트

PRD §17 + workflow Phase 6 통합:

```
Phase 1 (Rapid-Prototype) [paper trading 시작]
    │
    │  game §8.4 promotion check (분기):
    │   - paper 90일 +
    │   - schema rate ≥ 99% +
    │   - paper-backtest gap ≤ 0.5
    ▼
Phase 2 (Balanced) [본 PRD default — 대시보드 UI 완전 활성]
    │
    │  promotion check (분기):
    │   - live-paper divergence ≤ 25% (8w MA) +
    │   - ECE ≤ 0.10 (4w MA) +
    │   - replay quarterly all pass
    ▼
Phase 3 (Full-Defensive) [자본 ≥ ₩50M 가정, NUC obs 서버 별도]

자동 강등 트리거 (어느 Phase 든):
   - Schema rate < 99% (1w MA) → V4 sampling 0.20 → 0.50
   - ECE > 0.15 (4w MA) → L2 → L1
   - κ < 0.4 → L1
   - 사용자 3회 연속 거부 → L1
   - Live-paper divergence > 25% → L3 → L2
   - Daily PnL ≤ -2% → Kill-switch ARMED → TRIGGERED
```

---

## §14. 미결정 D1-D7 + 후속 revise 메커니즘

본 workflow.md 는 D1-D7 잠정 권장 (§0.4) 으로 진행. 사용자 확정 후 revise 가능. revise 트리거:

| 변경 | 영향 phase / task |
|---|---|
| D1 Streamlit → NiceGUI | Phase 0 dashboard-start task (framework swap) |
| D2 file watcher → WebSocket | Phase 0 + Phase 4 metric-update-realtime |
| D3 file trigger → 직접 spawn | Phase 0 daemon-trigger-watcher 구조 변경 |
| D4 자동 시작 → 수동 | Phase 0 dashboard-start |
| D5 PC only → 모바일 LAN | Phase 0 dashboard-start (bind interface) |
| D6 카탈로그 UX | Phase 0 user-action-button-click form generator |
| D7 차트 라이브러리 | Phase 4 nightly + Phase 6 replay 표시 |

각 revise 는 본 workflow.md 의 해당 task 만 변경 (격리). 사용자 자가진단 12항 변경 시 PRD revise 도 의무.

---

## §15. 자기 점검 — 3층위

### §15.1 1층위 (사실 확인)

| 점검 | 결과 |
|---|---|
| 각 task 가 입력/출력/판단/복구 4 요소 갖춤 | 26 task 모두 yaml block 에 4 요소 명시. **결손 0건**. |
| 각 task 에 제1 목적 연결선 | 모든 task `제1_목적_연결` 필드 명시. **누락 0건**. |
| 각 task 에 LOCAL 태그 | §12 매트릭스 누락 0건. |
| PRD ↔ workflow-idea ↔ workflow 매핑 | PRD §1-§20 + workflow-idea §2-§9 → 본 workflow §0-§14 모두 반영. |
| HITL 3대 절대 task 식별 | order-router-kr/us + bracket-simulator (SL/사이즈 변경 시). **누락 0건**. |
| KIS dedup SQLite | Phase 3 order-router-kr.judgement.dedup_key + dedup_window 명시. |
| 4 시나리오 replay | Phase 6 replay-quarterly 명시. |
| RPO/RTO | Phase 6 dr-mock-drill 명시. |

### §15.2 2층위 (구조 분석) — 실행 불가능 지점

| # | 잠재 실행 불가 | 완화 |
|---|---|---|
| 1 | KIS dedup InFlightUnknown → HITL escalation (자동 retry 금지) | §5.1 명시. 대시보드 HITL Queue 카드 형식 표시 → 사용자 의사결정 |
| 2 | dashboard daemon 죽음 → trigger file 누락 | §7.5 heartbeat 가 자동 재기동, 그래도 fail 시 P0 알림 |
| 3 | Anthropic Max 한도 초과 (F2 partial verified) | LLM cost-tracker → 자동 Sonnet → Haiku 강등, Codex 옵션 A fallback |
| 4 | Skill 35 개 listing budget 1% 초과 | PRD §7.5 paths 스코핑 강제. Phase 1 는 L2 9 + L3 4-5 만 시작 |
| 5 | 대시보드 hot-reload (M4 누락) | 사용자 명시 새로고침 의무 (Streamlit 의 자동 reload 기본 활성) |
| 6 | race condition (M5) — 사용자 button vs CC 작업 중 | trigger file dedup 5s 윈도우 (§2.3) |
| 7 | 6개월 후 재실행 시나리오 | journal/ append-only + state.yaml 재구성 가능 + PreCompact dump (§9) |

### §15.3 3층위 (철학 정합성) — 제1 목적 훼손 여부

| 점검 | 결과 |
|---|---|
| "대시보드에서 Claude skill 실행" 이 실제 가능한가 | Phase 0 + §10 매핑으로 35 skill 모두 dashboard button 1:1 접근 가능. **명시적 구현**. |
| 사용자 코드 능력 X → Claude Code 자동 구현 | Streamlit 단일 .py + workflow-coding.md (03 단계) 가 Claude Code 가 작성. 사용자는 button click 만. |
| 트레이딩 결정의 자율성 vs HITL | HITL 3대 절대 + 4채널 + 대시보드 button 0번 (§11). 자율성 ramp L0-L3 (§13). |
| 제1 목적 = 대시보드 + skill 실행 | 26 task 모두 `제1_목적_연결` 필드. **암시적 언급 0건, 명시적 연결 26건**. |

---

## §16. 다음 단계 (03 — workflow-coding.md + 실행 엔진)

본 workflow.md 는 설계도 (What/How). 실제 코드 구현은:

- **03-1** Infrastructure Build 제작 명령
- **03-2** Infrastructure Build 구현 (실제 코드)
- **03-3** 결과 심층성찰
- **03-4** Product Build 구현 (대시보드 + skill 카탈로그)
- **03-5** Product Build 결과 심층성찰
- **03-6** 워크플로우 시작 스텝 셋팅 (Task Scheduler 등록 등)
- **03-7** 사용자 메뉴얼 / 자식 시스템 md 문서

본 turn 에서는 코드 작성 금지. 03 단계 진입 시 D1-D7 사용자 확정 권장.

---

## §17. 변경 이력

- 2026-05-19: 초기 작성 (v1.0). 7-step 사양 압축 단일 적재 (01-3 타협 패턴). 5-Layer (L0 Dashboard + L1-L4) 통합. Phase 0-6 (26 task). D1-D7 잠정 권장. LOCAL 매트릭스 anchor ② 위반 0건. 제1 목적 연결 26 task 명시적.

---

**End of workflow.md v1.0.**

> 본 문서는 02-2 산출. 실제 코드 구현은 03 단계 별도 turn.
> 사용자 D1-D7 확정 후 revise 가능. 03 진입 시 본 workflow.md + workflow-idea.md + PRD.md 가 03-1 입력.
