# 사용자 메뉴얼 — KR + US Stock AI Investment Automation System

> 본 메뉴얼은 **가장 쉬운 사용법** 부터 시작합니다.
> "시작하자" 한 마디로 무엇이 일어나는지 → 무엇을 선택할 수 있는지 →
> 분기 의무 SOP 까지 순차적으로 안내.
>
> 코드를 한 줄도 몰라도 됩니다. 사용자는 자연어 명령과 대시보드 버튼만
> 사용. 모든 자동 구현은 Claude Code 가 담당.

---

## 1. 가장 빠른 시작 — "시작하자"

### 1.1 첫 설치 (1회)

```bash
# 0. 필요한 패키지 설치
pip install -e ".[dev,dashboard,trading,observability]"
```

### 1.2 첫 실행

브라우저에서 직접 사용하기:

```bash
streamlit run engine/dashboard/streamlit_app.py
```

자동으로 `http://localhost:8501` 에 대시보드가 열립니다.

또는 자연어 명령으로 진입:

```bash
python -m engine.router.cli "시작하자"
# 또는 Claude Code 안에서
/start
```

### 1.3 "시작하자" 입력 시 일어나는 일

```
[ 사용자 ] "시작하자" 입력
    ↓
[ 자연어 라우터 ] 의미 파악
    ↓
의도가 명확하지 않음 (시작이라는 동사만 있음)
    ↓
[ 사용자 안내 모드 ] 화면 표시:
    1. 대시보드 열기 — Streamlit 대시보드를 localhost:8501 에 띄웁니다.
    2. 페이퍼 트레이딩 시작 — Phase 1 (Paper-Trading) 워크플로우 진입.
    3. 라이브 승급 검토 (⚠ 확인 필요) — Phase 2 → 3 승급 기준 평가.
    4. 분기 리플레이 — 4 시나리오 회귀 실행.
    5. 비용 리포트 — LLM + broker fee + data API 누적 비용.
    6. 페이퍼 ↔ 라이브 차이 — Phase 3 승급 게이트.
    7. 시크릿 회전 (⚠ 확인 필요) — 분기 시크릿 rotation runbook.
    8. 재해 복구 모의 훈련 — RPO 5m / RTO 30m mock drill.
    9. 킬 스위치 모의 (⚠ 확인 필요) — 비파괴 시연.
   10. 현재 상태 조회 — state.yaml phase / state / trust / kill-switch 출력.
    ↓
[ 사용자 ] 1-10 중 선택
    ↓
선택한 모드의 trigger 파일이 .workflow/triggers/ 에 발급됨
    ↓
[ L1 daemon ] 1초 polling 으로 픽업 → Claude Code 가 자동 실행
```

### 1.4 더 구체적으로 입력하면 곧바로 실행

```
"대시보드 열기"           → 대시보드 즉시 실행
"페이퍼 트레이딩 시작"     → Phase 1 진입
"비용 리포트"             → 최근 30일 비용 표시
"상태"                   → 현재 워크플로우 상태 출력
"리플레이"                → 분기 4 시나리오 실행
```

### 1.5 ⚠ 표시 모드는 확인이 한 번 더 필요

```
"라이브 승급"             → "이 모드는 영향이 큽니다. 한번 더 입력하세요." 안내
"라이브 승급" + confirmed → 진입
```

---

## 2. 절대 규칙 — 사용자가 꼭 알아야 할 것

### 2.1 HITL 3대 절대 (절대 자동 안 됨)

다음 3가지는 **자율 단계 L3 에서도** 사용자 명시 승인이 반드시 필요:

1. **신규 주문**
2. **손절 변경**
3. **포지션 사이즈 증액**

승인 채널은 5가지 — 어디에서든 한 번만 승인하면 됩니다:
- 대시보드 버튼 (PC 앞)
- Claude Code permission prompt (세션 active)
- Telegram bot inline keyboard (외출 중)
- Windows toast 버튼 (PC 앞, 세션 X)
- SMTP 이메일 (모두 실패 시 백업)

### 2.2 Kill switch — 자동 안전 정지

다음 중 하나라도 발동되면 모든 주문이 즉시 차단:

- 일일 PnL ≤ -2% (사용자 설정 가능)
- 단일 포지션 미실현 손실 ≤ -5%
- ECE > 0.15 (4주 이동평균)
- LLM 다중 판단 일치도 κ < 0.4
- 사용자 3회 연속 거부
- 모든 broker circuit OPEN (다중 broker 동시 장애)
- 사용자 명시 `/killswitch`

