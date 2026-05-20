---
id: R01-WA-full
round: 1
teammate: WA
axis_id: full
axis_name: Workflow Architect 전체 보고서
canonical_axis: orchestration
kind: raw
raw_full: true
created_at: 2026-05-17
agent_id: aff46a65bbb5a4599
agent_duration_ms: 379228
status: final
confidence: mixed
source_question: |
  Workflow Architect 역할로 한국+미국 주식 AI 투자 시스템(로컬 Claude Code 기반)의
  워크플로우 구조를 (A) Self-Contained vs (B) Integrated 양 branch로 심층 조사.
  6축(파이프라인 단위 / 분기·복구 / SOT / CLAUDE.md / Hooks / 멀티 Teammate)을
  각각 선택지·근거·트레이드오프와 함께. Claude Code 실제 한계는 항목·근거·확신도
  3열 표로. 추측/확인 필요는 명시 표기. 한국어 4000~6000 단어.
sources: []
linked:
  - R01-WA-A1-pipeline-unit
  - R01-WA-A2-branching-recovery
  - R01-WA-A3-sot-persistence
  - R01-WA-A4-claudemd-hierarchy
  - R01-WA-A5-hooks-mapping
  - R01-WA-A6-multi-teammate
  - R01-WA-A7-cc-limits
saas_flag: false
notes: |
  Anchor ② 점검 결과 violations 0. 경계선 3개(브로커 API · Anthropic API · QuantConnect Cloud)
  명시적 구분. `mcp__claude_ai_*` 도구군에 SaaS-FLAG 적용 권고.
---

# Workflow Architect — 심층조사

## 0. 메모(전제 검증)

**로컬 실행 전제를 흔드는 선택지가 있었는가?** → **No (단, 경계선 항목 3개 식별).**

본 조사를 진행하면서 명시적으로 SaaS·클라우드 호스팅 전제를 도입한 선택지는 등장하지 않았다. 다만 다음 세 영역은 "외부 API의 로컬 호출"과 "SaaS 전제"의 경계를 흐릴 수 있어 명시적으로 구분해 둔다.

- **(경계선 1) 한국투자증권·LS증권·Alpaca·IBKR REST/WebSocket** — 사용자 로컬 프로세스에서 HTTPS 요청을 발신하는 한 **외부 API의 로컬 호출**에 해당하며 제약 ②의 허용 범위 안이다. 단, 일부 브로커가 요구하는 "고정 IP 등록"은 ISP·NAT 환경에 따라 로컬 PC가 만족시키기 어려울 수 있어 후속 리스크로 기록.
- **(경계선 2) Anthropic API 호출 자체** — Claude Code 자체가 Anthropic 백엔드와 통신하므로 엄밀히는 "100% 오프라인"이 아니다. 그러나 사용자 데이터·SOT·체결 명령은 모두 로컬에 거주하고, LLM 추론만 원격에서 일어나는 구조는 본 제약의 의도(파일·체결·상태가 로컬)에 부합한다고 해석.
- **(경계선 3) 클라우드 백테스트 서비스(QuantConnect, Composer 등)** — Branch B에서 후보로 검토했으나 **명시적으로 제외**했다. 백테스트 데이터·결과가 외부에 거주하게 되어 제약 ②를 깬다.

**향후 분석 중 SaaS 전제가 끼면 즉시 표기 약속:** 이후 단락에서 SaaS 의존이 발견되면 `[SaaS-FLAG]`로 강조하고 즉시 대안을 병기한다.

---

## 1. Branch A: Self-Contained (Claude Code 단독 완결)

### 가정 재확인
Claude Code 내장 기능(CLAUDE.md 계층, `.claude/agents`, `.claude/hooks`, `.claude/commands`, `.claude/skills`, Sub-agents, Skill 트리거)만으로 스크리닝→리서치→포트폴리오/리스크→주문→사후관리→저널의 전체 파이프라인을 구현. MCP·외부 도구는 "데이터 읽기/쓰기 최소화"에만 사용. 즉, **계산 로직·의사결정·상태머신은 모두 Claude Code 워크플로우 내부에 거주**한다.

### 1-A.1 파이프라인 기본 단위: 태스크 vs 세션 vs 프롬프트 체인

세 가지 후보를 분리해 평가한다.

**① 태스크 단위 (Slash Command 1개 = 파이프라인 1단계)**
- 구현: `/screen-kr`, `/screen-us`, `/risk-check`, `/order-build`, `/journal-close` 등 단계별 슬래시 커맨드를 `.claude/commands/`에 정의하고, 각 커맨드가 자기 입력 파일(예: `state/screen_input.yaml`)을 읽고 출력 파일을 쓰는 형태.
- 강점: 재진입성·재현성이 가장 높다. 단계마다 명시적 입·출력 계약이 존재 → 실패한 단계만 재실행 가능. 주식 도메인에서 "오후 3:20 스크리닝은 성공, 3:25 리스크 게이트는 실패" 같은 부분 실패를 깔끔히 처리.
- 약점: 사용자가 단계마다 호출해야 하므로 "완전 자동"으로 가려면 별도의 외부 스케줄러(Windows 작업 스케줄러, cron) 또는 `loop` skill에 의존. 이는 Claude Code "단독"의 경계를 약간 흐린다.
- 주식 도메인 적합성: **높음**. 시점 의존성(장 시작 9:00 KST, 미장 22:30 KST 등)이 강한 워크플로우는 단계마다 timestamp를 기록·검증할 수 있어야 하는데, 태스크 단위가 가장 자연스럽다.

**② 세션 단위 (`/clear`로 분리되는 대화 1개 = 파이프라인 1실행)**
- 구현: SessionStart Hook이 SOT를 읽어 컨텍스트를 주입하고, 한 세션 안에서 스크리닝→리서치→리스크→주문이 연속 실행. SessionEnd Hook이 결과를 SOT에 커밋.
- 강점: 컨텍스트 연속성이 가장 높다. LLM이 이전 단계의 추론을 잊지 않은 채 다음 단계로 진행 → 리서치 단계의 정성적 판단이 리스크 게이트에서 그대로 활용 가능.
- 약점: 한 세션이 길어질수록 컨텍스트 압축(`PreCompact`) 위험. 주식 워크플로우에서 한 세션이 30분을 넘으면 시세가 이미 바뀌어 있어 의사결정 일관성이 깨진다. **시점 의존성과 세션 길이가 정면 충돌**.
- 주식 도메인 적합성: **중간**. 리서치 단계처럼 시점 민감도가 낮은 구간에만 사용하고, 주문·체결 단계는 분리하는 하이브리드가 현실적.

