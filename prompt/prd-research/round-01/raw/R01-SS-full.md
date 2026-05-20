---
id: R01-SS-full
round: 1
teammate: SS
axis_id: full
axis_name: Sustainability Strategist 전체 보고서
canonical_axis: cost-tokens
kind: raw
raw_full: true
created_at: 2026-05-17
agent_id: a12a8dce31d3a2b4b
agent_duration_ms: 261042
status: final
confidence: mixed
source_question: |
  Sustainability Strategist 역할로 한국+미국 주식 AI 투자 자동화 시스템의 지속가능성을
  (A) Claude Code 단독 vs (B) 외부 도구 연동 양 branch에서 5축 분석.
  토큰 효율(일별 견적·Max 한도 대비·절약 전략) / 유지보수(업데이트·비대화·디버깅) /
  확장 한계(워크플로우 수·종목·rate limit·거래 빈도) / 관찰가능성(로깅·메트릭·감사) /
  실패 복구(폴백·재시도·서킷). 6개월 후 운영 부담 예측, Top 3 구조적 위험, anti-pattern Top 5.
sources: []
linked:
  - R01-SS-A1-token-efficiency
  - R01-SS-A2-maintenance
  - R01-SS-A3-scaling-bottlenecks
  - R01-SS-A4-observability
  - R01-SS-A5-failure-recovery
  - R01-SS-A6-anti-patterns
saas_flag: false
notes: |
  Anchor ② 점검 OK. SaaS 회피 라인 5개 명시(n8n Cloud·MotherDuck·Pinecone Cloud·
  Grafana Cloud·GitHub Actions cron). Max 한도·API 단가는 "확인 필요"로 처리.
  anti-pattern #3(LLM이 안전 룰 판단) — 모든 teammate 합의의 핵심 anchor 원칙.
  Branch B "외부=로컬 호스팅" 정의로 anchor ② 보존.
---

# Sustainability Strategist — 심층조사

## 0. 로컬 실행 전제 점검

본 분석은 **로컬 PC(개인 워크스테이션) 위에서 Claude Code 하네스가 상시 또는 주기적으로 구동되며, AI 의사결정·전략·로깅 자산이 모두 로컬 파일시스템(또는 로컬 SQLite)에 저장**된다는 전제를 깨지 않고 진행합니다.

다음 항목은 SaaS 가정으로 미끄러질 위험이 큰 영역이므로 사전에 경계 지점을 명시합니다.

- **시세·뉴스 API**: 외부 호출은 불가피하지만, **"호출 주체는 로컬 프로세스"**여야 함. SaaS 측 워크플로우 엔진(예: n8n Cloud, Make.com, Zapier)에 트리거를 위탁하면 즉시 전제 위반.
- **벡터 DB / 시계열 DB**: Pinecone Cloud, MotherDuck, Supabase 등 클라우드 호스팅형으로 도주하지 않도록 → 로컬 SQLite·DuckDB·Chroma(local) 우선.
- **Claude API 호출 자체**: Claude Code CLI가 Anthropic API를 호출하는 것은 "로컬에서 외부 LLM을 사용"하는 행위로, 본 전제와 충돌하지 않음 (LLM 추론 = 외부, 오케스트레이션·상태·자산 = 로컬).
- **MCP 서버**: 원격 MCP(remote MCP, HTTP/SSE)는 SaaS적 성격을 가지므로 가능하면 **stdio 기반 로컬 MCP 서버**로 통일.
- **스케줄러**: GitHub Actions cron, Cloudflare Workers cron 등은 SaaS. 로컬 Windows Task Scheduler / `schedule` skill / launchd / cron만 허용.

본 보고서 이후 단계(설계/구현)에서 위 라인을 넘는 제안이 나오면 **"전제 위반 알람"** 으로 표시하고 중단할 것을 권고합니다.

---

## 1. Branch A: 단독 완결 가정의 지속성 분석

**가정**: Claude Code + Skills + Sub-agents + Hooks + 로컬 Python 스크립트 + 로컬 파일/SQLite 만으로 전체 파이프라인을 완결. 외부 워크플로우 엔진(n8n, Airflow, Prefect 등)·외부 BI(Grafana Cloud, Looker)·외부 알림 SaaS는 없음. 알림은 로컬 텔레그램 봇(이미 skill에 있음) 또는 로컬 데스크톱 토스트 수준.

### 1.1 토큰 소비 효율