해제는 **사용자 명시** 만 가능. 자동 복귀 X.

### 2.3 로컬 실행 불변

- 모든 데이터·시크릿·결정 로그는 **사용자 PC 안에만**.
- OneDrive / iCloud / Dropbox / Google Drive 같은 클라우드 동기화 폴더에
  SOT 파일을 두면 자동 차단됨.
- API key 환경변수 (`OPENAI_API_KEY`, `GEMINI_API_KEY` 등) 설정 시도
  → 자동 차단.

### 2.4 Gemini CLI 차단

Google 2026-04 ToS enforcement 로 Gemini CLI oauth-personal 우회 사용 시
계정 정지 위험. 시스템이 자동으로 차단함. OpenAI 는 `codex-plugin-cc`
공식 ChatGPT 구독 우회만 사용.

---

## 3. 일상 사용 흐름 (1인 운영자)

### 3.1 KR 시장 아침 (KST 8:30 ~ 9:00)

```
PC 부팅
    ↓
[ Task Scheduler ] L1 daemon 자동 시작
    ↓
[ daemon ] dashboard 자동 실행 (브라우저 자동 열림)
    ↓
[ 사용자 ] Home 페이지 확인:
    - 어제 PnL
    - 현재 보유 포지션
    - Kill switch 상태 (ARMED 정상)
    - HITL 대기 큐 (없으면 0건)
    ↓
[ 9:00 ] KR 장 개장 → daemon 이 자동 트리거
    "데이터 fetching" 진행바 표시
    ↓
[ 9:15 ~ 10:00 ] thesis 후보 합성 완료
    ↓
[ 사용자 ] Watchlist 페이지 → thesis 검토
    ↓
[ 관심 종목 발견 ] "Order" 버튼 → HITL 요청 발급
    ↓
[ HITL Queue 페이지 ] Approve 또는 Reject 버튼 클릭
    ↓
[ 주문 fill ] Positions 페이지 자동 갱신
```

### 3.2 US 시장 아침 (KST 22:30 = ET 09:30)

PC 가 켜져 있고 IBKR 자동 재시작이 정상이면 자동 진행. 외출 중이라면
Telegram bot 으로 HITL 응답 가능.

### 3.3 EOD 마감 후 (KST 15:30 / ET 16:00 이후)

자동:
- Journal commit
- nightly HTML dashboard 생성
- cost tracker 갱신
- metrics.sqlite 누적

사용자 추가 작업 없음.

---

## 4. 페이지별 사용법

### 4.1 Home

| 표시 | 의미 |
|---|---|
| 오늘 PnL | 실현 + 미실현 PnL |
| HITL 대기 | 대기 중인 승인 요청 수 |
| Broker circuit OPEN | OPEN 상태인 broker 수 |
| HITL 대기열 | 카드 형식 — 클릭하여 승인/거부 |
| Broker 상태 | 5 broker × 회로 상태 + 5분 실패율 |
| 최근 결정 로그 | journal 최근 20건 (newest first) |

### 4.2 Orders

| 표시 | 의미 |
|---|---|
| HITL 승인 대기 주문 | pending HITL 카드 (order payload 포함) |
| 최근 주문 이벤트 | journal 의 `order_placed` / `order_filled` / `order_rejected` |

### 4.3 Positions

`outputs/positions-*.yaml` 최신 파일을 읽어 표시. 컬럼: ticker / market / quantity / avg_cost / current_price / unrealized_pnl / paper.

### 4.4 Journal

날짜 슬라이더 + 최대 표시 슬라이더. 결정 로그 (decision log) 전수 표시.
감사 추적용. 모든 이벤트는 append-only — 수정 불가.

### 4.5 HITL Queue

대기 중인 HITL 요청 카드. 클릭하여 payload 확인 + Approve/Reject 버튼.
첫 응답자 win — 다른 채널에서 동시 응답해도 안전.

### 4.6 Skills

35개 skill 을 카테고리별 버튼 그리드 + 검색창으로 표시:

- **Data** — KR/US 데이터 fetcher, fundamentals, macro
- **Analysis** — thesis synthesizer, risk sizer, regime classifier, multi-judge
- **Trading** — paper trader, bracket simulator, paper-trade-start
- **Replay** — 4 시나리오 replay runner
- **Operations** — secret rotate, DR drill, kill switch test, divergence
- **Reports** — journal committer, cost tracker, nightly HTML, cost report
- **System** — install, maintenance, prd finalize, live promote

⚠ 표시는 HITL 절대 대상 — 버튼만으로 실행 안 됨.