**③ 프롬프트 체인 (Sub-agent 위임 그래프)**
- 구현: `/run-daily-kr` 같은 오케스트레이터 커맨드가 `screener-agent` → `researcher-agent` → `risk-agent` → `trader-agent` → `journalist-agent`를 순차/병렬 호출. 각 sub-agent는 자기만의 컨텍스트 윈도우를 가진다.
- 강점: 컨텍스트 격리로 토큰 효율이 높음. reviewer/fact-checker를 별도 sub-agent로 두는 4계층 품질 게이트와 자연스럽게 결합.
- 약점: sub-agent 사이의 데이터 전달이 "파일 또는 반환 텍스트" 두 가지뿐이라 복잡한 자료구조(시계열 DataFrame, 옵션 체인) 전달이 비효율적. 또한 sub-agent의 실패 처리는 호출자 측에서 텍스트 파싱으로 추론해야 함(확인 필요).
- 주식 도메인 적합성: **높음**, 단 데이터가 가벼울 때(스크리닝 결과 후보 50종목 이하)에 한함.

**트레이드오프 요약**

| 차원 | 태스크 | 세션 | 프롬프트 체인 |
|---|---|---|---|
| 재현성 | ★★★ | ★ | ★★ |
| 시점 일관성 | ★★★ | ★ | ★★ |
| 컨텍스트 연속성 | ★ | ★★★ | ★★ |
| 토큰 효율 | ★★ | ★ | ★★★ |
| 부분 실패 복구 | ★★★ | ★ | ★★ |

**권장 조합(조사 결과로서의 선택지 제시):** 외층은 태스크 단위, 내층(리서치)은 프롬프트 체인. 세션 단위는 인터랙티브 디버깅 모드에만.

### 1-A.2 분기·반복·실패 복구

**분기 메커니즘 후보**
- **Hook exit code 분기**: PreToolUse Hook이 비-0을 반환하면 도구 호출 자체가 차단된다(공식 문서 기준). 주문 직전 위험 게이트를 PreToolUse Hook으로 두고 "포지션 한도 초과"면 차단하는 패턴이 매우 자연스럽다. 다만 exit code로 전달할 수 있는 것은 boolean 수준의 의사결정이지, "어느 분기로 갈지"를 결정하기는 어렵다.
- **Sub-agent의 조건부 호출**: 오케스트레이터 프롬프트 안에 "IF X THEN call agent A ELSE call agent B" 형태로 자연어 분기를 둘 수 있다. LLM 비결정성 때문에 동일 입력에 다른 분기를 탈 가능성 있음 → **결정성이 중요한 주문 단계에는 부적합**.
- **State machine in SOT**: SOT 파일(state.yaml)에 현재 phase를 명시(`phase: SCREEN_DONE`)하고, 다음 커맨드가 phase를 검증·전이. 가장 결정적이고 디버깅이 쉽다.

**반복(루프) 메커니즘**
- Claude Code 자체에 명시적 `for` 루프 구문은 없음. LLM이 자연어로 "각 종목에 대해" 반복 처리하거나, 슬래시 커맨드를 외부 스크립트가 반복 호출하는 두 가지뿐.
- 종목 수가 수십 개를 넘으면 LLM 자연어 반복은 누락·중복 위험. 외부 PowerShell/Python 스크립트가 종목 리스트를 받아 `claude -p` 형태로 슬래시 커맨드를 반복 호출하는 것이 안전(이는 "Claude Code 단독"의 경계를 살짝 넘는다 → Branch A의 한계로 기록).

**실패 복구**
- **재시도 예산(retry budget)**: SOT에 `retry_count`, `last_error` 필드를 명시하고, 각 단계 진입 시 Hook이 검증. 3회 초과 시 자동 중단·알림.
- **롤백 지점**: 각 단계 시작 시 SOT 스냅샷을 `state/snapshots/YYYYMMDDHHMM.yaml`로 보존. 실패 시 가장 최근 정상 스냅샷으로 복귀. Git 워킹 트리를 SOT 디렉토리에 두고 `git stash`/`git reset` 활용하는 변형도 가능(Claude Code 내장 X, 외부 git 호출 필요).
- **알림 채널**: SessionEnd/Stop Hook에서 텔레그램·이메일 발송. 본 환경에 `telegram:configure` skill이 존재함을 확인 → Claude Code 단독 범위 내에서 구현 가능.

**트레이드오프**: Hook 기반 게이트는 결정적이지만 표현력이 빈약(boolean). LLM 기반 분기는 표현력 풍부하지만 비결정적. **주식 도메인은 "주문 단계 = 결정적, 리서치 단계 = LLM"로 분리하는 것이 합리적**(선택지로서 제시, 단정 아님).

### 1-A.3 상태 저장 방식: 단일 SOT vs 분산 메모리

**단일 SOT 파일**
- 후보 포맷: YAML(가독성 최고, 주석 가능), JSON(파싱 쉬움, 주석 없음), Markdown(LLM 친화적, 구조 약함), SQLite(트랜잭션, 사람이 읽기 어려움).
- 주식 도메인 권장: **YAML + 별도 시계열은 Parquet/CSV로 분리**. 의사결정 상태(phase, holdings, risk_budget)만 YAML, 무거운 시계열은 외부 파일 참조.
- 동시성: 여러 sub-agent가 동시에 SOT를 쓰는 경우 race condition 가능. 파일 락(Windows에서는 `msvcrt.locking` 또는 `portalocker`)이 필요한데, Claude Code 내장 락 메커니즘 없음(확인 필요). PreToolUse Hook에서 락 획득 시도하는 패턴이 현실적.

**분산 메모리**
- 각 sub-agent가 자기 메모리 파일(`memory/screener.md`, `memory/researcher.md`)을 가지고, 오케스트레이터가 통합.
- 강점: 충돌 가능성 감소, sub-agent 단위 디버깅 용이.
- 약점: 전역 상태 일관성을 누가 보장하는가? "포지션은 1개"인데 여러 agent의 메모리가 각자 다른 holdings를 기록하면? **금융 도메인에서 holdings의 진실은 단 하나여야 함** → 분산은 부적합.

