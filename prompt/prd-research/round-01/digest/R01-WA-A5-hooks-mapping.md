---
id: R01-WA-A5-hooks-mapping
round: 1
teammate: WA
axis_id: A5
axis_name: Hook 이벤트 → 주식 워크플로우 매핑
canonical_axis: hooks-mapping
kind: digest
extracted_from: R01-WA-full
extracts_sections: ["Branch A §1-A.5", "Branch B §2-B.5"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  SessionStart/PreToolUse/PostToolUse/Stop/SessionEnd/PreCompact/UserPromptSubmit
  각 이벤트의 주식 도메인 매핑. 시장 개장 전 컨텍스트 로드 흐름 예시.
sources: []
linked:
  - R01-WA-full
  - R01-WA-A2-branching-recovery
  - R01-OA-A5-safety-gates
  - R01-SS-A4-observability
choices_count: 7  # Hook 이벤트 7종
tradeoffs:
  - "안전성(Hook 다수) vs 토큰·지연 비용"
  - "결정성(Hook exit 2 차단) vs 표현력 빈약"
  - "감사성(PreCompact 보존) vs 추출 규칙 복잡도"
saas_flag: false
notes: |
  PreCompact가 금융 도메인에서 "가장 가치 있는 Hook" — 의사결정 이력 보존이 사후 감사·과세 보고에 필수.
---

# Hook 이벤트 → 주식 워크플로우 매핑 (WA × A5)

## 이벤트별 사용처

### SessionStart
- 시장 상태(개장/폐장/휴장) 조회·주입
- 미체결 주문·미결제 포지션 SOT 로드
- 전일 PnL·당일 리스크 예산 계산
- 한국 휴장일 캘린더·미국 ETF 휴장일 캘린더 검증

### PreToolUse (가장 중요한 게이트)
- `Bash` 도구로 주문 스크립트 호출 직전: 포지션 한도·일일 회전율·시장 시간 검증 → 위반 시 **exit 2로 차단**
- `Write` 도구로 SOT 수정 직전: 스키마 검증 (YAML lint)
- 시크릿 필터: 외부 API 키가 LLM에 노출되는 경로 차단

### PostToolUse
- 주문 응답 파싱·SOT의 holdings 갱신
- 스크리닝 결과 캐시(`cache/screen/YYYYMMDD.parquet`) 적재
- TDD Guard 스타일: 테스트 통과 후만 다음 단계 진행

### Stop / SessionEnd
- 저널 자동 작성·텔레그램 요약 발송
- SOT git commit
- 미체결 주문 알람

### PreCompact (금융 도메인 핵심)
- 압축 전 핵심 의사결정(매수 사유·매도 사유)을 별도 영구 파일로 추출
- 압축 후에도 보존
- **"주식 도메인에서 가장 가치 있는 Hook"** — 사후 검증·과세 보고에 필수

### UserPromptSubmit (확인 필요)
- 사용자가 자연어로 종목 코드 언급 시 자동 시세 첨부

## Branch B에서 추가되는 Hook 매핑

- **PreToolUse**: MCP 도구 호출 직전 인증 토큰 만료 검사 → 만료 시 자동 갱신 또는 차단
- **PostToolUse**: 외부 API 응답을 캐시(`cache/api/YYYYMMDD/`)에 적재
- **SessionStart**: MCP 서버 헬스체크. 죽어 있으면 재시작 또는 사용자 알림
- **시크릿 필터**: 외부 API 키가 로그·SOT·LLM 입력에 노출되는 경로 차단

## 시장 개장 직전 예시 흐름

```
08:50 KST: 외부 스케줄러가 `claude -p "/morning-brief-kr"` 호출
  ↓
SessionStart Hook 실행
  → 어제 종가·야간 미국 시장·외환·FOMC 일정·보유 종목 뉴스를 SOT에 주입
  ↓
슬래시 커맨드 본체 (LLM 분석)
  ↓
Stop Hook
  → 결과를 `journal/YYYYMMDD_morning.md`에 commit
  → 텔레그램 요약 발송
```

## 트레이드오프

- Hook이 많아질수록 토큰·지연 증가
- Hook 자체 실패가 워크플로우 차단 가능 → **Hook은 짧고 결정적이어야 함** (WA §5 2층위 #2: Hook 결합도 위험)

## PRD 작성 시 결정 포인트

- 각 Hook 이벤트의 사용 정책 표 (어떤 Hook을 어디에 등록하고 무엇을 검증하는가)
- PreToolUse 게이트의 정확한 조건 (포지션·리스크·시간)
- PreCompact 의사결정 보존의 추출 규칙·중복 제거 로직 (Branch A Top 5 #5, 복잡도 높음)
- Hook timeout·exit code 정확한 의미 (unverified-facts #5)
- UserPromptSubmit 지원 여부 (unverified-facts #6)
