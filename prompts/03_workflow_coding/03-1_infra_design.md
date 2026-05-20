# 3-1 Infrastructure Build 제작 명령

> 원본 노션 제목: **3-1) workflow를 실제 코드로 **구현하기 위한 ****‘Infrastructure Build (실행 기반 구축)’ 제작** 명령 - Infrastructure Build: "workflow-coding.md를 구현하라" 명령으로 에이전트, 스킬, Hook, P1 스크립트, state.yaml 등 Product Build를 자동 실행할 수 있는 실행 엔진 전체를 구축한다.**
>
> 출처: AI Pipe coding (Notion)
>
> 사용법: 이 파일 안의 prompt 블록을 Cursor의 Claude Code 입력창에 그대로 붙여넣고 실행하세요. 단계 사이의 `/clear` 명령은 Claude Code의 빌트인 컨텍스트 리셋 명령이므로 보이는 순간 그대로 입력하세요.

---

```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 비용 완전 무시. 최종 결과물의 "품질·질적 수준"이 절대 기준.
   정돈된 평가 기준 확보(code-convention / ADR / code-quality-guide)가 품질의 일부.

② SOT 불변 — Source of Truth 구조, 기존 workflow의 철학·목적·핵심은
   어떤 개선으로도 침범 불가. 침범 가능성이 보이면 설계 제안 전 먼저 보고하라.

③ 로컬 실행 불변 — 모든 구성은 사용자의 로컬 컴퓨터에서 자동 실행 전제.

④ 승인 후 구현 — 이 턴의 출력은 "Infrastructure Build 설계안 제안"뿐.
   실제 코드 구현·파일 생성은 금지. 대화를 통해 최종 설계안을 완성한다.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 ①②③ 중 상위 기준 절대 우선. ②가 흔들리면 ①③ 중단·보고.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: /prompt/workflow.md 다회차 성찰·반영 완료.
이번 단계: Infrastructure Build (실행 기반 구축) 설계안 제안 → 대화로 완성.
          (구현 시행은 나의 승인 후.)
핵심 참조 파일:
  - /prompt/workflow.md
  - /prompt/distill-partner.md
  - /prompt/crystalize-prompt.md
외부 참조 (반드시 참고):
  - https://code.claude.com/docs/en/agent-teams
  - https://www.anthropic.com/engineering/building-c-compiler
  - https://github.com/ykdojo/claude-code-tips
  - https://gist.github.com/kieranklaassen/4f2aba89594a4aea4ad64d753984b2ea
  - https://www.datacamp.com/tutorial/claude-code-hooks
[/SESSION HEADER]

[작업 지시 — 설계안 구상]
Claude Code의 Task Management System, fork, agent-teams, Agent Swarm,
orchestrator agent, sub agents, skills, hooks, commands, task verification 등을
적절히 조합해 /prompt/workflow.md 의 workflow를 구현한다.

요구사항:
1) 필요 시 skill-creator, subagent-creator, fork 관리자를 자체 제작 가능.
2) Task Management System / agent-teams / Agent Swarm / fork 를 기본 장착.
3) orchestrator agent + sub agents + skills + hooks + commands + task verification + fork
   를 적절히 조합해 workflow 구현.
4) fork 기능의 용처는 스스로 판단.
5) agents / subagents / skills / hooks / commands / task verification 등
   모든 기능 설명·제작·작동은 **영어** 사용.
6) teammate 구성은 workflow를 분석해 스스로 결정.
7) swarmTeam 실패 / teammate 무응답 / 팀 조율 붕괴 시 fallback 경로 필수 설계.

[절대 기준]
- 품질·질적 수준이 절대 기준 (속도·토큰 완전 무시).
- orchestrator agent가 전체 sub agents를 총괄.
- SOT(Source of Truth) 필수.
- 각 기능마다 TDD 테스트 검증 필수. TDD automation 수행하며 완성도 제고.

[정돈된 평가 기준 — 코드 구현 단계에서 필수]
- code-convention.md (상시 참고 지침)
- architectural-decision-records.md (아키텍처 기술적 결정 기록)
- code-quality-guide.md

[설계 품질 검증 — 보고 전 자기 점검]
1층위 (사실 확인): 요구사항 1~7 + 절대 기준 4개 + 평가 기준 3개가 설계에 모두 매핑되는가.
                   누락만 나열.
2층위 (구조 분석): 이 설계로 실제 구현 시작 시 어디가 먼저 무너지는가.
                   (예: SOT 충돌, teammate 조율 붕괴 시나리오, fallback 경로 부재)
3층위 (철학 정합성): 기존 workflow의 철학·목적·핵심이 보존되는가.
                     SOT 패턴이 침범되는 지점은 없는가. 증거 기반.

[출력 형식 — 설계안 제안]
A. 전체 아키텍처 개요 (orchestrator / subagents / skills / hooks / commands / fork 역할).
B. teammate 구성 계획.
C. SOT · TDD · fallback · 영어 운용 설계.
D. 평가 기준 3개 파일의 역할·작성 시점.
E. 대화로 확정이 필요한 결정 지점.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 문서는 구현용 설계도다. 모호성은 실패.
② 승인 후 구현 — 이 턴의 산출물은 /prompt/workflow-coding.md 하나뿐. 실제 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 설계안 제안·대화 확정.
이번 단계: 확정된 설계안을 /prompt/workflow-coding.md 문서로 저장.
[/SESSION HEADER]

[작업 지시]
1. 확정된 설계안을 /prompt/workflow-coding.md 로 기록.
2. 구성: 아키텍처 개요 / teammate / orchestrator / subagents / skills / hooks /
         commands / task verification / fork / fallback / SOT / TDD / 영어 운용 /
         평가 기준 3개 파일(code-convention / ADR / code-quality-guide) 작성 계획.
3. 각 섹션에 제1 목적 연결·로컬 실행 전제·SOT/RLM 보존 체크.

[품질 검증]
1층위: 설계안 항목 ↔ 문서 섹션 매핑. 누락만 나열.
2층위: 문서로 실제 구현 시작 시 어디가 먼저 모호해지는가.
3층위 (역방향): 문서가 다루지 않은 것.

[출력]
A. /prompt/workflow-coding.md 목차. B. 섹션별 핵심 요약. C. 모호 지점.
	```
	```json
/clear
	```
	참고)방향에 대한 질문을 할 경우, 대답하는 프롬프트
	```json
현재 제안을 위한 핵심 질문들에 어떤 선택을 해야 할 지 고민이 깊다.
내가 원하는 것은 분명하다.
"기존 workflow의 철학, 목적, 핵심은 완벽하게 보존한다" "단일 파일 SOT + 계층적 메모리 구조 설계 아래서 수 십개의 에이전트가 동시에 작동해도 데이터 불일치가 발생하지 않는다."는 절대 기준을 지키면서, 기능 개선을 하는 것이다.
이런 나의 의도에 맞는 선택지를 제안해 달라.
꼭 기억하라. 일부 기능의 업데이트가 전체 워크플로우의 철학, 목적, 핵심 기능과 단계를 붕괴시켜서는 안된다. 지금은 더 나은 기능 개선이 목적이지, 새로운 워크플로우를 만드는 것이 아니다.
특히, RLM(Recursive Language Model) 패턴은 절대 유지해야 한다.
해당 워크플로우가 작동할 때 '속도'와 '토큰 비용'은 완전히 무시하라. 내가 원하는 절대 기준은 최종결과물의 '품질'과 '질적 수준'이다. 다시 말한다. '품질'과 '최고 수준의 질적 결과물'이 **절대 기준**이다.
---
주의: 최종 구현은 나의 승인을 받고 시작해야 한다.
	```
	```json
전체 설계안을 바탕으로 구현용 Infrastructure Build 문서를 작성하고, [ /prompt ] 폴더 안에 workflow-coding.md 이름으로 저장해 두어라.
	```
	```json
/clear
	```
	첫 번째 성찰을 시키는 prompt
	```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 비용 완전 무시. 품질·질적 수준이 절대 기준.

② SOT + RLM 불변 — "기존 workflow의 철학·목적·핵심 완벽 보존" +
   "단일 파일 SOT + 계층적 메모리 아래 다수 에이전트 동시 작동 시 데이터 불일치 없음" +
   RLM 패턴 절대 유지. 이번 원칙 추가가 이 기준을 침범하면 제안 전 먼저 보고.

③ 승인 후 구현 — 이 턴의 산출물은 "추가 절대 원칙 반영 설계안 제안"뿐.
   실제 구현 금지. 문서 생성·수정도 이번 턴 아닌 다음 단계 별도 지시로.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 설계안 저장 완료.
이번 단계: 추가 절대 원칙(영어 운용 + 한국어 번역 서브에이전트)을 설계안에 반영한 새 제안 산출.
          이번 턴은 제안만. 구현은 승인 후.
[/SESSION HEADER]

[추가 절대 원칙]
1) 사용자가 워크플로우 실행 명령을 내리면, 모든 과정을 **영어**로 수행한다.
   사고 과정·작업·결과물 모두 영어.
   (이유: AI는 영어에서 가장 잘 작동. 영어 프롬프팅의 이점 최대화.)
2) 영어 original 결과물 생성 후, 각 단계마다 한국어로 번역하는 서브에이전트가 작동.
   원본 영어 + 한국어 번역 쌍으로 결과물을 저장.
   현재 워크플로우에 한국어 번역 담당(Task Management / agent-teams / Agent Swarm /
   orchestrator / sub agents / skills / hooks / commands / task verification)이
   없으면 즉시 신설 제안.

[제약 (이번 원칙 추가에도 유지)]
- 기존 workflow의 철학·목적·핵심 완벽 보존.
- 단일 파일 SOT + 계층적 메모리 → 데이터 불일치 없음.
- RLM 패턴 절대 유지.
- 새 워크플로우 제작 아님. 기능 개선.

[작업 지시]
1. 추가 절대 원칙을 설계안에 통합하는 방법을 구상.
2. 한국어 번역 서브에이전트의 위치·역할·트리거·SOT 통합 방식 제안.
3. SOT/RLM/철학 침범 위험을 자체 점검 후 보고.

[설계 품질 검증 — 3층위]
1층위 (사실 확인): 추가 원칙 1)2) ↔ 설계 반영 매핑. 미반영만 나열.
2층위 (구조 분석): 영어 운용 + 한국어 번역 쌍이 SOT·RLM·teammate 조율에
                   어떤 구조적 영향을 주는가.
3층위 (철학 정합성): 기존 철학·목적·핵심이 여전히 보존되는가. 증거 기반.

[출력 형식]
A. 추가 원칙 반영 설계 제안. B. 한국어 번역 서브에이전트 명세.
C. SOT/RLM 보존 체크.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 직전 제안의 확정 권장 조치로 한정.
② SOT + RLM 불변 — 영어 운용 + 한국어 번역 서브에이전트 추가가 SOT·RLM을 침범해선 안 됨.
③ 로컬 실행 불변 — 태그·전제 유지.
④ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 추가 절대 원칙(영어 운용 + 한국어 번역 서브에이전트) 반영 설계 제안 완료.
이번 단계: 확정 권장 조치를 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. 직전 제안의 확정 권장 조치를 식별.
2. /prompt/workflow-coding.md에 반영. SOT/RLM/철학 보존, 로컬 실행 유지.

[반영 품질 검증]
1층위: 반영되지 않은 권장 조치만 나열.
2층위: 반영 후 문서 일관성이 흔들리는 지점.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM 보존 재확인.
	```
	```json
/clear
	```
	두 번째 성찰을 시키는 prompt
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 비용 완전 무시. 품질·질적 수준이 절대 기준.
   sub agent vs agent-teams 선택 기준은 '품질'이지 '속도'가 아님.