**아토믹 쓰기**
- Python·PowerShell 모두 "임시 파일 쓰기 → rename" 패턴으로 아토믹 쓰기 가능. Hook 스크립트에 이 패턴을 강제하는 것이 안전.
- Claude Code의 `Edit` 도구는 아토믹성을 보장한다고 명시되어 있지 않다(확인 필요). 중요 SOT에 대해서는 별도 스크립트로 쓰는 편이 안전.

**롤백 가능성**
- 매 단계 SOT 변경 직후 git commit을 자동화하면 `git reflog`로 모든 의사결정 이력 복구 가능. 본 환경의 안전 Hook(시크릿 필터, 위험 명령 차단)과 충돌 없음.

### 1-A.4 CLAUDE.md / 계층 메모리

**단일 파일 vs 계층 분할**
- 부모 프로젝트의 설계 철학이 "단일 파일 SOT + 계층적 메모리"라고 명시되어 있어, **CLAUDE.md를 단일 파일로 두되 import 구문으로 계층화**하는 패턴이 적합. Claude Code는 `@path/to/file` 형태로 다른 마크다운을 import 할 수 있다(공식 문서 기준).
- 토큰 비용: CLAUDE.md는 매 세션 시작 시 로드되므로 길수록 비용·지연 증가. 평소에는 핵심 정책(거래 시간, 최대 포지션, 보안 규칙)만 두고, 도메인별 상세는 `@docs/kr_market.md`, `@docs/us_market.md`처럼 import.
- 로드 순서·우선순위: 프로젝트 CLAUDE.md > 유저 CLAUDE.md(`~/.claude/CLAUDE.md`) > 디렉토리별 CLAUDE.md(공식 문서). 충돌 시 어떤 것이 우선인지에 대해서는 공식적으로 "프로젝트 우선"이라 명시되지만, 실효 결합 방식은 단순 concat에 가까운 것으로 알려짐(확인 필요).

**주식 도메인 계층 제안(선택지)**
- 루트 CLAUDE.md: 보안·금지 사항·SOT 경로·트레이딩 시간대(KST/EST)
- `@docs/policies/risk.md`: 포지션 한도·손절 룰·최대 회전율
- `@docs/playbooks/screening.md`: 시장별 스크리닝 매뉴얼
- `@docs/playbooks/order.md`: 주문 빌더 규칙·주문 유형 매트릭스
- `.claude/agents/*.md`: 각 sub-agent 시스템 프롬프트(별도 컨텍스트)

**트레이드오프**: 계층이 깊어질수록 관리 부담 증가. 6~10개 파일 수준이 인지부담 한계로 보임(추측).

### 1-A.5 Hooks 활용 — 주식 워크플로우 매핑

각 Hook 이벤트별 주식 도메인 사용처:

- **SessionStart**
  - 시장 상태(개장/폐장/휴장) 조회·주입
  - 미체결 주문·미결제 포지션 SOT 로드
  - 전일 PnL·당일 리스크 예산 계산
  - 한국 휴장일 캘린더·미국 ETF 휴장일 캘린더 검증
- **PreToolUse** (가장 중요한 게이트)
  - `Bash` 도구로 주문 스크립트(`order.py`)를 호출하기 직전: 포지션 한도, 일일 회전율, 시장 시간 검증 → 위반 시 exit 2로 차단
  - `Write` 도구로 SOT 수정 직전: 스키마 검증(YAML lint)
  - 시크릿 필터: 외부 API 키가 LLM에 노출되는 경로 차단
- **PostToolUse**
  - 주문 응답 파싱·SOT의 holdings 갱신
  - 스크리닝 결과 캐시(`cache/screen/YYYYMMDD.parquet`) 적재
  - TDD Guard 스타일: 테스트 통과 후만 다음 단계 진행
- **Stop / SessionEnd**
  - 저널 자동 작성·텔레그램 요약 발송
  - SOT git commit
  - 미체결 주문 알람
- **PreCompact**
  - 압축 전 핵심 의사결정(매수 사유·매도 사유)을 별도 영구 파일로 추출 → 압축 후에도 보존
  - 주식 도메인에서 가장 가치 있는 Hook 중 하나. 의사결정 이력은 사후 검증·과세 보고에 필수
- **UserPromptSubmit** (확인 필요 — 일부 버전에서 지원)
  - 사용자가 자연어로 종목 코드 언급 시 자동으로 시세 첨부

**시장 개장 직전 컨텍스트 로드(예시 흐름)**
1. 외부 스케줄러가 08:50 KST에 `claude -p "/morning-brief-kr"` 호출
2. SessionStart Hook이 실행 → 어제 종가, 야간 미국 시장, 외환, FOMC 일정, 보유 종목 뉴스를 SOT에 주입
3. 슬래시 커맨드 본체가 LLM 분석 수행
4. Stop Hook이 결과를 `journal/YYYYMMDD_morning.md`에 commit

**트레이드오프**: Hook이 많아질수록 토큰·지연 증가. 또한 Hook 스크립트 자체의 실패가 워크플로우를 막을 수 있으므로 **Hook은 짧고 결정적이어야 함**.

### 1-A.6 멀티 Teammate 실행 (컨텍스트 격리·결과 통합)

"Teammate"를 본 조사에서는 **동시 실행되는 sub-agent 또는 별도 Claude Code 인스턴스**로 해석한다.

**컨텍스트 격리**
- Sub-agent는 자체 컨텍스트 윈도우를 가진다(공식 문서). 호출자에게 텍스트 결과만 반환 → 격리 효과 있음.
- `/fork` 명령은 현재 세션의 컨텍스트를 복제해 별도 분기를 만든다(확인 필요 — 버전별 차이 있을 수 있음). 시나리오 분석("FOMC 25bp 인하 시 vs 동결 시")에 유용.

**결과 통합**
- Sub-agent 결과는 자연어 텍스트로만 돌아오므로, 구조화된 결과를 받으려면 sub-agent에게 "결과는 JSON으로만 출력하고 다른 텍스트 금지" 같은 강제 포맷을 명령해야 함. LLM 비결정성으로 인해 100% 신뢰는 어렵다 → 호출자 측에서 JSON 파싱 실패 처리 필수.
- 동일 SOT를 여러 sub-agent가 동시에 쓰는 시나리오는 위험. **읽기는 병렬, 쓰기는 직렬화(오케스트레이터가 단독으로 commit)** 패턴이 권장.