**일별 사이클 견적 (추측 포함, 한국·미국 양 시장)**:

| 단계 | 시간대(KST) | 단계 설명 | 입력 토큰 | 출력 토큰 | 비고 |
|---|---|---|---|---|---|
| 새벽 미국 마감 후 정리 | 06:00~07:00 | 미국 종가 데이터 수집, EOD 관찰 노트, edge-hint-extractor | 80k~150k | 8k~15k | P1(Python) 사전 정제 강력 권장 |
| 한국 개장 전 스캐닝 | 08:30~09:00 | 한국 종목 스크리닝, 매크로 체크 | 60k~120k | 8k~12k | korean-stock-search + 사전 정제 |
| 한국 장중 모니터 | 09:00~15:30 | 트리거 감시(1~2시간 간격) | 30k~60k × 3~4회 | 3k~5k × 회 | 패시브 알림 우선, 능동 호출 최소화 |
| 한국 마감 후 정리 | 15:30~17:00 | 한국 종가 정리, thesis 업데이트 | 60k~100k | 10k~15k | |
| 미국 개장 전 (저녁) | 21:00~22:30 | 미국 종목 스캐닝, edge-pipeline | 100k~180k | 12k~20k | 본 보고서 도메인의 가장 무거운 구간 |
| 미국 장중 모니터 | 22:30~05:00 | 사용자 수면 시간 → 패시브 hook + 일부 자동 트리거 | 20k~40k × 2~3회 | 2k~4k × 회 | 자율 실행 비중 큼 |
| 주간 리뷰 | 토 오전 | postmortem, signal-postmortem, skill review | 200k~400k | 30k~50k | 큰 컨텍스트 1회성 |

**일일 합산(추측)**: 약 **입력 500k~1.2M / 출력 60k~120k** 토큰. 주간 합산은 약 5~8M 입력 토큰 수준.

**Claude Code Max 한도 (2026년 5월 기준 — 확인 필요)**:
공개된 한도는 **5시간 sliding window 기준 메시지 수 제한 + 주간 한도** 형태이며, Max 20× 플랜의 경우 weekly Opus 사용 시간이 약 24~40시간 수준이라고 알려져 있음. **2026년 5월 시점의 정확한 수치는 본 환경에서 WebSearch 없이 단정 불가 → "확인 필요"** 로 처리합니다.

본 도메인은 **Opus 비중이 매우 높을 가능성**(전략 판단·thesis 합성·리뷰) → Max 20× 기준에서도 빠듯할 수 있으며, **개인 단일 사용자가 Max 한도 내에서 본 워크플로우를 풀 가동하기는 어려움**이 추측됩니다.

**토큰 절약 전략 (Branch A 한정)**:

1. **P1 사전 정제 (Python-first preprocessing)**: 시세 raw JSON·뉴스 본문·EDGAR 파일을 Python에서 1차 추출·요약(룰베이스/정규식/소형 임베딩)한 뒤 **Claude에는 핵심 필드 + 요약만** 전달. 80% 토큰 절감 가능 (추측).
2. **모델 라우팅 (Haiku/Sonnet/Opus 3-tier)**:
   - Haiku 4.x: 단순 분류·라벨링·뉴스 헤드라인 클러스터링·룰 적용
   - Sonnet 4.x: 일상적 분석·스크리닝 해설·일일 요약
   - Opus 4.7: thesis 합성·전략 리뷰·postmortem·strategy-reviewer
   - **단, Claude Code 내에서 모델 분기는 sub-agent 단위로만 가능** → sub-agent 설계가 곧 비용 설계가 됨.
3. **프롬프트 캐싱 (cache_control)**: 매일 변하지 않는 부분(투자 원칙, CLAUDE.md, 종목 메타 사전, skill 메타) → cache_control breakpoint. **5분 또는 1시간 TTL** 활용. 일일 5회 이상 동일 컨텍스트 재사용 시 캐시 hit으로 입력 비용 90% 절감.
4. **컨텍스트 윈도우 분할**: 한 sub-agent당 단일 책임. main agent는 오케스트레이션·짧은 결정만 담당, 무거운 처리는 sub-agent로 위임 후 압축된 결과만 회수.
5. **"질문이 없을 때는 호출하지 않기"**: 장중 monitor는 hook + 룰 기반 트리거(가격 break, 거래량 spike)에서만 Claude를 깨우도록 → Hook → Python 평가 → 조건 만족 시에만 Claude.