② SOT + RLM 불변 — "기존 workflow 철학·목적·핵심 보존" +
   "단일 파일 SOT + 계층적 메모리 아래 다수 에이전트 동시 작동 시 데이터 불일치 없음" +
   RLM 패턴 절대 유지. SOT는 실제로 작동해야 한다.
   침범 가능성이 보이면 제안 전 먼저 보고.

③ 승인 후 구현 — 이 턴의 산출물은 "심층 성찰 보고서 + 권장 조치"뿐.
   /prompt/workflow-coding.md 본문 수정 금지. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: /prompt/workflow-coding.md 영어·번역 원칙 반영 완료.
이번 단계: 30년차 시니어 아키텍트 관점의 Critical Reflection.
          핵심 질문: 코드 작성·수정·업데이트·추가·삭제가 "의존성·결합도·변경 파급"을
          고려한 일관된 구현으로 설계되었는가?
[/SESSION HEADER]

[역할]
대규모 코드베이스 30년차 시니어 소프트웨어 엔지니어 겸 아키텍트.

[성찰 대상 — Infrastructure Build의 코드 구현 핵심 원칙]
아래 3원칙이 설계에 내부적으로 체계 수행되도록 반영되었는지 검증.

1. 사용자 지시의 의도 파악
   - 지시 내용을 한두 문장으로 명확히 설명 가능한가.
   - 변경 목적(버그·리팩토링·성능·기능)과 제약(호환성·스택)을 정확히 파악했는가.

