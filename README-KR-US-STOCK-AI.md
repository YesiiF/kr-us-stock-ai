# KR + US Stock AI Investment Automation System

> Local Claude Code 기반 AI agentic workflow automation system.
> 한국 + 미국 주식 AI 투자 — 대시보드에서 Claude skill 을 직접 호출.

[English](#english) · [한국어](#한국어)

---

## 한국어

### 한 줄 소개

**대시보드 버튼을 누르면 Claude Code 가 주식 시장 데이터를 가져와 thesis 를 만들고, HITL(휴먼 인 더 루프) 승인 후 주문하는 자동화 시스템**. 모든 작업은 사용자 로컬 PC 에서만 작동.

### 가장 빠른 시작 (1 분)

```bash
# 0. 의존성 설치 (최초 1회)
pip install -e ".[dev,dashboard]"

# 1. 대시보드 열기
streamlit run engine/dashboard/streamlit_app.py
# 브라우저에서 http://localhost:8501 자동 열림

# 2. 또는 자연어 명령으로 진입
python -c "from engine.router import StartRouter; from pathlib import Path; \
  r = StartRouter(Path('.')); print(r.route('시작하자').message_ko)"
```

### 핵심 기능

| 기능 | 진입 방법 |
|---|---|
| **대시보드 열기** | `시작하자` / `dashboard` / `대시보드` |
| **페이퍼 트레이딩 시작** | `페이퍼 트레이딩 시작` / `start paper` |
| **현재 상태 조회** | `상태` / `status` |
| **분기 리플레이** | `리플레이` / `replay` |
| **비용 리포트** | `비용 리포트` / `cost report` |
| **라이브 승급 검토** | `라이브 승급` (HITL 확인 필요) |
| **시크릿 회전** | `시크릿 회전` (HITL 확인 필요) |
| **DR 모의 훈련** | `드릴` / `dr drill` |
| **킬 스위치 모의** | `킬스위치 모의` (HITL 확인 필요) |

### 절대 원칙 (지키는 것)

1. **품질 절대우선** — 속도·토큰 비용 무시. 최종 결과물의 품질만 봅니다.
2. **로컬 실행 불변** — 모든 데이터·시크릿·결정 로그는 PC 안에만. 클라우드 호스팅 금지.
3. **HITL 3대 절대** — **신규 주문 / 손절 변경 / 사이즈 증액** 은 어떤 자율 단계에서도 사용자 명시 승인 필요.
4. **단일 SOT** — `state.yaml` 은 Orchestrator 한 명만 쓰기. 다중 에이전트 동시 작동 시에도 데이터 불일치 0.

### 안전 장치

- **Kill switch**: 일일 PnL ≤ -2% 또는 사용자 명시 `/killswitch` 시 모든 주문 즉시 차단.
- **Circuit breaker**: broker 연속 실패 ≥ 3회 또는 5분간 에러율 > 30% 시 자동 차단.
- **KIS dedup**: 같은 주문이 두 번 나가지 않도록 SQLite 5초 윈도우 방어 (Knight Capital 2012 회피).
- **5채널 HITL**: dashboard / Claude Code permission / Telegram / win11toast / SMTP — 첫 응답자가 결정. 자리에 없어도 외출 중 모바일로 응답 가능.

### 어떤 단계인가?

본 시스템은 **Phase 1 → 2 → 3** 점진 강화. 자가진단 12 항을 마치면 PRD § 4 에서 어느 Phase 로 시작할지 안내합니다.

| Phase | 적합 조건 | 구현 기간 |
|---|---|---|
| **Phase 1 Rapid-Prototype** | 검증 / 자본 < ₩10M | 1-2 주 |
| **Phase 2 Balanced (Default)** | 자본 ₩10-50M, 1인 운영 | 4-6 주 |
| **Phase 3 Full-Defensive** | 자본 ≥ ₩50M, 24/7, NUC 별도 | 8-12 주 |

### 더 알아보기

- **사용자 메뉴얼**: [USER-MANUAL-KR-US-STOCK-AI.md](USER-MANUAL-KR-US-STOCK-AI.md) — `시작하자` 한 마디부터 분기 SOP 까지
- **아키텍처**: [ARCHITECTURE-KR-US-STOCK-AI.md](ARCHITECTURE-KR-US-STOCK-AI.md) — 5-Layer + SOT + RLM + ADR 14건
- **PRD**: [PRD.md](PRD.md) — 1988 줄 정식 명세
- **부모 시스템**: [AgenticWorkflow](README.md) — 본 시스템이 상속받은 프레임워크

---

## English

### One-liner

**Press a button on the dashboard, Claude Code fetches market data, synthesizes a thesis, gets your HITL approval, and routes the order.** Everything runs on your local PC — no cloud hosting.

### Fastest start (1 minute)

```bash
# 0. Install (once)
pip install -e ".[dev,dashboard]"

# 1. Open the dashboard
streamlit run engine/dashboard/streamlit_app.py
# Browser opens http://localhost:8501

# 2. Or use the natural-language router
python -c "from engine.router import StartRouter; from pathlib import Path; \
  r = StartRouter(Path('.')); print(r.route('start dashboard').message_ko)"
```

### What you can do (10 product modes)

| Mode | How to invoke |
|---|---|
| Open dashboard | `시작하자` / `start` / `dashboard` |
| Start paper trading | `start paper` / `페이퍼 트레이딩 시작` |
| Show current state | `status` / `상태` |
| Run quarterly replay | `replay` / `리플레이` |
| Cost report | `cost report` / `비용 리포트` |
| Promote to live | `promote to live` (HITL confirmation) |
| Rotate secrets | `secret rotate` (HITL confirmation) |
| DR drill | `dr drill` / `드릴` |
| Kill switch test | `kill switch test` (HITL confirmation) |
| Inspect divergence | `divergence` / `페이퍼 라이브 비교` |

### Absolutes

1. **Quality first** — speed and token cost are ignored.
2. **Local-only** — SOT, secrets, decision log live on your PC. Cloud hosting forbidden.
3. **HITL three-absolutes** — new order / stop-loss change / size increase always require explicit user approval.
4. **Single writer SOT** — `state.yaml` is written only by the Orchestrator. Zero data-inconsistency under concurrent agent action.

### Safety

- **Kill switch**: Daily PnL ≤ -2% or explicit `/killswitch` halts everything.
- **Circuit breaker**: Three consecutive broker failures or 5-min error-rate > 30% opens the circuit.
- **KIS dedup**: 5-second SQLite window prevents double-send (Knight Capital 2012 avoidance).
- **5-channel HITL**: dashboard / Claude Code permission / Telegram / win11toast / SMTP — first responder wins.

### Phases

| Phase | Fit | Time |
|---|---|---|
| **Phase 1 Rapid-Prototype** | Validation / capital < ₩10M | 1-2 weeks |
| **Phase 2 Balanced (Default)** | Capital ₩10-50M, solo operator | 4-6 weeks |
| **Phase 3 Full-Defensive** | Capital ≥ ₩50M, 24/7 | 8-12 weeks |

### Learn more

- **User manual**: [USER-MANUAL-KR-US-STOCK-AI.md](USER-MANUAL-KR-US-STOCK-AI.md)
- **Architecture**: [ARCHITECTURE-KR-US-STOCK-AI.md](ARCHITECTURE-KR-US-STOCK-AI.md)
- **PRD**: [PRD.md](PRD.md)
- **Parent system**: [AgenticWorkflow](README.md)

---

## License & Copyright

Proprietary. See [COPYRIGHT.md](COPYRIGHT.md).