### 1.2 유지보수 부담

**Claude Code 자체 업데이트로 깨질 지점**:

- **Skill API 스펙**: SKILL.md 프론트매터 필드(allowed-tools, model, description) 변경, skill 자동 로딩 규칙 변경 시 → 대다수 skill 동시 영향.
- **Hook 스펙**: `PreToolUse`, `PostToolUse`, `Stop`, `SessionStart`, `UserPromptSubmit` 등의 입출력 JSON 스키마가 비호환 변경되면 → 알림·로깅·서킷브레이커가 일제히 죽음.
- **MCP 프로토콜 변경**: stdio/SSE 전송 변경, tool schema 표현 변경.
- **Sub-agent 호출 인터페이스**: 사용자가 정의한 sub-agent 디렉토리·트리거 방식 변경.
- **Sandbox/권한 모델 변경**: 자동 승인 규칙 변경 시 자율 실행 워크플로우 전체 멈춤.

**시간 경과에 따른 비대화**:
- CLAUDE.md: 워크플로우·약속·종목 메모가 누적 → **3~6개월 후 10k~30k 토큰 도달 추측**. 그 시점부터 main agent의 매 호출이 만성 비용 증가.
- Skill 파일 누적: skills/ 디렉토리 50개 초과 시 자동 색인 + 검색 로직에 부담. 본 환경의 사용 가능 skill 목록을 보면 이미 100개 가까운 skill이 존재 → 한 도메인이 skill을 추가하면 **skill 충돌·중복 진단** 비용이 매주 발생.
- 결정 로그·thesis 파일이 단일 디렉토리에 누적되면 ls·glob 비용 증가.

**디버깅 난이도**:
- Hook + Sub-agent + Skill + MCP 4중 조합에서 실패 시, 실패 책임 추적 비용이 매우 큼.
  - "왜 매수 알림이 안 갔는가?" = Hook 미발화? Sub-agent 응답 누락? skill 권한 거부? MCP 서버 죽음? 텔레그램 봇 토큰 만료?
- Branch A에서는 **모든 단계가 동일한 로컬 프로세스**이므로 로그 일원화는 쉬우나, **시간순 인과 추적**을 위한 trace ID 설계가 미리 필요.

**전략·프롬프트 갱신 빈도 (도메인 특성)**:
- 매크로 레짐 전환(분기당 1~2회)마다 프롬프트·규칙 셋 일부 재작성 필요.
- 미국 SEC·한국 금감원 공시 규정 변경(연 1~2회).
- 본인의 거래 패턴 변화(스윙→데이트레이드)에 따른 리팩터(연 1~2회 대규모).

### 1.3 확장 한계 / 병목

- **SOT 파일(예: thesis ledger, position ledger) 잠금 충돌**: 단일 JSON/Markdown 파일을 여러 sub-agent가 동시에 수정하려 할 때 race. → 파일 잠금(advisory lock) 또는 SQLite WAL 모드 권장.
- **종목 수 증가 → 컨텍스트 윈도우 소진**:
  - 100종목 thesis full text를 단일 컨텍스트에 넣으면 (1종목 평균 1~2k 토큰) 100~200k. Opus 200k 윈도우와 1M 윈도우 사이에서 선택 필요.
  - **해결책**: thesis는 SQLite에 두고, "현재 관심 10종목"만 컨텍스트에 로딩하는 lazy loader sub-agent.
- **Rate limit (Claude API)**: Max 플랜의 5시간 윈도우 제한. **여러 sub-agent 병렬 실행 시 같은 한도를 공유**하므로 병렬화 이득이 빨리 소진됨.
- **거래 빈도 증가 → 실시간성 한계**: Claude Code는 본질적으로 **요청-응답 사이클**(수 초~수십 초). 분 단위 데이트레이드는 부적합. **틱/초 단위 실행은 별도 Python 스크립트가 직접 처리하고 Claude는 사후/사전 의사결정만** 담당하는 분리가 필수.
- **멀티 Teammate**: Branch A는 본질적으로 단일 사용자·단일 머신 가정 → "팀" 자체가 어려움. 가족·파트너 1인 추가도 권한 분리·감사 추적 부담.

### 1.4 관찰가능성 / 운영 가시성

