---
id: workflow-idea-v1
stage: 02-1
created_at: 2026-05-19
status: draft
source_files:
  - PRD.md                                          # 본 PRD (편차 명시 후 타협 승인)
  - prompt/prd-research/final-research.md           # 4 라운드 통합
  - prompts/02_workflow/02-1_brainstorm.md          # 사양
notes: |
  01-3 타협 패턴 적용 — 12-step 시퀀스 (회의 + 4회 성찰 + 4회 반영 + 미결정 비교 + 권장안) 압축
  단일 turn 적재. 사용자 승인 패턴은 후속 turn 으로 분리.
  사용자 확정 의도: A 옵션 — 투자·트레이딩용 대시보드 UI 구축 + Claude skill 을 그 안에서 실행.
saas_flag: false
---

# Workflow Idea — 대시보드 UI 중심 자동 투자 시스템

> 02-1 사양 준수: workflow.md 본문 작성 금지. 본 문서는 "아이디어 회의 결과 저장" 단계.
> 확정 결론 금지 — 선택지·근거·트레이드오프 보존.

## §0. 메타

### §0.1 제1 핵심 목적 (모든 아이디어 판단의 절대 목표)

> **"국내, 미국 주식 AI 투자 시스템 구축. 대시보드에서 현재 Claude 에 있는 투자관련 스킬 구현할 수 있도록 해."**

해석 (사용자 명시 의도, 2026-05-19):
- **대시보드 UI** 가 1차 사용자 진입점.
- **투자 관련 Claude skill 들** 이 대시보드 안에서 실행/노출.
- Claude Code (CLI) 백엔드 = workflow 실행 엔진, 대시보드 = UX 표면.

본 문서의 모든 아이디어는 이 제1 목적과 1줄 연결선 명시.

### §0.2 사용자 전제

- 코드 구현 능력 전혀 없음 → Claude Code 가 자동 구현.
- 로컬 컴퓨터 단일 PC (Windows 11 default).
- 자본 ₩10-50M 가정 (Balanced 시나리오).

### §0.3 anchor ② 적용

모든 아이디어에 LOCAL 태그 명시. SaaS 의존 아이디어는 즉시 [LOCAL-BLOCKED] 표시.

---

## §1. 아이디어 회의 구성

### §1.1 아이디어 회의 teammate (가상 구성, 6명)

| Teammate | 역할 | 회의 책임 축 |
|---|---|---|
| **DA — Dashboard Architect** | UI framework 후보 분석 | §2 Dashboard layer |
| **WB — Workflow Backend Engineer** | Claude Code ↔ Dashboard 연결 | §3 통합 layer |
| **SK — Skill Catalog Designer** | 투자 skill 의 dashboard 노출 | §4 Skill UX |
| **DV — Data Visualization Specialist** | 차트·차트 라이브러리·실시간 표시 | §5 시각화 |
| **HX — HITL UX Designer** | HITL 3대 절대를 대시보드에서 처리 | §6 HITL UI |
| **OP — Operator Persona** | 1인 운영자의 실제 사용 흐름 | §7 사용자 journey |

### §1.2 회의 진행 방식

각 teammate 가 본 PRD + final-research.md 의 관련 부분을 4단계 읽기 후, 5-7 개 아이디어 제시. 본 문서는 각 teammate 의 산출을 §2-§7 에 정리.

---

## §2. Dashboard layer — UI Framework 후보

### §2.1 Framework 후보 매트릭스

각 후보에 (핵심 / 제1 목적 연결 / 트레이드오프 / 로컬 실행 적합성) 명시:

| Framework | 핵심 | 제1 목적 연결 | 트레이드오프 | LOCAL |
|---|---|---|---|---|
| **Streamlit** | Python script 기반, 한 파일로 reactive UI | 코드 능력 X 사용자에게 가장 친화적. Claude Code 가 .py 한 파일 작성으로 dashboard 구성 가능 | (+) 학습 곡선 가장 낮음, 풀스택 X / (-) 다중 페이지·세션 제약, 디자인 단순 | [LOCAL-OK] localhost 실행 |
| **Gradio** | ML 모델용 inline UI, 컴포넌트 풍부 | LLM·차트·테이블 빠른 구성 | (+) Streamlit 보다 컴포넌트 다양 / (-) 트레이딩 dashboard 보다 ML demo 적합 | [LOCAL-OK] localhost |
| **NiceGUI** | FastAPI 기반, Vue/Quasar 컴포넌트 자동화 | 풀스택 가능 + reactive 강력 | (+) 다중 페이지 / WebSocket / 풀 reactive / (-) Streamlit 대비 학습 비용 | [LOCAL-OK] localhost |
| **Plotly Dash** | 차트 중심, Flask 기반 | 트레이딩 차트에 최적 (Plotly 풍부) | (+) 시각화 압도적 / (-) UI 다른 컴포넌트는 모자람 | [LOCAL-OK] localhost |
| **FastAPI + Vanilla JS/HTMX** | 백엔드 API + HTML 직접 | 가벼움, 커스텀 자유 | (+) 의존 최소 / (-) 코드량 많음 — 코드 능력 X 사용자 부담 | [LOCAL-OK] localhost |
| **Electron + React** | Desktop app 패키징 | 진짜 desktop "앱" 느낌 | (+) 사용자 진입 직관적 / (-) 가장 무겁고 빌드·배포 복잡 | [LOCAL-OK] |
| **Tauri + Vue** | Rust 기반 가벼운 desktop | Electron 의 가벼운 대안 | (+) 메모리 적음 / (-) Rust 빌드 환경 — 사용자 자동 구현 부담 | [LOCAL-OK] |
| **Textual (TUI)** | 터미널 UI | CLI 친화, 가장 가벼움 | (+) Claude Code 와 동일 환경 / (-) 차트·테이블 한정 — 트레이딩 dashboard UX 부족 | [LOCAL-OK] |
| **Jupyter + voila** | Notebook → Web app | data scientist 친화 | (+) 분석 + UI 동시 / (-) 다중 사용자 X, 트레이딩 안정성 부족 | [LOCAL-OK] |

**상충 — 미결정**:
- Streamlit vs NiceGUI vs Plotly Dash 셋 중 어느 것이 1인 운영자 트레이딩 dashboard 에 최적? — §10 미결정 사항 D1.

### §2.2 다중 페이지 구조 후보

| 페이지 | 목적 | 핵심 컴포넌트 |
|---|---|---|
| Home | 일일 PnL / Open positions / Kill-switch state | KPI 카드 + 차트 |
| Positions | KR + US 현재 보유 | 테이블 + 종목별 drilldown |
| Watchlist | thesis 후보 / signal | 테이블 + thesis 표시 |
| Orders | pending / approved / rejected | 테이블 + 액션 button (HITL) |
| Journal | decision log | JSONL viewer (검색 가능) |
| Skills | Claude skill 카탈로그 | 버튼 그리드 + 실행 폼 |
| Replay | 4 시나리오 replay 결과 | 차트 + 비교 |
| Settings | 자가진단 12항 + L0-L3 ramp | 폼 |
| HITL Queue | 대기중 HITL 요청 | 카드 + Approve / Reject |
| DR | mock drill / 시크릿 rotation 상태 | 상태 표시 |

### §2.3 통신 방식

대시보드 ↔ Claude Code 백엔드 통신:

| 방식 | 장점 | 단점 | LOCAL |
|---|---|---|---|
| **File watcher** (대시보드가 .workflow/ 파일 변화 polling 또는 inotify) | Claude Code 와 완전 격리, 가장 안전 | 실시간성 낮음 (1초 polling) | [LOCAL-OK] |
| **REST API** (FastAPI 백엔드 + 대시보드 호출) | 명확한 인터페이스 | 백엔드 추가 layer | [LOCAL-OK] |
| **WebSocket** (실시간 push) | 실시간 | 복잡성 ↑ | [LOCAL-OK] |
| **MCP server (HTTP/SSE)** (대시보드 = MCP client) | Claude Code 와 동일 프로토콜 | round-02 PI-A6: HTTP/SSE 자동 재연결 5회 한계 | [LOCAL-PARTIAL] |
| **subprocess 호출** (대시보드 button → `claude-code -p "skill 호출"` subprocess) | 즉시 실행 | 세션 격리, 결과 회수 어려움 | [LOCAL-OK] |