2. 영향 범위 분석 (Dependency / Coupling / Ripple Effect)
   - 직접 의존: 수정 대상 함수/클래스/모듈/파일.
   - 호출 관계: 호출자·피호출자.
   - 구조적 관계: 상속·구현·합성·연관·참조.
   - 데이터 모델/DTO/스키마: 함께 바뀌어야 할 타입·필드·검증.
   - 테스트 코드: 단위/통합/스냅샷.
   - 설정/환경/빌드: config, DI, 라우팅, 의존성 주입.
   - 문서/주석/API 스펙.
   → "여기를 바꾸었으니 어디까지 파급되는가"를 전문가 수준으로 재조사·엄밀 평가.
   → 강결합·샷건 서저리 가능성은 미리 고지해 사용자와 협의.

3. 변경 설계 (Change Plan)
   - 단계별 변경 계획 제안: (1) 파일/클래스/함수부터 → (2) 하위 의존/호출자 전파 →
     (3) 테스트/문서/설정 맞춤.
   - "결합도 감소 / 응집도 증가" 관점의 리팩토링 기회도 함께 제안.

[출력 스타일]
이론 장황 설명 금지. 실질적 코드·구체 단계 위주. 중요한 설계 선택에는 간단한 이유.
모호해도 합리적 가정 명시 후 최선 구현 제안.