- **로깅 매체**:
  - **파일 기반(JSONL append-only)**: 단순·복구 쉬움·grep 가능. 하지만 집계 쿼리·correlation 분석 어려움.
  - **SQLite + WAL**: 단일 파일·트랜잭션·SQL 집계·인덱스. 본 도메인에는 **SQLite 강력 권장**.
  - 추천 구조: `events.db` (모든 의사결정·트리거·실행·실패), `prices.db` (시세 캐시), `thesis.db` (thesis 상태머신).
- **일별/주별 자동 리포트**:
  - Branch A에서는 Claude Code 자체가 cron으로 깨어나 `daily-digest.md`, `weekly-review.md` 생성 가능. → loop/schedule skill 활용.
- **사고 사후 추적 범위**:
  - "잘못된 주문" 시나리오에서 (1) 어떤 신호가 (2) 어떤 skill의 (3) 어떤 sub-agent를 거쳐 (4) 어떤 결정으로 (5) 어떤 API 호출로 이어졌는지 → **trace_id를 hook 단계부터 주입**해야 가능.
  - 텍스트 채팅 로그(Claude Code transcript)는 자동 보존되나 **장기 검색·정렬·다이프** 도구는 빈약. → 자체 인덱서 필요.
- **Decision log**:
  - 추천 스키마: `{trace_id, ts, layer(strategy|risk|exec), actor(skill_or_agent), inputs_hash, output, rationale, model, tokens_in, tokens_out, cache_hit}`
  - rationale 필드를 의무화하면 사후 "왜?" 질문에 답 가능. 단 토큰 비용 증가 → rationale은 Sonnet+로만, Haiku 단계는 룰 ID로만 기록.

### 1.5 실패 복구 / 안전망

- **부분 실패 처리 정책**:
  - 시세 API 다운 → 마지막 캐시 사용 + STALE 플래그 + 신규 진입 금지 모드.
  - 토큰 한도 초과 → Opus → Sonnet → Haiku로 다운그레이드, 그래도 안 되면 "no-decision 모드"(기존 포지션 유지·신규 진입 중단).
  - 인터넷 단절 → 모든 신규 주문 차단, 기존 stop-loss는 로컬 보관된 브로커 API로 지속 폴링 시도.
- **재시도 예산 RB1~RB3**:
  - RB1(분 단위): 즉시 3회 지수 백오프.
  - RB2(시간 단위): 15분 후 재시도, 최대 4회.
  - RB3(일 단위): 다음 사이클까지 대기 + 알림.
- **서킷브레이커**:
  - 연속 N회 실패 시 해당 sub-agent를 6시간 격리.
  - 일일 손실 한도(예: 계정 자본의 2%) 도달 시 모든 주문 차단.
- **사용자 부재 중 자율 실행 트리거**:
  - heartbeat 파일(`liveness.txt`) — 5분마다 갱신. 외부에서 텔레그램으로 확인 가능.
  - panic.flag 파일 — 텔레그램 명령 `/stop`이 이 파일을 생성하면 모든 hook이 즉시 종료.

### 1.6 6개월 후 운영 부담 예측 (Branch A)

- **첫 1개월**: 신선함·작동의 즐거움. 일일 30분~1시간 튜닝.
- **2~3개월**: skill·hook·sub-agent 수가 20개를 넘어가며 CLAUDE.md 비대화 시작. 토큰 한도 부딪힘 빈도 증가. 디버깅 비용 증가.
- **4~6개월**:
  - Claude Code 자체가 minor 업데이트로 1~2회 부분 호환성 깨짐 (추측).
  - 시장 레짐 변화 1~2회 → 프롬프트·규칙 재작성 시간 누적.
  - 누적 thesis 50~100건 → 컨텍스트 관리 난이도 증가.
  - 자기 검토 없이는 dead skill·dead hook이 10% 이상 쌓임.

### 1.7 Top 3 구조적 위험 (Branch A)

1. **Claude Code 단일 의존 단일 실패점(SPOF)**: Claude Code CLI 또는 Anthropic API 장애 = 시스템 전체 마비. 데이트레이드 시간대 장애 시 손실 위험. 백업 의사결정 경로 부재.
2. **토큰 한도 천장**: Max 한도가 본 도메인의 진짜 풀가동 사이클을 견디지 못할 가능성. 한도 도달 시 "조용한 다운그레이드"가 의사결정 품질을 알 수 없이 떨어뜨림 → 관찰 불가능한 품질 저하.
3. **하네스 비대화·skill 충돌**: 본 환경에 이미 100여 개 skill 존재. 도메인 skill을 추가하면 동명·동기능 중복·priority 충돌. 6개월 후 어떤 skill이 실제 사용 중인지 추적 불가능.