**상충 — 미결정**:
- File watcher (안전) vs WebSocket (실시간) 선택 → §10 D2.

---

## §3. 통합 layer — Claude Code ↔ Dashboard

### §3.1 Skill 실행 경로 후보

| 경로 | 흐름 | LOCAL |
|---|---|---|
| **Pattern α: 대시보드 → file trigger → daemon → Claude Code subprocess** | 대시보드 button → `.workflow/triggers/{skill}.json` 생성 → daemon watcher → `claude-code -p "..."` subprocess | [LOCAL-OK] |
| Pattern β: 대시보드 → MCP server (자체) → Claude Code → workflow | 대시보드가 MCP server 도 호스팅, Claude Code 가 MCP 호출 | [LOCAL-OK] |
| Pattern γ: 대시보드 → Claude Code CLI 직접 spawn | 대시보드 process 가 직접 claude-code CLI spawn | [LOCAL-OK] |
| Pattern δ: 대시보드 = Claude Code 의 Skill (Claude 자체에서 호출) | Claude Code 안에서 dashboard skill = 가능하나 사용자 UX 가 아님 (Claude Code 가 트리거) | [LOCAL-OK 단 UX X] |

**상충 — 미결정**:
- Pattern α (안전, daemon SOT 패턴 일치) vs Pattern γ (직관적) → §10 D3.

### §3.2 SOT 와 대시보드 동기화

대시보드는 **읽기만** (anchor PRD §1.4: SOT writer = Orchestrator only). 대시보드 ↔ SOT:

- `state.yaml` 읽기 → 현재 phase / state 표시.
- `journal/*.jsonl` tail → 실시간 decision log.
- `tick-cache/*.parquet` → 차트.
- `hitl/pending/*.json` → HITL queue 표시.
- 사용자 button → `hitl/pending/*.json` → `hitl/approved/*.json` (atomic rename) — 이 한 가지만 대시보드 SOT 쓰기 허용.

### §3.3 daemon 통합

PRD §1.4 L1 daemon layer 가 대시보드의 backend:
- daemon = market monitor + order router + MCP supervisor + dashboard backend (선택적).
- 사용자가 PC 부팅 후 자동 시작 (Windows Task Scheduler / launchd).

### §3.4 인증

로컬 only 이지만:
- 대시보드 localhost 만 bind (외부 접근 차단).
- 사용자 비밀번호 (단순 BASIC auth 또는 폼).
- 다중 PC 동기화 시 (round-05) 추가 보안.

---

## §4. Skill UX — Dashboard 안에서 Claude skill 실행

### §4.1 Skill 카탈로그 표시

PRD §7.2-7.3 의 L2 general 9 + L3 domain 12 + L4 commands 14 = 총 35 진입점을 대시보드에 어떻게 노출?

| 아이디어 | 핵심 | 트레이드오프 |
|---|---|---|
| **버튼 그리드** | 35 skill 모두 버튼으로 노출, 카테고리 별 그룹 | (+) 직관적 / (-) 35 개 부담 — 카테고리 필수 |
| **검색창 + 자동완성** | skill name 검색 → 실행 | (+) 빠름 / (-) 사용자가 이름 알아야 함 |
| **컨텍스트 메뉴** | 종목 / 포지션 우클릭 → 관련 skill 표시 | (+) 컨텍스트 인지 / (-) 구현 복잡 |
| **AI 추천** | 현재 state 기반 추천 skill 표시 | (+) UX 진보 / (-) over-engineering — 시작 단계 부적합 |
| **Wizard flow** | 처음 사용자에게 일련의 step-by-step (예: paper trade 시작) | (+) 진입 장벽 ↓ / (-) 숙련자에게 답답 |

권장: **버튼 그리드 (카테고리별) + 검색창** 조합. Wizard 는 Phase 1 (Rapid-Prototype) 한정.