**동일 SOT 충돌 방지**
- Lock file (`state/.lock`) + PID 기록
- 모든 쓰기는 임시 파일 → rename
- Git commit hash를 SOT 헤더에 기록해 stale write 감지

**주식 도메인 적용 예시**
- 시장별 동시 분석: `kr-researcher` + `us-researcher` 병렬 실행 → 각자 자기 시장 시계열만 조회 → 오케스트레이터가 통합 포트폴리오 리스크 계산
- 의견 다양성: 같은 종목을 `bull-analyst`, `bear-analyst`, `quant-analyst` 세 sub-agent에게 동시 분석시키고 reviewer agent가 통합(4계층 품질 게이트의 자연스러운 확장)

---

### Branch A 결론

**단독 가능 범위**
- 시점 의존도가 낮고(분 단위 X) 데이터 크기가 작은(종목 수십, 시계열 수개월) 워크플로우는 단독 구현 가능.
- 구체적으로: 일봉 기반 스크리닝, 주간 리뷰, 월간 리밸런싱, 저널 작성, 정성 리서치 보조.

**강점 Top 3**
1. **재현성·감사성**: 모든 의사결정이 마크다운/YAML로 남고 git에 commit됨. 금융 도메인 사후 감사 요건 충족 용이.
2. **보안 Hook 결합**: 시크릿 필터·위험 명령 차단·TDD Guard가 그대로 적용 → 주문 단계에 강력한 안전망.
3. **외부 의존 최소**: 인터넷 끊김·API 장애 시에도 분석 단계는 정상 동작(시세 데이터만 사전 캐시되어 있으면).

**한계**
- 분 단위 모니터링·실시간 체결 처리 불가능. LLM 추론 지연(수 초~수십 초)이 본질적 병목.
- 무거운 백테스트·옵션 그릭 계산 같은 수치 작업을 LLM에 시키는 것은 비효율·부정확. **반드시 외부 스크립트 호출 필요** → 순수 Branch A로는 백테스트 품질 게이트 불완전.
- 종목 수백 개 스크리닝에서 LLM 자연어 반복은 누락 위험. 외부 스크립트로 fan-out 필요.

**반드시 포함할 구성 요소 Top 5**

| # | 요소 | 복잡도 | 비고 |
|---|---|---|---|
| 1 | SOT(state.yaml) + 스키마 검증 Hook | 낮음 | YAML + pydantic/JSON schema |
| 2 | 시장 캘린더 SessionStart Hook (KR/US 휴장일) | 낮음 | 캘린더는 정적 파일로 보존 |
| 3 | 주문 PreToolUse 게이트 (포지션·리스크·시간) | 중간 | exit code 2 차단 + 사유 로그 |
| 4 | Sub-agent 트리 (screener / researcher / risk / trader / journalist + reviewer) | 중간 | 4계층 품질 게이트 매핑 |
| 5 | PreCompact 의사결정 보존 Hook | 높음 | 추출 규칙·중복 제거 로직 필요 |

**🅿️ 파킹 로트(범위 밖 발견)**
- (A-P1) `loop` skill과 외부 스케줄러의 책임 분할 — 어느 쪽이 진실의 소스인가
- (A-P2) Sub-agent의 결과 포맷 강제 신뢰도 — JSON 파싱 실패율 측정 필요
- (A-P3) Windows 환경에서의 파일 락 라이브러리 선택(`portalocker` vs `msvcrt`)
- (A-P4) `/fork`의 실제 격리 수준 — 메모리 공유 여부 검증 필요
- (A-P5) CLAUDE.md import 깊이 한계 — 3단계 이상 중첩 시 동작(추측)

---

## 2. Branch B: Integrated (외부 도구 연동 전제)

### 가정 재확인
가격·뉴스·체결은 외부 API(한국투자증권 KIS, LS증권, Alpaca, IBKR TWS, Polygon, Tiingo, AlphaVantage, 네이버 금융, FMP 등), 백테스트는 로컬 Python(vectorbt, backtrader, zipline-reloaded, bt), 데이터 영속은 SQLite + Parquet, LLM은 Claude Code + 필요 시 로컬 Ollama. MCP 서버를 백본으로 사용. **모든 실행은 사용자 로컬 PC에서**.

### 2-B.1 파이프라인 기본 단위

태스크/세션/프롬프트 체인의 세 단위는 Branch A와 동일하나, **데이터 계산은 MCP 서버나 Python 스크립트로 위임**되므로 LLM 단의 작업이 가벼워진다.

**Branch B에서의 변화**
- 태스크 단위 슬래시 커맨드 = 얇은 오케스트레이터. 실제 계산은 `python scripts/screen.py` 호출.
- 세션 단위는 여전히 시점 의존성과 충돌하나, 무거운 계산이 빠지므로 세션 길이가 짧아져 PreCompact 위험 감소.
- 프롬프트 체인의 sub-agent는 "MCP 도구 호출자" 역할이 주가 됨. 도구 호출 → 결과 요약 → 다음 단계로 전달.

**주식 도메인 적합성 변화**
- 시점 일관성 ↑ (외부 시세 API 호출이 빠름)
- 재현성 ↓ (외부 API 응답이 시점마다 다를 수 있음 → 응답 캐시 정책이 핵심)
- 토큰 효율 ↑↑ (LLM이 시계열을 직접 다루지 않음)

### 2-B.2 분기·반복·실패 복구

**분기**
- MCP 도구 응답을 보고 LLM이 자연어 분기 + Hook의 exit code 분기 + Python 스크립트의 명시적 if 분기 세 층이 공존. 책임 분할이 핵심.
- 권장(선택지): **결정적 분기는 Python, 자연어/정성 분기는 LLM, 안전 게이트는 Hook**.

**반복(루프)**
- Python 스크립트 측에서 종목 리스트 fan-out 처리 → LLM이 자연어 반복을 하지 않아도 됨. 누락 위험 해결.
- 비동기 처리(`asyncio`)로 외부 API 동시 호출 가능 → 100종목 스크리닝이 수 초 내 완료.

**실패 복구**
- 외부 API 폴백 트리 필수:
  - 가격: KIS → LS → 네이버 → 캐시
  - 미국 시세: Alpaca → Polygon → Tiingo → AlphaVantage → 캐시
  - 뉴스: 한경 → 연합 → 네이버 → RSS 캐시