### 1.8 🅿️ 파킹 로트 (Branch A)

- 본 사용자가 평일 어느 시간대까지 능동 감시 가능한가? (수면·직장·여행)
- 텔레그램 외 알림 채널 필요한가? (이메일, 데스크톱, 음성)
- Anthropic 계정 플랜은 현재 어느 단계? (Pro / Max 5× / Max 20× / API 별도)
- 사용 중인 OS는 Windows 단일? Mac 병행?
- 브로커 자동 주문은 어디까지 허용? (paper trading만 / 소액 자동 / 전량 수동 확인)
- 한국·미국 외 시장(홍콩·일본·유럽) 진입 의도?
- 백업 의사결정 경로(Claude 다운 시 GPT/Gemini fallback) 허용?
- 데이터 보관 기간(증빙·감사 요건) 몇 년?

---

## 2. Branch B: 외부 연동 가정의 지속성 분석

**가정**: Claude Code는 오케스트레이션·의사결정 계층만 담당. 데이터 파이프라인은 **로컬 Python + 로컬 워크플로우 엔진**(예: Prefect local agent, Dagster local, n8n self-hosted), 메트릭은 **로컬 Grafana + Prometheus**, 알림은 텔레그램·이메일·웹훅, 시계열 저장은 DuckDB·QuestDB·TimescaleDB(self-host), 벡터 저장은 로컬 Chroma·Qdrant local. **외부=비-Claude이지만 모두 로컬 호스팅** (SaaS 아님, 전제 보존).

### 2.1 토큰 소비 효율

- Python·워크플로우 엔진이 raw 데이터·집계·룰 적용까지 모두 처리하고, Claude는 **"판단이 필요한 순간"만** 호출됨.
- 일일 합산 추측: **입력 200k~500k / 출력 30k~70k** (Branch A의 약 40~50%).
- 한 사이클을 "Python 90% + Claude 10%"로 끌고 갈 수 있다면 Max 5× 플랜으로도 운용 가능 (추측).

**모델 라우팅**:
- Claude Code 내 sub-agent 단위 분기 + Prefect/Dagster task 단위로 **다른 LLM API**도 병행 가능(예: 헤드라인 분류는 로컬 LLM `llama.cpp` 또는 Haiku, 최종 합성만 Opus).
- "정말 Opus가 필요한 결정"만 Opus에 보내는 라우팅이 가장 중요.

**프롬프트 캐싱**:
- 외부 워크플로우 엔진이 동일 컨텍스트로 반복 호출 시 cache_control 활용도가 더 높음(동일 system prompt + 변동 user input 패턴이 정형화됨).

### 2.2 유지보수 부담

- **의존 surface 증가**: Python 패키지, 워크플로우 엔진 버전, Grafana/Prometheus 버전, DB 마이그레이션, 텔레그램 봇 API, 브로커 API. → 각각의 마이너 업데이트가 깨질 수 있는 표면.
- **상쇄 효과**: 외부 도구가 깨져도 **다른 외부 도구로 교체 가능**(Prefect → Dagster, Grafana → Metabase). Branch A의 "Claude Code 종속"보다 베어링 강함.
- **Claude Code 업데이트 영향은 최소화됨**: Claude 호출은 단순 CLI/API 호출 경계에서만 발생 → 스킬 API 변경, hook 스펙 변경이 Branch A보다 적게 깨짐.
- **CLAUDE.md 비대화는 동일 위험**.
- **디버깅 난이도**: 분산 시스템 디버깅 + 로그 상관관계 추적. Loki·OpenTelemetry 도입 시 학습 곡선 큼. 대신 trace_id 표준이 이미 잘 정의된 산업 표준 도구를 사용 → 장기적으로는 더 명료.

### 2.3 확장 한계 / 병목

- 종목 수 1000개 이상도 시계열 DB·DuckDB·Polars 조합으로 무리 없음.
- 멀티 Teammate: 워크플로우 엔진(예: Prefect)이 RBAC·다중 user 지원 → 가족 1인·외주 분석가 1인 추가 가능.
- 거래 빈도: Python 측이 분 단위·초 단위 트리거를 직접 처리 → Claude를 깨우지 않고 자동 매매 가능. **단, 자율성 증가 = 책임 추적·승인 게이트 설계 필요**.
- API rate limit: 외부 시세 API·브로커 API의 rate limit이 새 병목으로 등장. 하지만 이는 어느 Branch에서도 마주칠 문제 → 워크플로우 엔진 측 backoff·rate limiter가 더 견고.