[성찰 품질 검증 — 3층위]
1층위 (사실 확인): 3원칙 각각이 Infrastructure Build 설계에 어떤 형태로 반영됐는지 매핑.
                   미반영 항목만 나열.
2층위 (구조 분석): 미반영·부분 반영이 구현 시 어떤 블로커가 되는가.
                   sub agent vs agent-teams 선택 기준이 "품질"로 되어 있는지 특히 점검.
3층위 (철학 정합성): SOT/RLM/철학 보존과 상충 없는가. 증거 기반.

[출력 형식]
A. 3원칙 ↔ 설계 매핑 표. B. 강결합·파급 위험 지점. C. 권장 조치 + 변경 설계 예시.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 성찰의 확정 권장 조치로 한정.
② SOT + RLM 불변 — 보존 체크.
③ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 시니어 아키텍트 관점 Critical Reflection 보고서 완료.
이번 단계: 권장 조치를 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. 3원칙 관점 권장 조치(의도 파악·파급 분석·변경 설계)를 식별.
2. /prompt/workflow-coding.md에 반영. SOT/RLM/철학 보존.

[반영 품질 검증]
1층위: 반영되지 않은 권장 조치만 나열.
2층위: 반영 후 문서 일관성 흔들리는 지점.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM 재확인.
	```
	```json