### 4.7 Replay

분기 4 시나리오 replay 결과 확인:
- GFC 2008-09
- COVID 2020-02
- 2022 bear
- 2024-08-05 JPY carry unwind

각 시나리오: schema rate / paper-backtest gap / Sharpe / max DD / kill switch frequency.

### 4.8 Settings

자가진단 12 항 form. 저장 시 `user_profile.yaml` 에 기록 + PRD/workflow
재조정 트리거.

---

## 5. 분기 의무 작업 (사용자가 챙겨야 할 것)

### 5.1 분기 1회 — 4 시나리오 replay

```
대시보드 → Skills → /06-replay-quarterly 클릭
    또는
"리플레이" 입력
    ↓
4 시나리오 실행
    ↓
결과 검토 — pass 시 Phase 유지, fail 시 강등 권고
```

### 5.2 분기 1회 — 시크릿 회전

```
"시크릿 회전" 입력 → ⚠ 확인 → 한 번 더 입력
    또는
대시보드 → Skills → /07-secret-rotate
    ↓
5분 응급 revoke runbook 또는 정기 회전
    ↓
smoke test (paper account ping) 통과 확인
```

### 5.3 분기 1회 — DR 모의 훈련

```
"드릴" 입력 또는 /08-dr-mock-drill
    ↓
6단계 (5분 × 6 = 30분 RTO 목표):
    1. OS 재부팅 + sops 디코드
    2. YubiKey #2 활성화
    3. git clone
    4. OS keyring 재구축
    5. smoke test (paper)
    6. kill switch 해제 + 정상 복귀
    ↓
outputs/dr-drill-{quarter}.yaml 확인 — pass/fail
```

### 5.4 IBKR 일요일 (선택 — IBKR 사용 시)

매주 일요일 KST 14:00 (ET 01:00) IBKR 보안토큰 reset 필요. 자동화는
round-04b 후속 검토.

---

## 6. 자주 묻는 질문

### Q. 코드를 못 보는데도 정말 사용할 수 있나요?

A. 네. 대시보드의 버튼과 자연어 명령만으로 모든 작업 가능. 코드 수정은 Claude Code 가 자동 담당.

### Q. PC 가 꺼져있는 동안 시장이 움직이면?

A. PC 가 꺼져있는 동안에는 자동 주문 X. 다음 부팅 시 미체결 주문은 cancel 처리 + 신규 thesis 합성.

### Q. Telegram 에서만 HITL 응답하면 PC 동기화는?

A. Telegram 응답은 atomic file rename (.workflow/hitl/) — daemon 이 1초 안에 인식. 대시보드 자동 갱신.

### Q. 처음에 어느 Phase 부터 시작?

A. PRD §4 권장:
- **자본 < ₩10M, paper 검증 단계** → Phase 1 (Rapid-Prototype, 1-2주)
- **자본 ₩10-50M, 1인 운영** → Phase 2 (Balanced, 4-6주, 권장 default)
- **자본 ≥ ₩50M, 24/7 NUC 별도** → Phase 3 (Full-Defensive, 8-12주)

자가진단 12항 (Settings 페이지) 채우면 자동 권장.

### Q. Kill switch 가 발동되면?

A. 모든 pending order cancel + trust_level → L0 + 5채널 P0 alert. 해제는 사용자 명시 — 자동 복귀 X. 손실 원인 분석 후 수동 release.

### Q. Anthropic Claude API 가 다운되면?

A. Auto fallback 순서:
1. Anthropic (primary)
2. Codex (option A — ChatGPT 구독 우회)
3. 로컬 LLM (Qwen3-32B / Llama 3.1 70B)
4. BR ≥ 4 인 경우 — 진행 중단 + HITL 대기

### Q. broker 가 거부 (rejected) 응답하면?

A. Journal 기록 + 대시보드 알림 + circuit breaker 갱신. 3회 연속 또는 5분 에러율 30% 초과 시 자동 circuit OPEN.

### Q. KIS 가 응답 없이 process 가 죽으면 (InFlightUnknown)?

A. `dedup.sqlite` 의 NULL response 감지 → 절대 자동 retry 안 함 → HITL escalation. Knight Capital 2012 회피.

### Q. 데이터 fetcher 가 yfinance rate limit 에 걸리면?

A. 자동 fallback: Tiingo → Stooq → FMP 삼각 시도. 모두 실패 시 DLQ + Telegram alert.

### Q. 시크릿이 유출된 것 같으면?