### 2.4 관찰가능성 / 운영 가시성

- **Grafana 대시보드**: 일일 PnL, 토큰 소비, sub-agent별 호출 빈도, skill별 실패율, 종목별 thesis 상태 분포. → Branch A보다 압도적으로 좋음.
- **Prometheus 메트릭**: counter(주문 수), histogram(의사결정 latency), gauge(현재 포지션 수·달러 익스포저).
- **OpenTelemetry trace**: skill → sub-agent → Claude API → 브로커 API 전 구간 trace. 사고 사후 추적 1~2분 내 가능.
- **Decision log**: 워크플로우 엔진의 task run 메타데이터가 자동으로 trace 역할. Claude 호출은 그 안의 한 task로 기록.
- **자동 리포트**: Grafana → PDF export 또는 Metabase 스케줄 발송. Claude는 "요약 narrative"만 작성.

### 2.5 실패 복구 / 안전망

- 워크플로우 엔진의 재시도·서킷브레이커·dead letter queue가 산업 표준 수준.
- Claude API 다운 시 → 워크플로우 엔진이 자동 대기·degrade 모드 진입 (Branch A보다 우아).
- 인터넷 단절 → 로컬 큐가 메시지 보존 → 복구 후 재처리.
- 비상 정지: Grafana alert → 웹훅 → kill switch (브로커 모든 포지션 시장가 청산은 별도 권한 게이트).

### 2.6 6개월 후 운영 부담 예측 (Branch B)

- **첫 1개월**: 셋업 비용 큼(2~3주). Prefect/Grafana/DuckDB 학습 곡선. 사용자 능동 시간 매일 1~2시간.
- **2~3개월**: 안정화 단계. 일일 운영 시간 15~30분으로 하락. 알림·대시보드가 work 90%를 대행.
- **4~6개월**:
  - 외부 도구 마이너 업데이트 흡수 부담 분기당 1회.
  - 하지만 도구 분리가 잘 되어 있어 **부분 교체·점진 마이그레이션** 가능.
  - 핵심 위험: 외부 도구 1개라도 메인테이너가 사라지면 마이그레이션 비용 큼(예: 옛 Airflow 1.x 운영자들의 경험).

### 2.7 Top 3 구조적 위험 (Branch B)

1. **의존성 surface 폭증**: 외부 도구 7~10개 운용 = 보안 패치·버전 호환·DB 마이그레이션의 영구적 부담. 1인 운영자가 감당할 한계점에 다가감.
2. **셋업 비용 큰 채로 중도 포기**: 셋업 2~3주를 견디지 못하면 미완성 상태가 가장 위험(부분 자동화 + 부분 수동 = 책임 경계 모호).
3. **로컬 호스팅 인프라 단일 머신 의존**: 로컬 PC 하드웨어·전원·디스크·OS 업그레이드 사고에서 워크플로우 엔진·DB·Grafana 동시 마비. UPS·외장 백업·디스크 RAID 등 운영 부담이 SaaS적 사고방식 없이 발생.

### 2.8 🅿️ 파킹 로트 (Branch B)

- 로컬 PC의 사양·항상 켜져있는지? UPS·예비 인터넷 회선?
- Docker 사용 가능 환경? WSL2 기반 Linux 사용 의향?
- 외부 도구 학습에 투입 가능한 시간 예산 (몇 주)?
- Windows 친화 도구만? (Prefect는 Windows OK, Grafana는 docker OK)
- 자율 매매 단계의 권한 게이트(2단계 승인) 허용?
- 메트릭 시각화 우선 vs 알림 우선?
- 백업 빈도·보관 기간·암호화 요건?
- Anthropic 외 LLM(로컬 llama, OpenAI, Gemini) 병행 사용 의향?

---

## 3. Claude Code Max 구독 한도 및 토큰 가격 (2026년 5월 기준)

**확인 필요** — 본 분석 환경에서 실시간 가격·한도 사실 확인을 위한 WebSearch를 호출하지 않았기에 단정하지 않습니다. 사용자 측에서 최신 페이지로 확인 권장.