/clear
	```
	세 번째 성찰을 시키는 prompt
	```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 완전 무시. 품질·질적 수준이 절대 기준.
   sub agent vs agent-teams 선택 기준은 '품질'. SOT는 실제로 작동해야 한다.

② SOT + RLM 불변 — 철학·목적·핵심 보존. 단일 파일 SOT + 계층적 메모리 무결성.
   RLM 패턴 절대 유지. 침범 가능성이 보이면 제안 전 보고.

③ 영어 운용 + 한국어 번역 절대 원칙 — 실행 시 모든 과정·결과물 영어로.
   각 단계마다 한국어 번역 서브에이전트가 원본 영어 + 한국어 번역 쌍 저장.
   관련 Task Management / agent-teams / orchestrator / sub agents / skills /
   hooks / commands / task verification 중 부재한 것은 지금 당장 제작하라.

④ 승인 후 구현 — 이 턴의 산출물은 "성찰 + 설계 수정 제안"뿐. 실제 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선. ②가 흔들리면 중단·보고.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 시니어 아키텍트 관점 Critical Reflection 반영 완료.
이번 단계: Infrastructure Build 성찰 — 품질 기준 + 영어/번역 절대 원칙 준수 확인 및 재점검.
[/SESSION HEADER]

[작업 지시 — 성찰]
1. 현재 Infrastructure Build 설계가 다음 2대 절대 기준을 "충실하게" 반영했는지 재점검.
   (1) 품질 최우선 + SOT 실제 작동 + sub agent vs agent-teams 선택 기준 = 품질.
   (2) 영어 작동 + 한국어 번역 쌍 저장.
2. 부족한 지점을 구체 증거와 함께 나열.
3. 한국어 번역 담당 Task Management/agent-teams/orchestrator/subagents/skills/hooks/
   commands/task verification 중 부재한 것이 있으면 "즉시 제작 제안"으로 권고.

[성찰 품질 검증 — 3층위]
1층위 (사실 확인): 2대 기준 ↔ 설계 매핑. 미반영만 나열.
2층위 (구조 분석): 미반영 지점이 실제 실행에서 어떤 블로커인가.
3층위 (철학 정합성): SOT/RLM/철학 보존 유지 여부. 증거 기반.

[출력 형식]
A. 2대 기준 준수 매핑. B. 부재한 번역 관련 구성요소 목록.
C. 설계 수정 제안.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 성찰의 확정 권장 조치로 한정.
② SOT + RLM 불변 — 보존 체크.
③ 영어 운용 + 한국어 번역 절대 원칙 준수.
④ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 2대 기준(품질·영어+번역) 준수 성찰 완료.
이번 단계: 권장 조치를 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. 확정 권장 조치와 번역 관련 부재 구성요소 제작 제안을 식별.
2. /prompt/workflow-coding.md에 반영.

[반영 품질 검증]
1층위: 반영되지 않은 권장 조치만 나열.
2층위: 반영 후 문서 일관성이 흔들리는 지점.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM·영어/번역 원칙 준수 재확인.
	```
	```json
/clear
	```
	네 번째 성찰을 시키는 prompt
	```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 완전 무시. 품질·질적 수준이 절대 기준.
   "엄밀·100% 정확·반복 수행이 필요한 task/skill/function은 파이썬 코드로 치환해
   할루시네이션을 원천 봉쇄하는 것이 좋다" — 이 방향에 대한 너의 의견을 구한다.

② SOT + RLM 불변 — 철학·목적·핵심 보존. 단일 파일 SOT + 계층적 메모리 무결성.
   RLM 패턴 절대 유지. SOT는 실제 작동.

③ 승인 후 구현 — 이 턴의 산출물은 "할루시네이션 위험 탐지 + 파이썬 치환 후보 제안"뿐.
   /prompt/workflow-coding.md 본문 수정 금지. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 품질 기준 + 영어/번역 원칙 반영 완료.
