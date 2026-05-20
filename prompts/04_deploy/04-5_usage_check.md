# 4-5 클로드 코드 사용량 확인 방법

> 원본 노션 제목: **클로드 코드 사용량 확인하는 방법**
>
> 출처: AI Pipe coding (Notion)
>
> 사용법: 이 파일 안의 prompt 블록을 Cursor의 Claude Code 입력창에 그대로 붙여넣고 실행하세요. 단계 사이의 `/clear` 명령은 Claude Code의 빌트인 컨텍스트 리셋 명령이므로 보이는 순간 그대로 입력하세요.

---

**Claude Code CLI** 자체적으로 사용량을 확인하는 명령어는 없지만, `ccusage`와 같은 서드파티 CLI 도구를 사용하거나 Anthropic 콘솔을 통해 사용량을 확인할 수 있다.
	**`ccusage`**** CLI 도구**
	`ccusage`는 로컬에 저장된 Claude Code 사용 기록 파일을 분석하여 사용량을 조회하는 CLI 도구다.
	- **설치 없이 즉시 실행하기**:
		```javascript
npx ccusage@latest
		```
	- **일별 사용량 확인**:
		```javascript
ccusage daily
		```
	- **실시간 모니터링**:
		```javascript
ccusage blocks --live
		```
	- **모델별 비용 분석**:(기본 명령어로도 사용량 통계를 볼 수 있습니다.)
		```javascript
ccusage
		```
		- **프로젝트별 필터링**:
			```javascript
ccusage -p <프로젝트_이름>
			```
	Claude Code 세션 내에서 `/cost` 명령어를 입력하면 현재 세션의 사용량을 확인할 수 있습니다.
	```javascript
/cost
	```