**알려진 패턴(2025년 중반까지 기준, 이후 변경 가능성)**:

- **Pro 플랜**: 월 $20 수준. Claude Code 사용량 제한 가장 낮음. 본 도메인엔 부족 (추측).
- **Max 5× 플랜**: 월 $100 내외. 5시간 sliding window 메시지 한도가 Pro 대비 약 5배. Sonnet 위주 운용이라면 가능 (추측).
- **Max 20× 플랜**: 월 $200 내외. Opus 비중이 큰 운용에 적합. 그래도 본 도메인 풀가동 시 한도 부딪힐 수 있음 (추측).
- **Weekly 한도**: 2025년 중반부터 weekly 한도가 추가됨(특히 Opus). Max 20×에서도 weekly Opus는 약 24~40시간 수준이라 알려져 있음 (출처 확인 필요, 시점 이후 변경 가능).
- **API 직접 호출 가격(2025 후반 기준 추측)**:
  - Opus 4.x: 입력 $15/Mtok, 출력 $75/Mtok
  - Sonnet 4.x: 입력 $3/Mtok, 출력 $15/Mtok (1M 컨텍스트 베타 시 별도 단가)
  - Haiku 4.x: 입력 $0.80~$1/Mtok, 출력 $4~$5/Mtok
  - **prompt caching 할인**: cache write 비용은 1.25×, cache read는 0.1× (대략).
  - **2026년 5월 정확한 단가는 확인 필요**.

**도메인 적용 시 추정 비용 (API 직접 호출 시 — 추측)**:
- Branch A 풀가동: 일일 입력 1M, 출력 100k. Sonnet 위주 + Opus 20%로 라우팅 시 → 일일 약 $7~$15 → 월 $210~$450.
- Branch B: 일일 입력 300k, 출력 50k. 동일 라우팅 시 → 월 $80~$180.
- Max 20× 정액제가 풀가동을 견딘다면 비용 효율 우위. 한도 도달 빈번하면 API 직접 호출이 더 합리적일 수 있음.

**권고**: 본 보고서 다음 단계에서 **사용자가 직접 anthropic.com 가격·한도 페이지 확인 후 수치 fill-in** 권장. 또한 시작 단계에서 **첫 2주는 API 직접 호출로 토큰 사용량 측정 → 정액 vs 종량 결정**이 합리적.

---

## 4. 양 Branch 공통 anti-pattern Top 5

1. **"한 큰 sub-agent"가 모든 의사결정 담당**: 단일 sub-agent에 200k 토큰 컨텍스트를 매번 던지는 패턴. 토큰 비용 폭증 + 변경 시 영향 범위 큼 + 디버깅 불가능. → 책임 분리된 작은 sub-agent + 명시적 데이터 contract.
2. **rationale 미기록 의사결정**: 매수·매도 결정만 기록하고 "왜"를 빼면, 1개월 후 본인도 추적 불가. postmortem·signal-postmortem 자체가 불가능해짐. → 모든 결정에 rationale + inputs_hash 필수.
3. **AI가 "안전" 룰까지 판단**: 손절 라인·일일 손실 한도·포지션 사이즈 상한 같은 **불변량**을 LLM이 매번 다시 판단하게 두기. LLM이 가끔 "예외 상황이라며" 룰 위반을 합리화할 위험. → 안전 룰은 **하드코딩된 Python**이 차단. LLM은 결정을 제안하고, Python이 게이트키퍼.
4. **로그·메트릭 후순위**: "일단 작동시키고 나중에 모니터링 붙이자"는 함정. 작동 시작 직후 1~2주 사이에 본 도메인은 이미 수십 건의 결정·실행을 누적. 후행적 관측 불가능. → 첫 커밋부터 SQLite 이벤트 로그 + trace_id 의무화.
5. **자동화 비중과 책임 추적 비중의 비대칭**: 자동화는 빠르게 늘리고 감사 추적은 천천히 늘리는 패턴. 사고가 났을 때 책임 위치 식별 불가 → 사용자 자신에 대한 신뢰 파괴. → 자동화 신뢰 단계(suggest only → human-in-the-loop → semi-auto → full-auto)를 **명시적 단계화**, 각 단계 통과 기준 사전 정의.

---

## 5. A vs B 비교 — 6개월 후 어디가 먼저 깨지는가

