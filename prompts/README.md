# AI Agentic Workflow Automation System — 단계별 프롬프트 실행 가이드

이 폴더는 노션 페이지 **"AI Pipe coding — 위 영상에서 소개한 AI agentic workflow automation system 범용 제작 순서와 프롬프트"** 의 모든 단계별 프롬프트를 추출해 Cursor + Claude Code 환경에서 순차적으로 실행할 수 있도록 정리한 결과물입니다.

대상 시스템: **국내 / 미국 주식 AI 투자 시스템** (로컬 PC에서 자동으로 구동되는 AI agentic workflow automation system).

---

## 1. 전체 단계 흐름

```
01_PRD/           PRD.md 작성 (제품 요구사항)
   ├─ 01-1_research.md       1차 심층조사
   ├─ 01-2_reflect.md        조사 결과 성찰
   └─ 01-3_draft.md          PRD.md 초안 생성

02_workflow/      workflow.md 작성 (실행 순서·단계 설계)
   ├─ 02-1_brainstorm.md     아이디어 회의
   └─ 02-2_workflow.md       workflow.md 작성

03_workflow_coding/  workflow-coding.md 작성 + 실행 엔진 구현
   ├─ 03-0_rationale.md      이 방식이 더 좋은 이유 (참고)
   ├─ 03-1_infra_design.md   Infrastructure Build 제작 명령
   ├─ 03-2_infra_build.md    Infrastructure Build 구현 명령
   ├─ 03-3_infra_reflect.md  구현 결과 심층성찰
   ├─ 03-4_product_build.md  Product Build 구현 명령
   ├─ 03-5_product_reflect.md 구현 결과 심층성찰
   ├─ 03-6_workflow_start.md 워크플로우 시작 스텝 셋팅
   └─ 03-7_user_manual.md    사용자 메뉴얼 / 자식 시스템 md 문서 생성

04_deploy/        배포·연결·운영
   ├─ 04-1_github_upload.md  Github 업로드
   ├─ 04-2_telegram_cmux.md  텔레그램 멀티 워크플로우 (CMUX)
   ├─ 04-3_multi_workflow.md 워크플로우 2개 이상 분리 작동
   ├─ 04-4_clear_continue.md 강제 /clear 이후 연결 실행
   └─ 04-5_usage_check.md    클로드 코드 사용량 확인
```

---

## 2. Cursor + Claude Code에서 실행하는 방법

### 기본 절차
1. Cursor에서 이 폴더(`stock anlysis strategy`)를 작업 폴더로 연다.
2. Claude Code 패널을 연다.
3. `STATUS.md`를 보고 다음에 실행할 단계를 확인한다.
4. 해당 단계의 `.md` 파일을 열고, 안에 있는 코드 블록(```json 또는 ```javascript)을 **그대로 복사**해 Claude Code 입력창에 붙여 넣는다.
5. 응답이 오면 내용을 검토하고, 프롬프트 안의 `[ABSOLUTE ANCHOR] ③ 승인 후 산출` 조건에 따라 **승인 / 수정 / 거절** 중 하나를 명시적으로 회신한다.
6. 파일 안에 `/clear` 가 표시된 부분이 나오면, Claude Code 입력창에 `/clear` 를 입력해서 컨텍스트를 초기화한다.
7. 단계가 끝나면 `STATUS.md` 의 체크박스에 ✅ 표시.

### 더 빠르게 — Claude Code 슬래시 명령으로 등록 (선택)
프로젝트 루트의 `.claude/commands/` 폴더에 각 `.md` 파일을 복사하면 Cursor의 Claude Code에서 `/01-1_research`, `/01-2_reflect` 같은 슬래시 명령으로 호출할 수 있습니다. 한 번 셋팅해 두면 단계 이동 비용이 거의 없습니다.

---

## 3. 절대 잊지 말 것 (작성자 의도)

- **품질 절대 우선** — 속도·토큰·편의는 이유가 될 수 없다.
- **로컬 실행 불변** — SaaS·클라우드 호스팅·원격 실행 전제는 어떤 형태로도 금지. 흔들리는 선택지가 나오면 즉시 보고 후 중단.
- **승인 후 산출** — 사용자의 명시적 승인 없이는 어떤 최종 산출물(코드·문서·파일)도 만들지 말 것. 승인 요청 시 필수 4요소: 구현 의도 / 영향 파일 / 위험 지점 / 가정 사항.
- **SOT(Source of Truth) + RLM 보존** — 어떤 변경도 이 두 구조를 침범할 수 없다.
- **언어 정책** — 사고·작업·산출물은 영어, 사용자 대면 출력은 한국어 (토큰 효율 + 정확도 + 일관성).

---

## 4. 왜 한 번에 일괄 실행하지 않는가

각 단계 프롬프트에는 의도적으로 "사람의 검토·승인 게이트"가 박혀 있고, 단계 사이는 `/clear`로 컨텍스트가 끊깁니다. 일괄 실행하면 (a) 첫 단계에서 승인 게이트에 걸려 멈추거나 (b) 강제로 우회하면 작성자가 설계한 품질 보증 메커니즘(1·2·3층위 자기점검)이 무력화됩니다. 따라서 이 워크플로우는 **반자동(semi-automated)** 운영을 전제로 합니다.

---

## 5. 원본 출처

- 노션 페이지: [AI Pipe coding](https://www.notion.so/AI-Pipe-coding-8a374fea91218394b1ca8132f1670c72)
- 추출 시점: 2026-05-18
- 총 추출 블록: 18개
