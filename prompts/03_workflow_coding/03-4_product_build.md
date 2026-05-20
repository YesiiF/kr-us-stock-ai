# 3-4 Product Build 구현 명령

> 원본 노션 제목: **3-4) Product Build (제품 구현) **구현** 명령 - Product Build: /resume 명령으로 실행 엔진이 state.yaml에서 현재 Step을 읽고, step-registry.yaml에서 에이전트·검증·출력 경로를 조회하여, workflow.md에 정의된 Step을 하나씩 실행하며 최종 제품 코드를 생산한다.**
>
> 출처: AI Pipe coding (Notion)
>
> 사용법: 이 파일 안의 prompt 블록을 Cursor의 Claude Code 입력창에 그대로 붙여넣고 실행하세요. 단계 사이의 `/clear` 명령은 Claude Code의 빌트인 컨텍스트 리셋 명령이므로 보이는 순간 그대로 입력하세요.

---

```javascript
[ABSOLUTE ANCHOR]
① 품질 절대우선 — Product Build는 최종 제품 코드 생산 단계.
   실행 엔진이 state.yaml·step-registry.yaml·workflow.md 를 실제로 읽고 작동해야 한다.
   모호성은 실패.

② SOT + RLM 불변 — 철학·목적·핵심 보존. SOT 무결성. RLM 패턴 유지.
   state.yaml·step-registry.yaml은 SOT 계층에 속하며 훼손 금지.

③ 승인 후 구현 — 이 턴은 "Product Build 시작" 단계.
   /resume 명령 → state.yaml 에서 현재 Step 읽기 → step-registry.yaml 에서
   에이전트·검증·출력 경로 조회 → workflow.md Step 하나씩 실행.
   각 Step 완료마다 중간 상태를 보고하고, 중대한 분기에서 승인 요청.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선. ②가 흔들리면 ①③ 중단·보고.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Infrastructure Build 구현·테스트 완료.
이번 단계: Product Build 시작.
          실행 엔진이 state.yaml / step-registry.yaml / workflow.md 를 읽어
          Step을 순차 실행하며 최종 제품 코드 생산.
핵심 참조 파일: state.yaml, step-registry.yaml, workflow.md
[/SESSION HEADER]

[작업 지시]
1. /resume 명령으로 실행 엔진 기동.
2. state.yaml 에서 현재 Step 읽기.
3. step-registry.yaml 에서 해당 Step의 에이전트·검증·출력 경로 조회.
4. workflow.md 에 정의된 Step을 하나씩 실행.
5. 각 Step 완료마다 상태·산출물·검증 결과 보고.
6. 중대한 분기·미결정 사항 발생 시 사용자 결정 대기.
7. 각 Step에서 SOT·RLM·철학 보존 자기 점검.

[품질 검증 — Step 단위]
1층위 (사실 확인): Step 정의 ↔ 실제 실행 산출물 매핑.
2층위 (구조 분석): Step 전이 시 SOT·state.yaml 정합성 유지 여부.
3층위 (철학 정합성): 최종 제품이 제1 목적·철학을 충족하는가.

[출력 형식]
A. 현재 Step / 실행 결과 / 검증 상태.
B. state.yaml·step-registry.yaml 변화.
C. 다음 Step으로 넘어가기 전 승인 필요 지점.
	```
	```javascript
승인한다.
	```
	참고)구현 방향에 대한 질문을 할 경우, 대답하는 프롬프트
	```json
[ABSOLUTE ANCHOR]
① 품질 절대우선 — 속도·토큰 무시. 품질·질적 수준 절대 기준.

② SOT + RLM 불변 — "기존 workflow 철학·목적·핵심 완벽 보존" +
   "단일 파일 SOT + 계층적 메모리 아래 다수 에이전트 동시 작동 시 데이터 불일치 없음" +
   RLM 패턴 절대 유지. 이 기준을 침범하는 선택지는 애초에 제안하지 말 것.

③ 승인 후 구현 — 이 턴의 산출물은 "선택지 제안"뿐.
   실제 코드·문서 수정 금지. 기능 개선 목적이지 새 워크플로우 제작 아님.
   승인 요청 시: 구현 의도(1문장) + 영향 파일 + 위험 지점 + 가정 사항.

→ 충돌 시 상위 기준 절대 우선. ②가 흔들리면 중단·보고.
[/ABSOLUTE ANCHOR]

[SESSION HEADER]
이전 단계: Product Build 진행 중 선택 기로 도달.
이번 단계: 선택지 제안 — 철학·목적·핵심·SOT·RLM을 지키면서 기능 개선하는 후보.
[/SESSION HEADER]

[작업 지시]
1. 현재 고민 지점의 선택지를 2~3개 제안.
2. 각 선택지에 대해:
   - SOT/RLM/철학 보존 영향 (침범 없음이 필수).
   - 기능 개선 효과.
   - 품질 기준 적합성.
   - 배제한 대안의 이유.
3. 철학·목적·핵심을 붕괴시키는 선택지는 아예 제안하지 말 것.

[품질 검증]
1층위: 고민 지점 ↔ 선택지 매핑.
2층위: 선택지 간 상충.
3층위 (역방향): 놓친 축.

[출력]
A. 선택지 비교 표. B. SOT/RLM 보존 체크. C. 결정 지원 정보. D. 승인 필요 지점.
	```