- 폴백은 Python 측에서 처리, LLM은 "fallback_used: kis_failed → ls_ok" 메타데이터만 받음.
- Idempotency: 주문 단계는 client_order_id를 기준으로 중복 방지. KIS·Alpaca·IBKR 모두 client_order_id 지원(확인 필요 — 브로커별 명칭 다름).

### 2-B.3 상태 저장 방식

**SQLite + Parquet 권장 조합**
- 의사결정 상태·주문·체결: SQLite (트랜잭션·동시성)
- 시계열(분봉·일봉): Parquet (압축률·읽기 속도)
- LLM이 직접 읽을 요약: 마크다운/YAML (Branch A의 SOT 유지)

**왜 SQLite인가**
- Python 표준 라이브러리(`sqlite3`)로 추가 설치 불필요
- WAL 모드로 다중 reader + 단일 writer 동시성
- Windows에서 안정적 동작 확인 가능(확인 필요 — Windows의 파일 락은 Unix와 차이 있음)

**LLM ↔ DB 인터페이스**
- LLM이 SQL을 직접 작성하게 두는 것은 위험(스키마 변경 시 깨짐). **저장 프로시저 격의 슬래시 커맨드 또는 MCP 도구**를 두고 LLM은 그것만 호출.
- 예: `/holdings-current`, `/orders-pending`, `/pnl-today` 같은 read-only 도구.

**롤백**
- SQLite는 트랜잭션 롤백 내장. 단계별 commit 단위 명시.
- Parquet은 immutable append-only 패턴(`partition_date=YYYYMMDD/`) → 잘못된 파티션 삭제로 롤백.

### 2-B.4 CLAUDE.md / 계층

Branch A와 동일 구조 유지하되, 추가:
- `@docs/integrations/kis.md`, `@docs/integrations/alpaca.md` 등 외부 API별 정책 파일
- `@docs/mcp/inventory.md`: 사용 중인 MCP 서버 목록·버전·로컬 작동 확인 일자

**토큰 비용 주의**: 외부 통합 문서가 길어지기 쉬움. CLAUDE.md에 import 하지 말고 sub-agent가 필요 시에만 읽는 패턴 권장.

### 2-B.5 Hooks 활용 (Branch A에 더해진 것)

- **PreToolUse**: MCP 도구 호출 직전 인증 토큰 만료 검사 → 만료 시 자동 갱신 또는 차단
- **PostToolUse**: 외부 API 응답을 캐시(`cache/api/YYYYMMDD/`)에 적재 → 동일 요청 재실행 시 재사용
- **SessionStart**: MCP 서버 헬스체크. 죽어 있으면 자동 재시작 또는 사용자 알림
- **시크릿 필터**: 외부 API 키가 로그·SOT·LLM 입력에 노출되는 경로 차단. 본 환경의 시크릿 필터 Hook과 자연스럽게 결합.

**키 보관·로테이션**
- OS 키체인 활용(Windows Credential Manager, macOS Keychain). Python `keyring` 라이브러리가 표준.
- `.env` 파일은 git ignore + 별도 디렉토리(`%APPDATA%/agentic-trader/`)에 보관.
- 로테이션: 분기별 키 교체 알람을 캘린더 hook으로(작은 항목).

### 2-B.6 멀티 Teammate 실행

Branch A의 sub-agent 격리 + **MCP 서버를 통한 단일 진실의 소스**.

- 모든 sub-agent가 "주문 상태"를 알고 싶을 때 → MCP 도구 `get_orders()` 호출 → SQLite 단일 소스 조회 → 격리되어 있어도 일관된 결과.
- 동시 쓰기 충돌은 SQLite 트랜잭션이 해결.

**MCP 서버 후보 (확인 필요 — 2026-05 기준 추정·일부 추측 포함)**
- **(추측)** alpaca-mcp: Alpaca 거래 API용 — 커뮤니티에서 비공식 구현 다수 보고됨, 공식 여부 확인 필요
- **(추측)** ibkr-mcp / ib-async-mcp: IBKR TWS Gateway 래퍼 — 공식 X
- KIS·LS의 공식 MCP는 알려진 바 없음(확인 필요) → 자체 구현 필요
- `mcp__claude_ai_Gmail__*`, `mcp__claude_ai_Google_Calendar__*` 등 본 환경에 노출된 MCP들은 SaaS 백엔드 의존 가능성 큼 — **트레이딩 핵심 경로에 사용 금지** `[SaaS-FLAG]`(주의: 알람·일정 발송 같은 보조 용도에만)
- `mcp__claude_ai_Notion__*`: 저널 백업 용도로는 매력적이지만 SOT를 Notion에 두면 ②번 제약 위반 → 저널 **사본** 동기화에만 허용

**자체 MCP 서버 구축 선택지**
- Python `mcp` SDK로 KIS/LS/Alpaca 래퍼를 stdio MCP 서버로 작성 → 로컬에서만 동작.
- 강점: 인증·캐시·폴백을 한 곳에 집중. 다른 LLM 클라이언트로도 재사용 가능.
- 약점: 유지보수 부담. 브로커 API 변경 시 즉시 수정 필요.

**외부 도구 실패 시 폴백 트리(요약)**
```
주문 단계:
  primary(KIS) 실패
    → secondary(LS) 시도
    → 둘 다 실패 시: 주문 중단 + 텔레그램 알람 + SOT에 OPS_LOCK 플래그
    → OPS_LOCK 동안 모든 주문 시도 차단(PreToolUse Hook)

시세 단계:
  primary 실패
    → 캐시 최신 데이터 + stale_warning 플래그
    → stale_warning 있으면 주문 단계는 자동 보수 모드(주문 크기 50% 축소 또는 차단)

뉴스 단계:
  실패 시 정성 분석 단계 SKIP, 정량 단계만 진행
```

### Branch B 결론

**확장 가능 범위**
- 일중(분 단위) 모니터링·자동 체결·옵션·페어트레이딩·통계차익·중규모 백테스트까지 가능.
- 외부 데이터 품질이 곧 전체 품질의 상한.

**강점 Top 3**
1. **확장성**: 데이터·계산을 도구에 위임하므로 LLM은 의사결정·문서화에 집중 → 워크플로우가 커져도 토큰 폭증 없음
2. **현실성**: 실제 체결·실시간 시세·옵션 그릭 등 LLM이 못 하는 영역을 외부 도구가 보완
3. **MCP의 재사용성**: 같은 MCP 서버를 Claude Code·Claude Desktop·다른 클라이언트가 공유 → 도구 자산화

