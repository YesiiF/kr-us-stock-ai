---
id: R01-SE-A5-requirements-conflict
round: 1
teammate: SE
axis_id: A5
axis_name: 시나리오 공통·충돌 요구사항
canonical_axis: requirements
kind: digest
extracted_from: R01-SE-full
extracts_sections: ["§4 공통/충돌 요구사항"]
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  모든 시나리오가 공유하는 요구사항(7개) + 시나리오 간 충돌 요구사항(7개)의
  트레이드오프와 해소안.
sources: []
linked:
  - R01-SE-full
  - R01-WA-A3-sot-persistence
  - R01-SS-A6-anti-patterns
choices_count: 14  # 공통 7 + 충돌 7
tradeoffs:
  - "정확성 vs 단순성 (백테스트)"
  - "실시간성 vs PC on"
  - "통합 vs 시장별 최적"
  - "자유 라이선스 vs 유료"
  - "단독 vs 외부 의존"
saas_flag: false
notes: |
  공통 요구사항 7개는 PRD §3 시스템 경계의 하드 요구사항 후보. 충돌 7개는
  PRD §1·§3·§9 의사결정 포인트. "하이브리드" 해소안이 충돌 7개 중 마지막 행으로 등장.
---

# 시나리오 공통·충돌 요구사항 (SE × A5)

## 공통 요구사항 (모든 시나리오 공유)

| # | 요구사항 | PRD 어디에 |
|---|---|---|
| 1 | **로컬 SOT 1개** — thesis·포지션·주문·시장상태 단일 파일. SQLite 권장 | §5 데이터 모델 |
| 2 | **데이터 캐시 레이어** — 동일 데이터 중복 호출 금지. DuckDB+Parquet | §9 외부 인프라 / §5 |
| 3 | **결정론과 LLM의 분리** — 주문/사이징/엔트리 = 결정론, 해석/합성/게이트 = LLM | §3 시스템 경계 |
| 4 | **사용자 게이팅 강제** — 자동 발주 default off. anchor ① 품질 우선 | §6 안전 게이트 |
| 5 | **API 키 시크릿 관리** — 부모 `output_secret_filter.py`로 출력 검열. `.env` 분리 | §10 시크릿 |
| 6 | **재현 가능 백테스트** — 동일 seed·동일 데이터 스냅샷 → 동일 결과. Parquet 스냅샷 버전 관리 | §4 카드 4 / §5 |
| 7 | **Sub-agent 부담 격리** — 각 skill 출력은 표준 JSON 스키마. `skill-integration-tester` 활용 | §3 / §11 |

## 충돌 요구사항 (트레이드오프 발생)

| # | 충돌 | A 입장 | B 입장 | 해소안 |
|---|---|---|---|---|
| 1 | 백테스트 정확성 vs 시스템 단순성 | 단순성 → 자체 식 | 정확성 → vectorbt/backtrader | **B 채택** (도구는 외부 OK, anchor ② 정합) |
| 2 | 실시간성 vs 로컬 PC on | polling으로 타협 | WebSocket daemon | **B 채택** (별 프로세스 + Telegram) |
| 3 | 한국+미국 통합 vs 시장별 최적화 | IBKR 단일 SDK | Alpaca(US)+KIS(KR) 분리 | **단계**: Phase1 분리, Phase2 IBKR 검토 |
| 4 | LLM 자율성 vs 사용자 컨펌 | 가능한 자동화 | 모든 주문 컨펌 | **컨펌 default**. dry-run/paper만 자율 허용 |
| 5 | 자유 라이선스 vs 유료 도구 | OSS만 | FMP/Polygon/vectorbt PRO 유료 허용 | **MVP=OSS**, 검증 후 유료 단계 도입 |
| 6 | 부모 절대 기준 1(품질) vs 작업량 | 작업량 무시·품질 우선 | 동일 | **무충돌** — 부모 정책 채택 |
| 7 | Branch A 단독 완결 vs Branch B 외부 의존 | 깔끔함·이식성 | 품질·실용성 | **하이브리드**: 오케스트레이션은 Claude Code, 엔진·SDK는 외부 — anchor ②와 정합 |

## 해소안 #7 — 하이브리드 권고

> Claude Code = 오케스트레이션·해석·게이트
> 외부 도구 = 엔진(vectorbt)·데이터(yfinance/KIS/FMP)·실행(KIS/Alpaca)

이 권고는 4 teammate 모두에서 (다른 어휘로) 도출됨:
- WA: 단계별 적합 매트릭스 — "리서치·저널은 A 패턴, 주문·모니터링은 B 패턴"
- SE: 이 표 #7
- OA: M1~M3 (A 우선) → M4 B 어댑터
- SS: 거래 빈도·종목 수 임계점 분기

## PRD 작성 시 결정 포인트

- 공통 요구사항 7개를 PRD의 하드 요구사항(hard requirements)으로 §3 또는 §5에 명시
- 충돌 7개 중 #4(자율성), #1(백테스트), #3(통합)은 사용자 자가진단(R01-X-assumptions-needed) 답에 따라 분기 가능
- "하이브리드 권고"의 정확한 분리 라인을 PRD §3에 시각화 (component diagram)
- #6은 부모 프로젝트 절대 기준 1 그대로 인용 (변경 금지)
