---
id: R01-SS-A2-maintenance
round: 1
teammate: SS
axis_id: A2
axis_name: 유지보수 부담 (Claude Code 업데이트·비대화·디버깅·전략 갱신)
canonical_axis: maintenance
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§1.2", "§2.2", "§1.6"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  Claude Code 자체 업데이트로 깨질 지점, 시간 경과 비대화 속도, 디버깅 난이도,
  전략·프롬프트 갱신 빈도, Branch A vs B 6개월 후 운영 부담 예측.
sources: []
linked:
  - R01-SS-full
  - R01-WA-A4-claudemd-hierarchy
  - R01-WA-A7-cc-limits
choices_count: 5  # 깨질 지점 5
tradeoffs:
  - "Claude Code 종속 vs 외부 도구 의존성"
  - "단일 프로세스 디버깅 vs 분산 시스템 trace"
  - "CLAUDE.md 풍부함 vs 토큰 비용·로드 지연"
saas_flag: false
notes: |
  Branch A는 천천히 마모(boiling frog). Branch B는 셋업 중도 포기 위험. 6개월 시점이
  자기점검 신뢰 메트릭 trigger.
---

# 유지보수 부담 (SS × A2)

## Claude Code 자체 업데이트로 깨질 지점 5개

1. **Skill API 스펙**: SKILL.md 프론트매터 필드(allowed-tools, model, description), 자동 로딩 규칙 변경 → 대다수 skill 동시 영향
2. **Hook 스펙**: PreToolUse/PostToolUse/Stop/SessionStart/UserPromptSubmit JSON 스키마 비호환 변경 → 알림·로깅·서킷브레이커 일제히 죽음
3. **MCP 프로토콜**: stdio/SSE 전송 변경, tool schema 표현 변경
4. **Sub-agent 호출 인터페이스**: 디렉토리·트리거 방식 변경
5. **Sandbox/권한 모델**: 자동 승인 규칙 변경 시 자율 실행 전체 멈춤

## 시간 경과 비대화 속도

- **CLAUDE.md**: 3~6개월 후 10k~30k 토큰 도달 추측. 매 호출 만성 비용 증가.
- **Skill 디렉토리**: 50개 초과 시 자동 색인·검색 부담. 본 환경 이미 100여 개 skill.
- **결정 로그·thesis 파일 누적**: 단일 디렉토리에 쌓이면 ls·glob 비용 증가.

## 디버깅 난이도

Hook + Sub-agent + Skill + MCP 4중 조합 실패 시 책임 추적 비용 큼:

> "왜 매수 알림이 안 갔는가?" = Hook 미발화? Sub-agent 응답 누락? skill 권한 거부? MCP 서버 죽음? 텔레그램 봇 토큰 만료?

- Branch A: 모든 단계 동일 로컬 프로세스 → 로그 일원화 쉬움. **trace_id 시간순 인과 추적이 미리 필요**.
- Branch B: 분산 디버깅 + Loki·OpenTelemetry 학습 곡선 큼. 그러나 trace_id 산업 표준 → 장기적으로 명료.

## 전략·프롬프트 갱신 빈도 (도메인 특성)

- 매크로 레짐 전환 (분기당 1~2회) → 프롬프트·규칙 재작성
- 미국 SEC·한국 금감원 공시 규정 변경 (연 1~2회)
- 본인 거래 패턴 변화 (스윙→데이트레이드) → 리팩터 (연 1~2회 대규모)

## 6개월 후 운영 부담 예측

### Branch A
- **첫 1개월**: 신선함·즐거움. 일일 30분~1시간 튜닝.
- **2~3개월**: skill·hook·sub-agent 20개+ → CLAUDE.md 비대화 시작. 토큰 한도 빈도 증가. 디버깅 비용 증가.
- **4~6개월**:
  - Claude Code minor 업데이트 1~2회 부분 호환성 깨짐 (추측)
  - 시장 레짐 변화 1~2회
  - 누적 thesis 50~100건 → 컨텍스트 관리 난이도
  - dead skill·dead hook이 10%+ 쌓임 (자기 검토 없을 시)

### Branch B
- **첫 1개월**: 셋업 비용 큼 (2~3주). Prefect/Grafana/DuckDB 학습.
- **2~3개월**: 안정화. 일일 운영 시간 15~30분으로 하락.
- **4~6개월**:
  - 외부 도구 마이너 업데이트 분기당 1회
  - 부분 교체·점진 마이그레이션 가능
  - 핵심 위험: 외부 도구 메인테이너가 사라지면 마이그레이션 비용 큼

### 비교
- Branch A: 천천히 마모 (boiling frog)
- Branch B: 셋업 중도 포기 위험

## 상쇄 정책 제안

- **CLAUDE.md 총 토큰 상한 8k** (분기별 다이어트)
- **Skill 자기 점검 주간 cron**: dead skill 감지·priority 충돌 진단
- **trace_id 표준** 첫 커밋부터 의무화 (SS §1.4 decision log 스키마)
- **Claude Code 업데이트 영향 self-check** (deferred tool 사양 변화 매주 확인)

## PRD 작성 시 결정 포인트

- CLAUDE.md 비대화 정책 — §12 비기능요구로 명시
- skill 폐기·통합 정책 — 분기별 maintenance round
- 디버깅을 위한 trace_id·log 스키마 표준 — §11
- 6개월 후 운영 부담 메트릭 — paper 90일 통과 직후 측정