### §4.2 Skill 실행 폼

각 skill 실행 시 필요한 input:

| Skill 예시 | Input |
|---|---|
| `/04-paper-trade-start` | (선택) 시작 일자, 자본 |
| `kr-order-router` | 종목 / 수량 / 가격 (HITL 강제) |
| `/06-replay-quarterly` | 시나리오 선택 (4 중) |
| `position-sizer` | 자본 비중 / Kelly param |
| `regime-classifier` | (자동) |

폼 컴포넌트: 자동 schema → 폼 생성 (skill 의 frontmatter 파싱).

### §4.3 결과 표시

| Skill 종류 | 결과 표시 |
|---|---|
| 차트 생성 | Plotly inline |
| Thesis | Markdown render |
| Order placement | 카드 + 상태 progress |
| Cost report | 테이블 + 시계열 |
| HITL request | inline 모달 또는 별도 queue 페이지 |

### §4.4 진행 상황 (long-running task)

paper trade replay 같은 long-running task → progress bar + ETA. WebSocket 또는 SSE 권장.

---

## §5. 데이터 시각화 — 차트 layer

### §5.1 차트 라이브러리

| Library | 적합도 | LOCAL |
|---|---|---|
| **Plotly** | 트레이딩 차트 최강 (candle / volume / indicators) | [LOCAL-OK] |
| matplotlib | 정적 차트 | [LOCAL-OK] |
| bokeh | 실시간 streaming | [LOCAL-OK] |
| altair | 통계 차트 | [LOCAL-OK] |
| lightweight-charts (TradingView) | 트레이더 친화 | [LOCAL-OK] JS lib |

권장: **Plotly + lightweight-charts** 조합 (실시간은 lightweight-charts, 분석은 Plotly).

### §5.2 핵심 차트 카탈로그

PRD §10.5.1 36 metric 중 dashboard 핵심:
- Daily PnL trend (30d)
- Drawdown curve
- Open positions allocation pie
- Schema pass rate trend
- HITL escalation count (heatmap)
- Judge κ trend (multi-judge)
- 4 시나리오 replay 비교 (Sharpe / DD / Calmar)
- Broker error rate 5m
- Circuit breaker state history

### §5.3 실시간 표시

대시보드 실시간성 요구:
- Daily PnL: 5분 polling (KIS 실시간 시세 활성 시 1분).
- Kill-switch state: WebSocket push.
- HITL queue: WebSocket push.
- Journal tail: SSE.

---

## §6. HITL UI — 대시보드 안에서 HITL 3대 절대 처리

### §6.1 PRD §10.5.3 4단계 HITL 채널 확장

기존 4채널 (CC permission + Telegram + win11toast + SMTP) 외에:
- **대시보드 자체 = HITL channel 0번** (사용자가 대시보드 보고 있을 때 1차 채널).
- 대시보드 button → atomic rename `hitl/pending/ → hitl/approved/` 또는 `rejected/`.
- 첫 응답자 win (CC permission / Telegram / 대시보드 / win11toast / SMTP 중 어느 채널이든).

### §6.2 HITL queue 페이지

- 카드 형식 표시: (요청 시각 / skill / input / BR level / timeout 남은 시간).
- Approve / Reject button.
- 상세 보기 (input 전체 yaml).
- 거부 시 사유 입력 (자동 저널).

### §6.3 신규 주문 / 손절 변경 / 사이즈 증액 (3대 절대) 시각화

- 신규 주문: 종목 / 수량 / 가격 / 예상 PnL impact + 차트.
- 손절 변경: 기존 SL → 새 SL diff + 영향 분석.
- 사이즈 증액: 기존 size → 새 size diff + 자본 비중.

각 결정 화면 = **차트 + 숫자 + 1줄 thesis 요약** 동시 표시 (Goodhart 회피 — 메트릭만 보지 않음).

---

## §7. 사용자 journey

### §7.1 1인 운영자 일일 흐름