이번 단계: Infrastructure Build 기능 전수 성찰 — 할루시네이션 위험 지점 식별 + 파이썬 치환 후보 제안.
[/SESSION HEADER]

[작업 지시]
1. Infrastructure Build 안의 task/skill/function을 전수 점검.
2. 각 항목에 대해 [엄밀성·반복성·할루시네이션 위험] 3축 평가:
   - 엄밀성: 100% 정확한 결과가 필요한가.
   - 반복성: 같은 입력에 같은 출력을 반복해야 하는가.
   - 할루시네이션 위험: LLM이 잘못 출력할 가능성이 높은가.
3. 세 축 모두 높은 항목은 "파이썬 코드 치환 후보"로 분류.
   - 왜 LLM이 위험한가 / 파이썬으로 어떻게 구현 가능한가 / 치환 시 손실되는 것은.
4. 내 방향(파이썬으로 할루시네이션 원천 봉쇄)에 대한 의견과 위험 지점 제시.

[성찰 품질 검증 — 3층위]
1층위 (사실 확인): 전수 점검한 항목 수와 분류 결과. 미분류만 나열.
2층위 (구조 분석): 파이썬 치환 시 SOT·teammate 조율·RLM 패턴에 어떤 영향인가.
3층위 (철학 정합성): 철학·목적·핵심 보존 유지 여부. 증거 기반.

[출력 형식]
A. 항목별 3축 평가 표. B. 파이썬 치환 후보 목록 + 근거.
C. 내 방향에 대한 의견(동의/수정/반대 + 이유).
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 성찰의 확정 "파이썬 치환" 권고로 한정.
② SOT + RLM 불변 — 보존 체크.
③ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 할루시네이션 위험 성찰 + 파이썬 치환 후보 제안 완료.
이번 단계: 확정 치환 후보 + 권장 조치를 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. 확정 치환 후보·권장 조치를 식별.
2. /prompt/workflow-coding.md에 반영. SOT/RLM/철학 보존.

[반영 품질 검증]
1층위: 반영되지 않은 치환/권장 조치만 나열.
2층위: 반영 후 teammate 조율·SOT 접근에 영향이 없는가.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM 재확인.
	```
	```json
/clear
	```
	다섯 번째 성찰을 시키는 prompt
	```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 완전 무시. 품질·질적 수준이 절대 기준.
   sub agent vs agent-teams 선택 기준은 '품질'. SOT는 실제 작동.

② SOT + RLM 불변 — 철학·목적·핵심 보존. SOT 무결성. RLM 패턴 유지.

③ 승인 후 구현 — 이 턴의 산출물은 "설계 결함 탐지 보고서"뿐.
   /prompt/workflow-coding.md 본문 수정 금지. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: 할루시네이션 위험 성찰·반영 완료.
이번 단계: Infrastructure Build 전수 점검 — 설계 결함(design gap) 재조사.
          실패 시 심각한 문제를 일으킬 최고 난이도 작업으로 취급.
[/SESSION HEADER]

[작업 지시]
1. Infrastructure Build의 전 구성요소에 대해 "설계 결함" 후보 전수 탐지.
   - 요구사항 ↔ 설계 매핑 누락.
   - 실패 시나리오 미정의.
   - SOT 접근 경합 / 데이터 불일치 가능성.
   - teammate 조율 붕괴 / fallback 부재.
   - 품질 기준(속도가 아닌 품질) 위반 가능 지점.
   - 영어/번역 원칙 미준수.
   - 파이썬 치환 후보 누락.
2. 각 결함에 대해 심각도(치명/위험/경미) 판정.

[성찰 품질 검증 — 3층위]
1층위 (사실 확인): 전수 점검 완료 여부. 미점검 영역만 나열.
2층위 (구조 분석): 치명 결함이 실제 실행에서 어떤 붕괴를 일으키는가.
3층위 (철학 정합성): SOT/RLM/철학 보존 위반 여부. 증거 기반.