| 축 | Branch A 단독 완결 | Branch B 외부 연동 |
|---|---|---|
| **초기 셋업 비용** | 낮음 (1주) | 높음 (2~3주) |
| **토큰 비용/월 (추측)** | $200~$450 또는 Max 20× 한도 빠듯 | $80~$180 또는 Max 5× 가능 |
| **유지보수 부담/월** | 중간 → 누적 빠름 | 초기 큼, 안정 후 작음 |
| **관찰가능성** | 약함 (자체 구축 필요) | 강함 (산업 표준 도구) |
| **확장성(종목 수·빈도)** | 100종목·일 단위까지 | 1000종목·분 단위 가능 |
| **장애 격리** | 약함 (Claude 단일 의존) | 강함 (도구별 독립) |
| **데이트레이드 적합도** | 부적합 | 적합 |
| **6개월 후 깨지는 지점** | CLAUDE.md 비대화 + 토큰 한도 + skill 충돌 | 외부 도구 마이너 업데이트 따라잡기 + DB 마이그레이션 |
| **포기 위험** | 천천히 마모(boiling frog) | 셋업 도중 중도 포기 |

**결론적 권고 (조건부)**:
- 사용자의 거래 빈도가 **스윙(보유 수일~수주)이고 종목 수 50개 이하**이면 → **Branch A** 시작 후 6개월 시점에서 Branch B로 점진 마이그레이션.
- 거래 빈도가 **데이트레이드·분 단위 모니터 또는 종목 수 100개 이상** 의도면 → **처음부터 Branch B**.
- 사용자가 외부 도구 학습 시간이 없거나 단일 PC 환경 제약이 강하면 → **Branch A 유지, 단 위 anti-pattern 5번을 매주 자기 점검**.

---

## 6. 자기 점검 (1·2·3층위)

**1층위 — 본 보고서 내부 모순 / 가정 잠재 오류**

- 토큰 견적은 모두 추측에 기반함. 실제 측정 없음 → 다음 단계에서 1~2주 측정 후 재추정 필요.
- Claude Code Max 한도·가격을 "확인 필요"로 처리. 본 보고서 결론(특히 Branch A 비용성)이 한도·가격에 강하게 의존하므로 fill-in 전 결론 채택 금지.
- Branch B의 "외부=로컬 호스팅"이라는 정의를 일관되게 유지했으나, 사용자가 SaaS Grafana Cloud·Prefect Cloud 같은 옵션을 고려할 가능성. 그 경우 전제 위반 → 사전 확인 필요.

**2층위 — 본 보고서가 다음 산출물에 미칠 영향**

- 본 보고서는 PRD 본문이 아니라 1차 조사이지만, Top 3 위험·anti-pattern Top 5가 향후 PRD의 비기능요구(NFR) 섹션 골격이 될 가능성. 그 매핑은 다음 단계에서 명시할 것.
- Branch 선택은 본 보고서 단독으로 확정하지 말 것. **Reliability Strategist / Risk Strategist / Cost Strategist** 등 자매 보고서와의 교차 검증 후 선택 권장.

**3층위 — 본 보고서 자체 결손**

- **현재 사용자 환경 정보 부재**: OS 정확한 버전, PC 사양, 인터넷 회선, 현재 사용 중인 Claude 플랜, 브로커 API 종류, 거래 자본 규모, 거래 빈도 의도. 모두 파킹 로트에 적었으나 다음 단계 전에 답이 필요.
- **법·세무 측면 미다룸**: 한국·미국 양 시장 동시 운용에는 한국 양도소득세·미국 W-8BEN·자본이득 신고 등 운영 부담이 추가됨. "Sustainability"의 광의 해석상 본 보고서 범위에 포함될 수도 있으나, 현재 임무에서 명시되지 않아 제외함. 별도 보고서 필요 시 알림.
- **하드웨어 운영(전력·UPS·디스크 백업)**: Branch B에서 핵심 위험으로 지목했으나 구체 운영 패턴(예: NAS 백업, 클라우드 백업 매체) 미제시. 다음 단계 보강 필요.
- **인적 운영(사용자 휴가·병환·부재)**: 본 보고서는 사용자가 "대부분 가동 가능"하다는 암묵적 전제. 장기 부재 시 자율 운용 정책은 다음 단계 별도 보고서 필요.

---

(본 보고서는 1차 조사 산출물이며, PRD 본문·구현 명세를 포함하지 않습니다. WebSearch 미사용으로 가격·한도 수치는 사용자 fill-in 후 재검토 권장합니다.)