```
[ 아침 KST 8:30 ]
사용자 PC 부팅 → daemon 자동 시작 (Task Scheduler)
대시보드 자동 열림 (브라우저 localhost:8501 또는 desktop window)
→ Home 페이지: 어제 PnL / Open positions / Kill-switch state 확인

[ 9:00 KST 개장 ]
daemon = KR EOD 데이터 fetch trigger
대시보드 = "데이터 fetching" progress bar
완료 후 = "thesis 분석 가능" 표시

[ 9:15 ~ 10:00 KST ]
사용자 = Watchlist 페이지 → thesis 후보 검토
관심 종목 → "Order" button → HITL 요청 → 대시보드 button 응답 또는 Telegram
주문 fill → Positions 업데이트

[ EOD KST 15:30 ]
KR 마감 → journal commit → nightly HTML dashboard 생성 → 사용자 검토

[ 22:30 KST = 09:30 ET 개장 ]
US 마찬가지로 (PC trading-hours 가용성 가정 default = 일부만)
24h 가용성 사용자 → IBKR 자동 + 대시보드 mobile 접근

[ 분기 1회 ]
/06-replay-quarterly 버튼 → 4 시나리오 replay → 결과 페이지 표시
/07-secret-rotate 버튼
/08-dr-mock-drill 버튼
```

### §7.2 신규 사용자 onboarding

1. 설치 (Claude Code + 대시보드 framework 자동 설치 by Claude).
2. `/install` slash command → 자가진단 12항 폼.
3. 대시보드 자동 열림.
4. paper trading 시작 (Phase 1) — wizard flow.
5. 90일 paper → Phase 2 승급 게이트 대시보드 button.

### §7.3 외출 시 흐름

- 모바일 = Telegram bot (PRD §10.5.5).
- HITL 요청 도착 → Telegram inline keyboard.
- 사용자가 위치 무관 대응.
- 대시보드는 PC 복귀 시 동기화 확인.

---

## §8. workflow.md 단계 구조 후보 (02-2 입력)

### §8.1 단계 흐름 (대시보드 진입점 기준)

```
phase: dashboard-trigger
  task: user-action-dashboard
    input: 대시보드 button click → trigger file (.workflow/triggers/{skill}.json)
    output: trigger 인식
    judgement: skill name 유효성, BR level 결정
    on_failure: 에러 메시지 대시보드 표시

phase: research
  task: data-fetch-kr / data-fetch-us / fundamentals-fetch / macro-fetch
    input: trigger 파라미터 (시장 / 기간 / 종목)
    output: outputs/*.parquet, outputs/*.json
    verification: V0-V1 (schema)
    BR: 1 (read-only)

phase: planning
  task: thesis-synthesis / risk-sizing / regime-classification
    input: research outputs
    output: outputs/thesis-*.yaml
    verification: V0-V3 + V4 sampling 0.20
    BR: 2-3
    HITL: BR-3 escalation only

phase: implementation
  task: order-routing (kr / us)
    input: thesis approved
    output: order placement + dedup row + journal append
    verification: V0-V5 strict (HITL 3대 절대)
    BR: 5
    HITL: 의무 (4채널 + 대시보드 button)
    on_failure: KIS dedup InFlightUnknown → HITL escalation, Saga cancel pending

phase: post-trade
  task: journal-commit / cost-track / metric-update
    input: order fill 결과
    output: journal/*.jsonl + metrics.sqlite + dashboard.html (nightly)
    verification: V0-V1
    BR: 1

phase: monitoring (continuous, daemon)
  task: kill-switch-check / circuit-breaker / hitl-timeout / secret-expiry
    input: state.yaml + metrics.sqlite
    output: alert (Telegram / win11toast / 대시보드 push)
    BR: 2

phase: maintenance (분기)
  task: replay-quarterly / secret-rotate / dr-mock-drill
    input: 사용자 trigger
    output: 결과 report → 대시보드 표시
    BR: 1-2
```

### §8.2 대시보드 ↔ workflow 매핑

각 dashboard button 이 workflow 의 어느 phase/task 와 1:1 매핑되도록 설계:

| Dashboard 영역 | Workflow phase/task |
|---|---|
| Skills 페이지 버튼 | dashboard-trigger phase |
| Watchlist | research + planning phases (자동 polling) |
| Orders 페이지 button | implementation phase (HITL 강제) |
| HITL Queue | implementation phase의 hitl/pending/ |
| Replay 페이지 | maintenance phase |
| Settings | dashboard-trigger phase의 config sub-task |
| Home | post-trade + monitoring phases 결과 표시 |

---

## §9. anchor ②: 로컬 실행 적합성 종합

본 문서 모든 아이디어 LOCAL 태그 요약:

| 카테고리 | [LOCAL-OK] | [LOCAL-PARTIAL] | [LOCAL-BLOCKED] |
|---|---|---|---|
| Dashboard framework (9) | 9 | 0 | 0 |
| 통신 방식 (5) | 4 | 1 (MCP HTTP/SSE) | 0 |
| Skill 실행 경로 (4) | 4 | 0 | 0 |
| 차트 라이브러리 (5) | 5 | 0 | 0 |
| HITL channel | 4 (CC / 대시보드 button / win11toast / SMTP) | 1 (Telegram bot) | 0 |
| 실시간 통신 | WebSocket / SSE / polling 모두 [LOCAL-OK] | - | - |
| 외부 dashboard SaaS (Tableau / Power BI / Looker) | - | - | **all [LOCAL-BLOCKED]** |
| Cloud notification dashboard | - | - | [LOCAL-BLOCKED] |
| Cloud-hosted Streamlit / Gradio Hub | - | - | [LOCAL-BLOCKED] |

→ **로컬 실행 위반 0건**. anchor ② 통과.

---

## §10. 미결정 사항 (사용자 선택 필요)

본 §10 은 02-2 (workflow.md 작성) 진입 전 또는 직후 사용자 결정 필요한 미결정 항목 + 선택지 비교.

### D1. Dashboard framework 선택

**선택지**:
- **D1-A: Streamlit** — 학습 곡선 최저, Claude Code 가 단일 .py 작성 가능. 다중 페이지·세션 제약.
- **D1-B: NiceGUI** — FastAPI 기반, reactive 강력, 다중 페이지 가능. 학습 비용 ↑.
- **D1-C: Plotly Dash** — 차트 압도적, 다른 컴포넌트 부족.
- **D1-D: Electron + React** — desktop 앱 느낌, 진입 직관적. 빌드·배포 가장 복잡.

| 기준 | D1-A | D1-B | D1-C | D1-D |
|---|---|---|---|---|
| 학습 곡선 | 최저 | 중 | 중 | 최고 |
| 다중 페이지 | 제한적 | ✓ | ✓ | ✓ |
| 차트 | 보통 | 보통 | 최강 | 자유 |
| 데스크탑 앱 느낌 | X | X | X | ✓ |
| Claude 자동 구현 부담 | 최저 | 중 | 중 | 최고 |
| 시작 단계 적합 | ✓ Phase 1 | Phase 2 | Phase 2 | Phase 3 |
| 로컬 실행 | localhost | localhost | localhost | desktop |

**잠정 권장**: D1-A (Streamlit) Phase 1 시작 → 필요 시 D1-B (NiceGUI) 승급. 사용자 확정 필요.

### D2. 통신 방식 선택

**선택지**:
- **D2-A: File watcher (polling)** — 가장 안전, 1초 latency 허용.
- **D2-B: WebSocket** — 실시간, 복잡성 ↑.
- **D2-C: REST API + polling** — 단순, polling 비용.

| 기준 | D2-A | D2-B | D2-C |
|---|---|---|---|
| 실시간성 | 1s | <100ms | 1-5s |
| 안전성 | 최고 (격리) | 중 | 중 |
| 구현 복잡도 | 최저 | 최고 | 중 |
| 대시보드 부담 | 적음 | 중 | 중 |

**잠정 권장**: D2-A (File watcher) Phase 1-2, D2-B (WebSocket) Phase 3 차차 도입. 사용자 확정 필요.

### D3. Skill 실행 경로 선택