**한계**
- 외부 의존성 폭증 → 장애 표면적 증가
- MCP 생태계 미성숙(2026-05 기준 추측): 비공식 서버 다수, 보안·품질 보장 어려움
- 키·인증 관리가 곧 보안 핵심. 시크릿 필터 Hook의 완성도가 결정적
- 백테스트 라이브러리별 결과 차이(슬리피지·수수료 모델) → 결과 비교 정합성 별도 검증 필요

**반드시 포함할 구성 요소 Top 5**

| # | 요소 | 복잡도 | 비고 |
|---|---|---|---|
| 1 | 자체 MCP 서버 (브로커 + 시세) | 높음 | 폴백 트리 내장 |
| 2 | SQLite 트랜잭션 기반 holdings/orders 도메인 모델 | 중간 | 마이그레이션 도구 동반 |
| 3 | 시크릿 관리(OS 키체인 + 시크릿 필터 Hook) | 중간 | 자동 로테이션 옵션 |
| 4 | 백테스트 러너(`vectorbt` 또는 `backtrader` 중 택1)와 정량 게이트 | 높음 | 슬리피지 모델 표준화 |
| 5 | 외부 API 캐시 레이어(PostToolUse Hook) | 낮음 | 1일/1시간/실시간 캐시 정책 |

**🅿️ 파킹 로트**
- (B-P1) MCP 서버의 streaming 응답(WebSocket 시세) 지원 여부 — 2026-05 기준 확인 필요
- (B-P2) IBKR Gateway의 항시 가동 부담(가정용 PC에서 24/7 운영) — 전력·재부팅 정책
- (B-P3) 백테스트 결과의 LLM 해석 신뢰도 — 수치 표 해석 시 환각 빈도 측정 필요
- (B-P4) 로컬 LLM(Ollama) 라우팅 기준 — 어떤 작업을 Claude 대신 로컬에 보낼 것인가
- (B-P5) 옵션 체인 데이터 라이선스 (Polygon 유료 티어, OPRA 라이선스 비용)
- (B-P6) 한국 시장 분봉 데이터 합법적 소스 — KRX 정식 라이선스 vs 비공식 크롤링의 법적 회색지대

---

## 3. Claude Code 실제 한계 표

본 표는 2026-05-17 기준 알려진 사실과 본 조사가 직접 검증하지 못한 항목을 함께 표시한다. **상당수 항목이 모델 버전·CLI 버전에 따라 달라지므로 (추측)/(확인 필요) 표기를 적극 사용**한다.

| # | 항목 | 알려진 한도 | 출처 | 확신도 |
|---|---|---|---|---|
| 1 | Context window | 본 모델(Claude Opus 4.7 1M)의 경우 시스템 프롬프트 메타에 "1M context"가 명시됨. 실효 토큰은 입력+사고+출력 합산이므로 800k 내외(추측)에서 압축 발생 가능 | 시스템 메시지 메타 | 중 |
| 2 | 단일 응답 출력 토큰 | 모델별 상이. Claude 4.x 계열 일반적으로 8k~16k 출력 토큰 한도(확인 필요) | Anthropic 공식 문서(과거 시점) | 저 |
| 3 | 동시 Sub-agent 수 | Claude Code 공식 문서 상 명시적 상한 없음. 실무적으로 4~10개 병렬이 보고됨(추측). 토큰 예산은 호출자 컨텍스트와 별도 | 커뮤니티 보고 | 저 |
| 4 | Sub-agent 토큰 소비 | 각 sub-agent가 독립 컨텍스트 → 동시 N개 = 비용 N배 | 일반론 | 중 |
| 5 | Hooks 이벤트 종류 | SessionStart, SessionEnd, Stop, PreCompact, PreToolUse, PostToolUse, UserPromptSubmit(일부 버전), Notification(일부) | 공식 문서(시점 차이) | 중 |
| 6 | Hooks exit code 의미 | 0=정상, 2=차단(stderr가 LLM에 전달), 기타=경고(확인 필요) | 공식 문서 | 중 |
| 7 | Hook 스크립트 timeout | 기본 60초(추측). 설정으로 변경 가능 여부 확인 필요 | 커뮤니티 | 저 |
| 8 | `/fork` 동작 | 현재 세션 컨텍스트를 새 세션으로 복제. 메모리 공유 여부, 사용 가능 여부는 버전별 차이(확인 필요) | 본 환경 deferred tools에 `EnterWorktree`/`ExitWorktree` 존재 → fork 의미가 git worktree로 진화했을 가능성 | 저 |
| 9 | Skill 트리거 | description 매칭 기반 자동 호출. 동시 호출은 단일(확인 필요) | 본 시스템 메시지 안내 | 중 |
| 10 | MCP 서버 통신 | stdio + JSON-RPC 표준. SSE/HTTP 변형 존재. 로컬 stdio가 가장 보편 | MCP 사양 | 고 |
| 11 | MCP 도구 호출 timeout | 기본값 불명(확인 필요). 장기 실행 도구는 별도 처리 필요 | - | 저 |
| 12 | 무거운 데이터 인메모리 한계 | LLM 컨텍스트에 시계열을 직접 넣으면 토큰 폭증. 일봉 1년 × 100종목 = 약 25k 행 → 그대로 텍스트화하면 수십만 토큰 → **불가능에 가까움**. 요약·집계 후 전달이 필수 | 토큰 산정 일반론 | 고 |
| 13 | 동시 파일 쓰기 안전성 | 내장 락 메커니즘 명시되지 않음. 사용자 측에서 보장 필요 | - | 중 |
| 14 | Hook의 환경 변수 접근 | OS env + Claude Code 주입 변수($CLAUDE_PROJECT_DIR 등). 정확한 변수 목록은 버전별 차이(확인 필요) | 공식 문서 | 중 |
| 15 | 슬래시 커맨드 인자 파싱 | `$ARGUMENTS` 단순 치환. 복잡한 파서는 없음 | 공식 문서 | 고 |
| 16 | EnterWorktree/ExitWorktree | 본 환경에 deferred tool로 존재 → git worktree 기반 격리된 작업 공간 제공으로 추정(추측) | 본 시스템 메시지 | 저 |
| 17 | TaskStop | 본 환경 deferred tool로 존재 → 백그라운드 작업 중단용으로 추정(추측) | 본 시스템 메시지 | 저 |
| 18 | Monitor | 백그라운드 프로세스 stdout 스트리밍(시스템 메시지에 설명 있음) | 본 환경 | 고 |
| 19 | WebFetch/WebSearch | 외부 fetch 가능. 그러나 잦은 호출 시 비용·rate limit 우려(확인 필요) | 본 환경 | 중 |
| 20 | 비결정성 | 동일 프롬프트 + 동일 모델이라도 출력 변동 존재(temperature 외 요인). **금융 의사결정의 결정성은 LLM에 의지하지 말 것** | 일반론 | 고 |