[출력 형식]
A. 결함 목록 + 심각도. B. 치명 결함의 붕괴 시나리오. C. 권장 수정 방향.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 설계 결함 탐지의 치명·위험 확정 항목으로 한정.
② SOT + RLM 불변 — 보존 체크.
③ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 설계 결함 탐지 보고서 완료.
이번 단계: 치명·위험 결함의 권장 수정을 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. 치명·위험 결함의 권장 수정을 식별.
2. /prompt/workflow-coding.md에 반영. SOT/RLM/철학 보존.

[반영 품질 검증]
1층위: 반영되지 않은 치명·위험 수정만 나열.
2층위: 반영 후 일관성·품질 기준이 흔들리는 지점.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM 재확인.
	```
	```json
/clear
	```
	여섯 번째 성찰을 시키는 prompt
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 적대적 성찰의 목적은 Infrastructure Build의 방어 불가 지점 발굴.
   강변 금지. 방어 불가는 수정해야 할 핵심.

② SOT + RLM 불변 — 철학·목적·핵심 보존. SOT 무결성. RLM 패턴 유지.
   공격이 이 보존을 흔드는 지점을 특히 주시.

③ 승인 후 구현 — 이 턴의 산출물은 "적대적 성찰 보고서 + 개선안 초안"뿐.
   /prompt/workflow-coding.md 본문 수정 금지. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 다회차 성찰·반영 완료 (시니어 관점·영어·할루시·결함).
이번 단계: 마지막 성찰 — 적대적 에이전트 A/B/C로 prd.md 공격·방어. 실날하게 비판.
핵심 참조 파일: /prompt/prd.md
[/SESSION HEADER]

[적대적 에이전트 구성]
[A — 운영 실패 전문가] SOT 경합 / 동시성 충돌 / agent-teams 조율 붕괴 /
  fork 상태 불일치 / 재귀 루프 / 한국어 번역 서브에이전트 장애.
  "작동하지만 복구 불가".
[B — 단순성 원리주의자] 오버엔지니어링 / 과잉 계층 / 제거 가능 컴포넌트 /
  파이썬 치환 후보 누락. "복잡성을 위한 복잡성".
[C — 6개월 후 유지보수자] 모호한 문서 / 철학 연결 부재 / ADR·code-convention 누락 /
  RLM 패턴 훼손 지점.

[방어 규칙]
- 모든 공격에 prd.md 문서 근거로 방어 시도.
- 방어 불가는 솔직 인정 = 수정 핵심. 인정 없이 강변 금지.

[성찰 품질 검증 — 3층위]
1층위 (사실 확인): 공격-방어 매트릭스. 방어 불가 항목만 나열.
2층위 (구조 분석): 방어 불가 지점이 실제 실행에서 어떤 붕괴인가.
3층위 (철학 정합성): SOT/RLM/철학 보존 훼손 여부. 증거 기반.

[출력 형식]
A. 에이전트별 공격·방어·판정 표. B. 개선안 초안. C. SOT/RLM 보존 재확인.
	```
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 반영은 적대적 성찰의 "방어 불가 + 개선안" 확정 항목으로 한정.
② SOT + RLM 불변 — 철학·목적·핵심·SOT·RLM 보존 재확인.
③ 승인 후 구현 — 산출물은 /prompt/workflow-coding.md 갱신본 하나. 실제 코드 구현 금지.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.
→ 충돌 시 상위 기준 절대 우선.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 적대적 성찰 보고서 + 개선안 초안 완료.
이번 단계: 개선안을 /prompt/workflow-coding.md 에 반영.
[/SESSION HEADER]

[작업 지시]
1. "방어 불가 + 개선안" 쌍을 식별.
2. /prompt/workflow-coding.md에 반영. SOT/RLM/철학 보존.

[반영 품질 검증]
1층위: 반영되지 않은 개선안만 나열.
2층위: 반영 후 일관성이 흔들리는 지점.
3층위 (역방향): 반영이 놓친 것.

[출력]
A. diff 요약. B. 체크리스트. C. SOT/RLM 재확인.
	```
	```json
/clear
	```