**선택지**:
- **D3-α: File trigger + daemon + Claude Code subprocess** (가장 안전).
- **D3-β: 대시보드 MCP server 호스팅** (Claude Code 가 호출).
- **D3-γ: 대시보드 직접 Claude Code spawn** (가장 직관).
- **D3-δ: Claude Code 안에서 dashboard skill** (UX 가 아님).

**잠정 권장**: D3-α (daemon SOT 패턴 일치, PRD §6.1 호환). 사용자 확정 필요.

### D4. 대시보드 시작 방법

**선택지**:
- **D4-A**: PC 부팅 시 자동 (Task Scheduler) + 브라우저 자동 열림.
- **D4-B**: 사용자 명시 (바로가기 클릭).
- **D4-C**: Telegram bot `/dashboard` command → 링크 응답.

**잠정 권장**: D4-A (자동) + 사용자 disable 옵션. 사용자 확정 필요.

### D5. 모바일 접근

**선택지**:
- **D5-A**: 모바일 접근 X (PC 만, Telegram bot 으로 대체).
- **D5-B**: localhost 만 + 같은 Wi-Fi 의 모바일 접근 허용.
- **D5-C**: 외부 IP + reverse proxy + 인증 (보안 위험).

**잠정 권장**: D5-A (PC + Telegram bot) Phase 1-2, D5-B Phase 3 사용자 결정. **D5-C 는 anchor ② 흔들 가능 — BLOCKED 추정**. 사용자 확정 필요.

### D6. Skill 카탈로그 UX

**선택지**:
- **D6-A**: 버튼 그리드 (카테고리별).
- **D6-B**: 검색창 + 자동완성.
- **D6-C**: A + B 조합.
- **D6-D**: AI 추천 (over-engineering 위험).

**잠정 권장**: D6-C. 사용자 확정 필요.

### D7. 차트 라이브러리

**선택지**:
- **D7-A**: Plotly (분석 차트) + lightweight-charts (실시간 candle).
- **D7-B**: Plotly only.
- **D7-C**: matplotlib only (정적).

**잠정 권장**: D7-A. Phase 1 은 D7-B 만으로 시작. 사용자 확정 필요.

### D8. PRD 의 모든 구현 디테일이 dashboard 와 어떻게 연결?

본 issue 는 01-3 편차 (PRD 가 구현 디테일 포함) 의 연쇄. workflow.md 작성 시:
- PRD §10 외부 연동 (Broker / Data / LLM / Auth / Obs) → workflow 의 implementation phase 의 각 task 와 1:1 매핑 (이미 §8.1 에 골격).
- PRD §13 토큰 예산 → workflow 의 metric inventory + cost-tracker skill 트리거.
- PRD §14 데이터 모델 → workflow 의 SOT 스키마 정확 일치.
- PRD §15 디렉토리 구조 → workflow 의 file path 정확 일치.

→ workflow.md 가 PRD 와 정합되도록 작성하면 됨. 별도 결정 불필요.

---

## §11. 자기 점검 — 3층위

### §11.1 1층위 — 사실 확인

| 점검 | 결과 |
|---|---|
| PRD.md 모든 요구사항 ↔ workflow-idea 매핑 | §8.2 매핑 표 작성. PRD §1-§20 모두 §2-§7 또는 §8 에 반영. **누락 0건**. |
| final-research.md 핵심 매핑 | §2-§9 모두 final-research §1-§6 인용 가능. |
| 제1 핵심 목적 ↔ 아이디어 매핑 | 모든 §2-§7 아이디어가 "대시보드 UI + Claude skill 호출" 과 연결. **연결 없는 아이디어 0건**. |
| LOCAL 태그 부여 | §9 매트릭스 누락 0건. |

### §11.2 2층위 — 구조 분석

workflow.md 작성 시 무너질 지점:
1. **D1-D7 미결정 사항** — 사용자 답변 전 잠정 권장으로 진행 시 후속 revise 비용.
2. **PRD 의 4-Layer (daemon / orch / sub / fork) ↔ Dashboard layer 의 통합** — Dashboard 가 5번째 layer 인가, 혹은 L1 daemon 의 하위인가? **답: L1 daemon 의 부속 UI layer + 사용자 진입점** (§3.3 명시).
3. **HITL 채널 1번 = CC permission vs 0번 = 대시보드 button** — 우선순위 충돌. **답**: 대시보드 활성 시 0번 우선, 비활성 시 1번 (§6.1).
4. **Skill 카탈로그 35개 dashboard 노출** — 부담 → 카테고리 그룹 의무.