**한계로부터 도출되는 설계 원칙(조사 결과로서의 단정 아님, 제안)**
- 컨텍스트는 "요약 후 주입", 원본 시계열은 외부 파일·DB에
- 결정성이 필요한 단계는 Hook + 외부 스크립트로 (LLM 분기 금지)
- 모든 외부 호출은 캐시 + 폴백 + idempotency key
- 버전별 차이가 큰 기능(특히 /fork, UserPromptSubmit, MCP timeout)은 CI에서 매주 self-check

---

## 4. Branch A vs B 비교

### 정성 비교

| 차원 | Branch A | Branch B |
|---|---|---|
| 구현 난이도 | 낮음~중 | 높음 |
| 초기 가동 시간 | 짧음(1~2주 추측) | 김(1~3개월 추측) |
| 유지보수 부담 | 낮음 (Claude Code 업데이트만 추종) | 높음 (브로커 API·MCP 서버·라이브러리 다중 추종) |
| 실시간성 | 일·주 단위 | 분·초 단위 가능 |
| 종목 수 확장성 | 수십 | 수백~수천 |
| 백테스트 품질 | 매우 제한적 | 본격적 |
| 시장 커버리지 | 단일 시장 적합 | 다시장 동시 적합 |
| 비결정성 위험 | 높음(LLM이 곳곳에 개입) | 낮음(결정적 코드가 핵심 경로) |
| 보안 표면적 | 작음 | 큼(키·MCP·외부 API) |
| 의사결정 감사성 | 매우 좋음(마크다운) | 좋음(DB + 마크다운 병행) |
| 장애 표면적 | 작음 | 큼 |
| 학습 곡선 | 낮음 | 높음 |
| 향후 확장 여력 | 낮음 | 높음 |

### 정량 비교(추정치 — (추측) 표기)

| 지표 | Branch A (추측) | Branch B (추측) |
|---|---|---|
| 1회 일일 워크플로우 토큰 소비 | 50k~150k tokens | 20k~80k tokens (LLM이 가벼움) |
| 1회 일일 워크플로우 소요 시간 | 5~15분 | 1~5분 |
| 종목 100개 스크리닝 가능 여부 | 누락 위험 큼 | 가능 |
| 분 단위 모니터링 가능 여부 | 불가 | 가능 |
| 동시 워크플로우 실행 수 | 1~2 | 5+ |
| 신규 시장 추가 시 작업량 | 작음(마크다운) | 큼(MCP·인증·캐시) |
| API 비용(LLM 외) | 0 | 월 수만 원~수십만 원 가능(데이터 티어에 따라) |

### 시점 의존성 단계별 적합 매트릭스

| 단계 | Branch A | Branch B |
|---|---|---|
| 스크리닝(일봉) | ★★★ | ★★★ |
| 정성 리서치 | ★★★ | ★★★ |
| 리스크 평가 | ★★ | ★★★ |
| 백테스트 | ★ | ★★★ |
| 주문 빌드 | ★★ | ★★★ |
| 주문 체결 | ✗ | ★★★ |
| 일중 모니터링 | ✗ | ★★ |
| 저널 작성 | ★★★ | ★★★ |
| 사후 분석 | ★★★ | ★★★ |

**해석(조사 결과로서의 관찰, 단정 아님)**: Branch A는 의사결정 워크플로우의 "사람 보조" 모드에 강하고, Branch B는 "에이전트 자동 실행"에 강하다. 두 가지가 양자택일이 아니라 **단계별로 선택해 조합 가능**하다는 점이 가장 중요한 관찰. 예컨대 리서치·저널은 Branch A 패턴, 주문·모니터링은 Branch B 패턴.

### 하이브리드 가능성 (선택지로서만 제시)

- "내층 자동·외층 수동": 외부 도구는 데이터 IO에만 쓰고, 모든 의사결정은 LLM. = Branch A에 가까운 하이브리드
- "내층 수동·외층 자동": 결정 트리는 Python 룰북, LLM은 정성 코멘트만 첨가. = Branch B에 가까운 하이브리드
- "사람 in the loop": 모든 주문은 사용자 명시 승인 필요. 양 브랜치에 직교적으로 결합 가능

본 조사는 어느 하이브리드가 우월한지 단정하지 않는다. PRD 작성 시 도메인별 시점 민감도·자본 규모·실패 비용을 기준으로 선택해야 한다.

---

## 5. 자기 점검

### 1층위(사실) — 빠진 항목

본 조사가 **사실 차원에서 충분히 다루지 못한 것**:
- Claude Code의 **rate limit·과금 모델**의 2026-05 기준 정확한 수치. Sub-agent 병렬 호출의 비용 함수.
- `/fork`, `EnterWorktree`, `ExitWorktree`의 **정확한 동작 사양**. 본 환경에 deferred tool로 노출되어 있다는 점만 확인했고, 격리 수준·메모리 공유·git worktree 통합 방식은 미확인.
- MCP 서버 생태계의 **공식·신뢰 가능 목록**. Anthropic 측 공식 MCP 카탈로그와 서드파티 안전성 평가가 본 조사에서 다뤄지지 못함.
- **한국 시장 분봉·호가 데이터의 합법적 소스**. KRX 정식 라이선스 비용·조건이 미확인 → Branch B의 한국 시장 분봉 처리는 법적 리스크를 동반할 수 있음.
- 한국 세무·고지 의무(양도세·해외주식 신고 등)와 워크플로우 저널의 **법적 증빙 적합성**.
- 본 환경의 deferred tools 중 `mcp__claude_ai_*` 서버들이 **로컬 stdio MCP인지 SaaS proxy인지** — 명칭으로 미루어 SaaS 가능성이 높지만 미확인. 트레이딩 핵심 경로에서는 사용 회피 필요.
- 백테스트 라이브러리별(`vectorbt` vs `backtrader` vs `bt`)의 **2026년 최신 유지보수 상태**.