A. `/07-secret-rotate --emergency` (또는 "시크릿 회전 응급") — 5분 응급 revoke runbook:
- 0-30s: leak alert
- 30s-2m: broker portal revoke
- 2-3m: kill switch ARMED (자동)
- 3-4m: 새 키 생성 + sops/keyring 갱신
- 4-5m: paper smoke test

### Q. 다른 PC 에서도 동일하게 작동하나요?

A. round-05 의 multi-PC sync 정책 확정 후. 현재는 단일 PC 권장.

---

## 7. 안전 체크리스트

진입 전 사용자가 확인할 12 항 (자가진단):

```yaml
user_profile:
  anthropic_plan: <Pro|Max5|Max20|API|혼합>      # F2 공식 page 검증 권장
  os_primary: <Windows11|macOS|Linux>
  pc_uptime: <24h|trading-hours|business-hours>
  brokers_intended:
    kr: [<kis|ls|kiwoom>]
    us: [<alpaca|ibkr>]
  frequency: <swing|day|midterm|longterm>
  symbol_count: <under-50|50-100|over-100>
  capital_range: <under-10M|10-50M|50-100M|100M+>  # KRW
  autonomy_max: <L0|L1|L2|L3>
  daily_loss_cap_pct: <1.0|2.0|3.0>
  storage:
    disk_total_gb: <256|512|1024|...>             # 80-150GB cache 수용
    ram_gb: <16|32|64|...>                        # Langfuse full ≥ 16GB
    gpu_vram_gb: <0|8|24|48>                      # Qwen3-32B local
  markets_intended: [KR, US]
```

Settings 페이지에서 입력.

---

## 8. 문제 해결

### 8.1 대시보드가 열리지 않을 때

```bash
# 1. 의존성 확인
pip install -e ".[dashboard]"

# 2. 수동 실행
streamlit run engine/dashboard/streamlit_app.py --server.port=8501

# 3. 포트 충돌 시
streamlit run engine/dashboard/streamlit_app.py --server.port=8502
```

### 8.2 Daemon 이 trigger 를 못 받을 때

```bash
# trigger 디렉토리 확인
ls .workflow/triggers/

# 수동 trigger 발급 (테스트)
python -c "
from engine.router import StartRouter
from pathlib import Path
r = StartRouter(Path('.'))
print(r.route('dashboard').message_ko)
"

# daemon 직접 실행 (포어그라운드 디버그)
python -c "
from engine.daemon import TriggerWatcher
from pathlib import Path
def spawner(t): print(f'spawned: {t.skill}'); return 0
TriggerWatcher(Path('.'), spawner=spawner).scan_once()
"
```

### 8.3 KIS 인증 실패

1. `.workflow/journal/{today}.jsonl` 에서 `order_placed` event 의 status 확인.
2. 401/403 의 경우 — token refresh 시도 (자동 1회 retry).
3. 영구 실패 시 — broker portal 에서 appkey/secret 재발급 → `/07-secret-rotate`.

### 8.4 HITL 응답이 안 들어갈 때

```bash
# pending 확인
ls .workflow/hitl/pending/

# 직접 resolve (테스트)
python -c "
from engine.hitl_resolver import HitlResolver, HitlChannel
from pathlib import Path
r = HitlResolver(Path('.workflow/hitl'))
print(r.resolve('REQ_ID_여기', approve=True, by=HitlChannel.DASHBOARD))
"
```

### 8.5 RLM chain 오류 (dangling pointer)

```bash
ls .workflow/rlm/pointers/
# 누락된 부모 파일 식별 → 손상된 child pointer 파일 제거 (백업 후)
```

---

## 9. 도움이 더 필요할 때

- **PRD 정식 명세**: [PRD.md](PRD.md) (1988 줄)
- **아키텍처**: [ARCHITECTURE-KR-US-STOCK-AI.md](ARCHITECTURE-KR-US-STOCK-AI.md)
- **부모 시스템**: [AgenticWorkflow USER-MANUAL](AGENTICWORKFLOW-USER-MANUAL.md)
- **사전조사**: [final-research.md](prompt/prd-research/final-research.md) — 4 라운드 통합
- **ADR 14건**: [architectural-decision-records.md](architectural-decision-records.md)

---

> 본 메뉴얼은 자식 시스템 (`kr-us-stock-ai`) 전용. 부모 AgenticWorkflow
> 프레임워크 일반 사용법은 [AGENTICWORKFLOW-USER-MANUAL.md](AGENTICWORKFLOW-USER-MANUAL.md)
> 참조.