### §11.3 3층위 — 역방향 점검 (놓친 것)

workflow 설계에 필요하지만 본 idea 에 없는 것:

| # | 누락 |
|---|---|
| M1 | **대시보드 자체의 인증 / 보안** — 사용자 비밀번호 / 세션 만료 / CSRF 등 명시 부족 (§3.4 만 언급). |
| M2 | **대시보드 종료 시 daemon 상태** — 대시보드 닫혀도 daemon 은 계속? 사용자 행동 default. |
| M3 | **다중 사용자** — 본 PRD 는 1인 운영자 가정이나 가족·법인 등 후속 시나리오 미설계. |
| M4 | **대시보드 자체 hot-reload** — Claude Code 가 dashboard 코드 수정 시 사용자 새로고침 의무? 자동? |
| M5 | **대시보드 ↔ Claude Code 의 race condition** — 사용자가 button 누른 시점에 Claude Code 가 다른 작업 중이면? |
| M6 | **대시보드 로그 보존** — UI 로그 (button click 등) 별도 보관? |
| M7 | **사용자 부재 시 대시보드 표시** — HITL 응답 timeout 시 자동 cancel 처리는 PRD §11 명시되어 있으나 대시보드 표시 방식 미설계. |
| M8 | **대시보드 그래프 시간대 처리** — KST / ET / UTC 혼재. 사용자 토글? |
| M9 | **Phase 승급 ↔ 대시보드** — Phase 1 → 2 승급 시 대시보드 UI 가 자동 변하는가? 사용자 명시? |
| M10 | **대시보드 실패 시 fallback** — 대시보드 crash 시 Claude Code CLI 만으로 시스템 가용? **본 PRD 의 답: Yes** — CLI 가 1차, dashboard 는 UX 표면. |

→ M1-M10 모두 02-2 workflow.md 작성 시 단계에 반영 또는 D-필드로 추가 필요. M3 는 round-05 의존.

---

## §12. 다음 단계 (02-2) 준비 사항

### §12.1 02-2 입력 자료
- 본 workflow-idea.md (이 문서)
- PRD.md
- prompt/prd-research/final-research.md
- `.claude/skills/workflow-generator/SKILL.md` (도구)

### §12.2 02-2 권장 진행 방식
1. 미결정 D1-D7 잠정 권장 사용 (사용자 확정 전, workflow.md 본문에 D-필드 명시 + 후속 revise 가능 표시).
2. workflow-generator skill 호출 또는 직접 작성 (01-3 타협 패턴 적용 시 직접 작성 가능).
3. workflow.md 저장 위치: `/prompt/workflow.md`.
4. 단계 구성: §8.1 기반 (dashboard-trigger / research / planning / implementation / post-trade / monitoring / maintenance).
5. 각 단계에 제1 핵심 목적 연결선 명시 + LOCAL 태그.

### §12.3 02-2 진입 전 사용자 결정 권장

D1 (Streamlit / NiceGUI / Dash / Electron) 만이라도 사용자 확정하면 workflow.md 가 더 구체적으로 작성 가능. 다만 잠정 권장 D1-A (Streamlit) 으로 진행 후 revise 도 가능.

---

## §13. 변경 이력

- 2026-05-19: 초기 작성. 12-step 사양 압축 적재 (01-3 타협 패턴). 6 teammate 가상 구성. 미결정 8항 (D1-D8). 누락 10항 (M1-M10). PRD §1-§20 + final-research.md 매핑.

---

**End of workflow-idea.md draft v1.0.**

> 본 문서는 02-1 산출. workflow.md 본문 작성은 02-2 별도 turn.
> 사용자 D1-D7 결정 또는 잠정 권장 승인 시 02-2 진입 가능.