### 2층위(구조) — 어디서 먼저 무너지나

**가장 먼저 균열이 생길 지점(가설)**
1. **SOT 동시성**: 멀티 sub-agent가 가벼운 워크플로우에서는 무사하나, 시장이 빠르게 움직이는 날(예: FOMC 직후)에 동시 쓰기 충돌이 발생하면 holdings·orders의 진실이 흔들린다. **금융 도메인에서 가장 치명적**. → 락·트랜잭션 설계가 PRD의 1순위.
2. **Hook의 결합도**: Hook이 많아질수록 디버깅이 어려워진다. PreToolUse Hook 하나가 잘못된 차단을 하면 모든 주문이 막힌다. **Hook은 짧고 가시화되어야 함**.
3. **외부 API 인증의 라이프사이클**: 토큰 만료·갱신·로테이션의 책임 주체가 흐려지면 새벽에 갱신 실패 → 아침에 시세 누락 → 잘못된 의사결정. 토큰 라이프사이클의 단일 책임자(Hook? Sub-agent? 외부 데몬?)를 명확히 해야 함.
4. **시간대 처리**: KST·EST·UTC의 혼선은 캘린더 hook 한 줄의 실수로도 발생. 단일 timezone 정책(권장: 내부는 UTC, 표시만 KST/EST)이 시스템 전반에 일관되게 적용되어야 함.
5. **LLM 비결정성의 누적**: 한 단계는 95% 정확하더라도 5단계가 직렬 연결되면 ~77%로 떨어진다. 단계별 결정성 강화(외부 룰북) 없이는 자동화 신뢰도가 빠르게 무너진다.
6. **컨텍스트 압축의 의사결정 손실**: PreCompact Hook이 의사결정 이력을 보존하지 못하면 사후 감사 불가 → 금융 도메인에서 가장 위험.

**구조적 위험의 우선순위(추측)**: SOT 동시성 > 컨텍스트 압축 손실 > LLM 비결정성 누적 > 외부 API 인증 라이프사이클 > Hook 결합도 > 시간대.

### 3층위(역방향) — 이 조사가 다루지 않은 축

이 조사가 **구조적으로 다루지 않은 영역**(향후 별도 리서치 권장):

- **사용자 인터페이스 차원**: 본 조사는 워크플로우 내부 구조만 다뤘다. 사용자가 일상에서 어떤 진입점(텔레그램 봇, CLI, GUI, 음성)으로 시스템에 명령을 내리는지·결과를 받는지는 별도 축이며, 이 차원이 워크플로우 단위 선택(태스크 vs 세션)에 영향을 줄 수 있음.
- **자본 규모·심리적 차원**: 워크플로우 자동화 정도는 자본 규모와 사용자 위험 감수도에 따라 달라져야 한다. 본 조사는 시스템 구조에만 집중했고, "얼마부터 어디까지 자동화가 합리적인가"는 다루지 않음.
- **다중 사용자 / 다중 계정**: 단일 사용자 단일 계정만 전제. 가족·법인·여러 브로커를 동시에 다루는 경우의 격리·권한 모델은 별도 설계.
- **백테스트 vs 페이퍼 vs 라이브의 동등성 검증**: 같은 전략을 세 환경에서 돌렸을 때 결과가 얼마나 다른가, 차이를 어떻게 줄이는가는 별도 주제. Branch B의 핵심이지만 본 조사는 표면만 다룸.
- **모델 라우팅**: Claude Opus / Sonnet / Haiku / 로컬 Ollama를 어느 단계에 쓸 것인가. 비용·지연·정확도의 3축 트레이드오프는 별도 리서치 가치 있음.
- **재해 복구·이전성(portability)**: 사용자가 PC를 바꿀 때 워크플로우 전체를 어떻게 이식하는가. SOT는 git으로 옮기면 되지만, MCP 서버·키·캐시·작업 스케줄러 항목까지 포함한 이전 절차는 별도 설계 필요.
- **법·세·규제**: 한국 자본시장법(투자자문업·일임업 경계), 미국 SEC 규정, 자동매매에 대한 브로커 약관 준수. **자동화 정도가 일정 임계를 넘으면 법적 등록 의무가 발생할 가능성**이 있다(추측 — 변호사 자문 필요). 본 조사는 이를 다루지 않음.
- **윤리·실패 보고**: 시스템이 잘못된 의사결정으로 손실을 냈을 때 누가 어떻게 책임지는가. 자동화 시스템의 실패 보고·사후 학습 루프는 설계되지 않음.
- **검증·테스트 전략**: 워크플로우 자체를 어떻게 테스트하는가(unit·integration·시나리오·재현 테스트). TDD Guard가 부모 프로젝트에 존재한다는 언급만 있을 뿐, 금융 도메인용 테스트 전략은 별도 깊이 필요.
- **관측 가능성(observability)**: 메트릭·로그·트레이스의 표준화. 본 조사는 SOT·저널만 다뤘고, 시스템 자체의 운영 메트릭(Hook 실행 시간, API 응답 시간, LLM 토큰 사용량 추이)은 다루지 않음.

---

### 조사자 노트 (PRD 작성자를 위한 메타 코멘트)

- 본 조사는 두 브랜치를 **양자택일**로 제시하지 않았다. PRD에서는 단계별 적합 매트릭스(섹션 4)를 출발점으로 삼아 **워크플로우 단계마다 다른 패턴을 채택**하는 하이브리드 설계를 검토할 것을 권한다.
- 본 환경에 노출된 deferred tools 중 `EnterWorktree`, `ExitWorktree`, `Monitor`, `TaskStop`은 Claude Code의 최신 격리·백그라운드 실행 모델을 시사한다. 이들의 정확한 동작을 1차로 검증한 뒤 PRD를 쓰는 것이 안전.
- 본 조사는 (추측)·(확인 필요) 표기를 의도적으로 자주 사용했다. PRD 작성 전 적어도 한 차례의 **사실 확인 패스**(Anthropic 공식 문서·MCP 사양·브로커 API 문서 직접 조회)를 권장한다.
- 보안 측면: 본 환경의 `mcp__claude_ai_*` 도구군은 명칭상 SaaS 백엔드 경유 가능성이 있다. **트레이딩 핵심 경로에는 절대 포함하지 않는다는 원칙**을 PRD 1장에 명시할 것을 권장 `[SaaS-FLAG 참고]`.
