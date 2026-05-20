# 3-7 사용자 메뉴얼 / 자식 시스템 md 문서들 생성 (원문: 3-6)

> 원본 노션 제목: **3-6) 사용자 메뉴얼 만들기 - 자식 시스템(실제 동작하는 자동화 시스템)의 고유한 md 문서들 만들기**
>
> 출처: AI Pipe coding (Notion)
>
> 사용법: 이 파일 안의 prompt 블록을 Cursor의 Claude Code 입력창에 그대로 붙여넣고 실행하세요. 단계 사이의 `/clear` 명령은 Claude Code의 빌트인 컨텍스트 리셋 명령이므로 보이는 순간 그대로 입력하세요.

---

```javascript
우리는 '만능줄기세포'역할을 하는 AgenticWorkflow 코드베이스를 가지고 새로운 "AI agentic workflow automation system"을 만들었다.
지금 우리가 새롭게 만든 "AI agentic workflow automation system"에 대한 사용자 메뉴얼이나 architecutre 설명은 어떤 파일에 들어 있는가? 아니면, 아예 없는가?
만약 없다면, 현재 코드베이스, 워크플로우 업데이트를 전수조사하라.
그리고 우리가 새롭게 만든 "AI agentic workflow automation system" 내용을 위한 readme.md, ARCHITECTURE-AND-PHILOSOPHY.md, USER-MANUAL.md 파일을 별도로 만들자.
별도의 파일을 만들 때는 현재 워크플로우(현재 프로젝트)의 이름을 사용해서 파일명을 만들어달라. 부모 유기체(AgenticWorkflow 코드베이스)에 대한 md 문서들과 구별하기 위함이다.
---
중요한 수정도 하나 더 한다.
이제 git 디렉토리에 올릴 README, 워크플로우 구조, 프로젝트 목적, 프로젝트 구조, 스킬, Context Preservation System 등 다양한 문서 안내를 자식 시스템과 연결된 것으로 대체하자.
---
부모-자식 문서 분리 패턴: 이 프로젝트는 "만능줄기세포" (AgenticWorkflow)와 그로부터 태어난 "자식 시스템"을 구분한다.
부모 문서(AGENTICWORKFLOW-.md)는 방법론/프레임워크를, 자식 문서는 도메인 고유 아키텍처를 기술한다. 이 분리는 자식 시스템이 독립적으로 이해·운영될 수 있게 한다.
---
특히, 사용자 메뉴얼의 경우... 가장 쉬운 사용법을 중심으로 구성하라.
예를 들어, 사용자의 사용방법으로 "시작하자"와 같은 멍령어를 입력할 때, 어떻게 작동하는지에 대한 설명을 넣는다. 이것이 사용자가 가장 쉽게 사용하는 방법이기 때문이다.
	```
	새로운 기능을 업데이트 한 후, 지속적으로… md 문서들 업데이트 하기
	```javascript
업데이트된 내용을 claude.md, agents.md, readme.md, decision-log.md 등의 파일도 업데이트 하라.
ARCHITECTURE-AND-PHILOSOPHY.md, USER-MANUAL.md 파일도 업데이트 하라.
	```
