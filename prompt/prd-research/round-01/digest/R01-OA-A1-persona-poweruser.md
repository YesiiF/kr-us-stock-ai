---
id: R01-OA-A1-persona-poweruser
round: 1
teammate: OA
axis_id: A1
axis_name: 페르소나 — 파워 유저 (PowerUser_Park)
canonical_axis: persona
kind: digest
extracted_from: R01-OA-full
extracts_sections: ["§1.1", "§1.2", "§1.4", "§1.5", "§1.6"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  Branch A 파워 유저 페르소나 카드, 현재 마찰 지점, 수용 가능 복잡도,
  핵심 구성 요소 Top 3 + Have-Nice Top 3.
sources: []
linked:
  - R01-OA-full
  - R01-OA-A2-persona-investor
  - R01-OA-A3-user-journey
choices_count: 3  # 핵심 구성 요소 Top 3
tradeoffs:
  - "투명한 복잡도 환영 vs 비표준 포맷/빌드 단계 거부"
  - "본인 디버깅 가능 vs 시간 ROI 한계"
saas_flag: false
notes: |
  핵심 구성 요소 Top 3 (SOT / 백테스트↔실거래 브리지 / 인간 승인 게이트)가
  OA가 도출한 가장 중요한 결과. PRD §3·§5·§6에 직접 연결.
---

# 페르소나 — 파워 유저 PowerUser_Park (OA × A1)

## 페르소나 카드

| 항목 | 값 |
|---|---|
| 나이/직군 | 30대 후반, 백엔드/데이터 엔지니어 또는 퀀트 리서처 |
| OS | Windows 11 (WSL2 가능) 또는 macOS |
| 코딩 능력 | Python 중상급(pandas, asyncio). Git/CLI 익숙. YAML 편집 능숙 |
| 투자 경력 | 7–10년. 한국 직접 매매 + 미국 ETF/개별주 |
| LLM 경험 | Claude Code/Cursor 일상 사용. MCP 서버 직접 구성 경험 |
| 자동화 경험 | cron / Task Scheduler / GitHub Actions. Postgres/SQLite 본인 PC |
| 현재 수동 작업 | 매일 1–2시간: 스캐닝·뉴스·모니터링·HTS 수동 클릭·엑셀 기록 |
| 핵심 페인 포인트 | 정보 분산, 결정 근거 흩어짐, 백테스트↔실거래 갭 |

## 현재 마찰 지점 (단계별)

| 단계 | 시간 누수 | 실수 위험 |
|---|---|---|
| 데이터 수집 | 20–40분/일 | 날짜·통화·기준 불일치 |
| 모니터링 | 30분/일 | 공시 누락, 알람 노이즈 |
| 신호 검증 | 1–3시간 비정기 | look-ahead, survivorship |
| 주문 | 5–15분/거래 | 손가락 실수, 중복 주문 |
| 기록 | 10–20분/거래 | 미체결·부분체결 누락, 세금 오차 |

## 수용 가능한 복잡도

| 항목 | 수용도 |
|---|---|
| CLAUDE.md 직접 편집 | ✅ 환영 (자기 스타일로 재작성) |
| Hook 작성 | ✅ 수용 (PreToolUse/PostToolUse 직접) |
| `.env` + 시크릿 관리 | ✅ 수용 (1Password CLI도 환영) |
| MCP 서버 구성/디버깅 | ✅ 수용 (stdio 로그 직접) |
| YAML strategy 정의 | ✅ 환영 |
| SQLite/Parquet 스키마 수정 | ⚠️ 부분 (마이그레이션 스크립트 제공 시 OK) |
| C++/Rust 핫스팟 | ❌ 거부 |

→ **"투명한 복잡도"를 환영**. 비표준 포맷·빌드 단계는 거부.

## 핵심 구성 요소 Top 3 (없으면 시스템 가치 절반 이하)

### T1. 단일 진실 원천(SOT) — 거래·신호·포지션 통합 저장소
- **형태**: 로컬 SQLite 또는 DuckDB + Parquet 아카이브. 스키마 YAML/SQL 버전 관리.
- **근거**: "정보가 흩어져 있다"가 가장 큰 고통. SOT 없으면 모든 분석이 일회성 → 엑셀 회귀.
- **없으면**: 본인이 Postgres + dbt를 깐다. 본 시스템은 "비싼 챗봇"으로 격하.

### T2. 재현 가능한 백테스트 ↔ 실거래 브리지
- **형태**: 신호 생성기를 단일 함수로 정의 — 백테스트·라이브 양쪽이 같은 코드 호출. "as-of-time" 데이터 액세스 강제.
- **근거**: "백테스트는 좋은데 실거래에서 안 먹힌다"의 갭. 갭의 60~80%는 look-ahead·survivorship·체결가 오류 (확인 필요).
- **없으면**: backtrader/vectorbt/zipline-reloaded로 이탈. 본 시스템은 결정의 80%가 일어나는 핵심을 잃음.

### T3. 인간 승인 게이트가 명시된 주문 실행 어댑터
- **형태**: 통일 인터페이스 (KR·US 브로커) + 송신 직전 "dry-run → 사용자 확인 → 실송신" 3단 게이트.
- **근거**: 파워 유저조차 "전부 자동"을 원하지 않음. "결정은 내가, 실수만 줄여달라"가 본심 (추측).
- **없으면**: 주문 단계 수동 회귀 → 시스템 ROI 절반.

## 있으면 좋지만 없어도 되는 것 Top 3 (후순위 가능)

- **N1. Sub-agent 마켓플레이스**: 본인이 만든다. v1은 기본 sub-agent 3–5개로 충분.
- **N2. 시각화 대시보드 (웹 UI)**: 터미널 + matplotlib/plotly 충분. Month 3+ 추가.
- **N3. 멀티 LLM provider 추상화**: 메인 추론은 Claude 고정. 임베딩 정도만 다른 provider.

## PRD 작성 시 결정 포인트

- 본 페르소나 가정으로 시스템 자체를 제작 가능하다는 근거 → "사용자(본인)이 페르소나 A에 가깝다"는 자가진단 (R01-X-assumptions-needed #9) 확정 후 진입
- T1/T2/T3가 PRD §3 시스템 경계의 "non-negotiable" 후보
- "투명한 복잡도" 원칙 — 개발자 모드 디폴트 ON (Branch A에서)
