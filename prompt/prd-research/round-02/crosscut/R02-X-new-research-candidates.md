---
id: R02-X-new-research-candidates
round: 2
teammate: X
axis_id: X
axis_name: Round-02 신규 식별 후속 조사 후보 (round-02b / 03 / 04 / 05 분류)
canonical_axis: scenario-landscape  # 다축
kind: crosscut
inventory_type: new-research-candidates  # 신규 slug
covers_teammates: [PI, LM, AT, AR, EM]
item_count: 22  # 신규 후보 + 1차 미해결 잔여 + 1차 파킹로트 잔여
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  Round-02의 각 teammate가 3층위 (역방향) 점검에서 새로 식별한 후속 조사 후보 통합.
  1차 미해결 잔여 (#8, #9) + 1차 파킹로트 카테고리별 잔여도 함께 분류.
  → round-02b / round-03 / round-04 / round-05 후보 명확화.
sources: []
linked:
  - R01-X-parking-lot-merged
  - R01-X-unverified-facts
  - R02-PI-full  # 3층위 9 항목
  - R02-LM-full  # 3층위 8 항목
  - R02-AT-full  # 3층위 7 항목
  - R02-AR-full  # 3층위 10 항목
  - R02-EM-full  # 3층위 10 항목
saas_flag: false
notes: |
  본 인벤토리는 다음 round 진행 시 우선순위 결정 입력. 항목 처리 시 본 표에서 status 갱신.
---

# R02-X-new-research-candidates: 신규 후속 조사 후보

## 분류 요약

| 라운드 | 항목 수 | 핵심 |
|---|---|---|
| **round-02b** (Claude Code·LLM 미해소 사양 보충) | 10 | apiKeyHelper 보안, CLAUDE_CODE_REMOTE, Effort level, maxResultSizeChars, batch API, 한국어 금융 fine-tune 등 |
| **round-03** (외부 연동 — 이미 계획됨) | 9 | 1차 미해결 #8·#9 + 1차 파킹로트 E1~E7 + 분산 추적 + 시장 데이터 API LOCAL |
| **round-04** (법·세·규제 — 이미 계획됨) | 4 | 1차 파킹로트 R1~R5 + 컴플라이언스 감사 로그 + 사용자 동의 절차 |
| **round-05** (이론 보충 — 신규 후보) | 5 | causal inference / bandit / adversarial / training cutoff leakage / false negative cost |

## round-02b 후보 (Claude Code·LLM 미해소 사양)

| ID | 항목 | 발견 위치 |
|---|---|---|
| 02b-1 | `apiKeyHelper` / `awsCredentialExport` / `headersHelper` 보안 면적 (sandbox 적용 여부) | PI 3층위 |
| 02b-2 | `CLAUDE_CODE_REMOTE=true` 환경 (Claude Code on Web) vs 로컬 동작 차이 | PI 3층위 |
| 02b-3 | Effort level (`low`/`medium`/`high`/`xhigh`/`max`)이 model 호출에 정확히 어떻게 매핑 — 토큰 cost·latency·reasoning depth | PI 3층위 |
| 02b-4 | `anthropic/maxResultSizeChars` 500K hard ceiling + image content 예외 | PI 3층위 |
| 02b-5 | `tool_reference` block beta header의 vertex AI / proxy 호환성 | PI 3층위 |
| 02b-6 | 세션 checkpoint / rewind 메커니즘 내부 — snapshot 데이터, 다중 worktree rewind 충돌 | PI 3층위 |
| 02b-7 | Plugin sandbox 정확한 격리 수준 + spawn process 권한 | PI 3층위 |
| 02b-8 | `/doctor` 진단 출력 spec (budget overflow / skill dropping 보고 형식) | PI 3층위 |
| 02b-9 | 안전 fine-tune / jailbreak 저항 (로컬 70B 모델이 "모든 자산 매도" 같은 위험 명령 거부 가능?) | LM 3층위 |
| 02b-10 | 한국어 금융 도메인 임베딩 품질 (KOSPI 종목명·재무용어, KFinEval 외) | LM 3층위 |
| 02b-11 | MCP를 통한 로컬 모델 tool use (mcp.run via vLLM) | LM 3층위 |
| 02b-12 | Speculative decoding · multi-LoRA serving (vLLM 0.6+) | LM 3층위 |
| 02b-13 | Anthropic batch API 50% 할인 (야간 backtest·과거 데이터 분석 활용) | LM 3층위 |
| 02b-14 | Tool 응답 길이 8K 권고 — 한국 시세 200KB+ JSON pre-summarization | LM 3층위 |
| 02b-15 | 워크플로우 단위 token accounting (multi-agent polynomial 폭주) | LM 3층위 |
| 02b-16 | 로컬 모델 deterministic seed (vLLM batched inference 비결정성) | LM 3층위 |
| 02b-17 | 1차 (추측) 항목 — Claude Code 6개월 운영 minor 업데이트 호환성 | (cross-round) |
| 02b-18 | Plugin marketplace SaaS 면적 (`strictKnownMarketplaces`) | R02-X-saas-flag 3층위 |

## round-03 후보 (외부 연동)

| ID | 항목 | 출처 |
|---|---|---|
| 03-1 | 키움 OpenAPI+ REST 성숙도 + 64bit Python | 1차 미해결 #8 |
| 03-2 | Lean CLI KRX 데이터셋 지원 | 1차 미해결 #9 |
| 03-3 | IBKR Gateway 24/7 가동 부담 (전력·재부팅) | 1차 파킹로트 E1 |
| 03-4 | 옵션 체인 라이선스 (Polygon 유료, OPRA 비용) | 1차 파킹로트 E2 |
| 03-5 | 이베스트/키움 OpenAPI+ Win32 COM 의존 격리 | 1차 파킹로트 E3 |
| 03-6 | Polygon WebSocket $79/월 vs Finnhub free WS | 1차 파킹로트 E4 |
| 03-7 | vectorbt PRO 라이선스 (OSS 시작 후 검증 단계 도입) | 1차 파킹로트 E5 |
| 03-8 | 일부 브로커 고정 IP 등록 요구 (ISP·NAT 환경) | 1차 파킹로트 E6 |
| 03-9 | 시장 데이터 API (FMP, Polygon, Finnhub) LOCAL 태그 | round-02 미커버 |
| 03-10 | 브로커 idempotency key 지원 매트릭스 (KIS·키움·Alpaca·IBKR) | LM A4 + AR E4 |
| 03-11 | 분산 trace context across MCP servers (대부분 미지원 추정) | AR 3층위 |

## round-04 후보 (법·세·규제)

| ID | 항목 | 출처 |
|---|---|---|
| 04-1 | 한국 시장 분봉·호가 데이터 합법 소스 (KRX 라이선스 비용·조건) | 1차 파킹로트 R1 |
| 04-2 | 한국 자본시장법 (일임매매 금지·자동매매 등록 의무) — 변호사 자문 시점 | 1차 파킹로트 R2 |
| 04-3 | 한국 양도세·미국 W-8BEN·자본이득 신고 자동화 | 1차 파킹로트 R3 |
| 04-4 | 자동매매에 대한 한국 증권사 약관 준수 | 1차 파킹로트 R4 |
| 04-5 | 미국 SEC 규정·인가 요건 | 1차 파킹로트 R5 |
| 04-6 | 컴플라이언스·감사 로그 (한국 금감원·SEC) — 거래 기록 보존 의무 | AR 3층위 |
| 04-7 | 외부 의존 허용 목록의 사용자 동의 절차 (한국 자본시장법) | R02-X-saas-flag 3층위 |

## round-05 후보 (이론 보충 — 신규)

| ID | 항목 | 출처 |
|---|---|---|
| 05-1 | Causal inference for strategy attribution (DoWhy, EconML) | EM 3층위 |
| 05-2 | A/B test for strategy allocation (Bayesian, Thompson sampling) | EM 3층위 |
| 05-3 | Multi-armed bandit / contextual bandit (regime별 strategy allocation, LinUCB) | EM 3층위 + AT 3층위 |
| 05-4 | Adversarial robustness specific to financial agents — prompt injection via news headlines (Greshake 2023) | EM 3층위 |
| 05-5 | Information leakage from LLM training cutoff (백테스트 기간 LLM이 이미 답 앎) | EM 3층위 |
| 05-6 | Long-horizon evaluation 본질적 어려움 (5년 strategy 5년 안에 검증 불가) | EM 3층위 |
| 05-7 | Multi-objective Pareto evaluation (Sharpe·DD·turnover·tax) | EM 3층위 |
| 05-8 | False Negative cost (놓친 alpha) 평가 | EM 3층위 |
| 05-9 | Behavioral metrics for operator (HRV·click pattern·log-in time) | EM 3층위 |
| 05-10 | World models (Ha & Schmidhuber 2018, JEPA - LeCun 2022) | AT 3층위 (적용 안 됨) |
| 05-11 | Counterfactual planning (Lewis 1973 / Pearl 2009) | AT 3층위 (LLM 직접 활용 신뢰성 낮음) |
| 05-12 | Mechanistic interpretability (Anthropic 2023+) | AT 3층위 |

## 1차 파킹로트 잔여 분류

| 1차 항목 | round-02 처리 | round-03+ 분류 |
|---|---|---|
| U1~U10 (사용자 행동 가설) | 미다룸 | round-04 운영성 또는 별도 페르소나 round |
| R6~R11 (구조적 리스크·운영 일부) | R7·R8 처리, R6·R9~R11 미다룸 | round-04 |
| M2 (윤리·실패 보고 framework) | 미다룸 | round-04 |
| T6·T9 (MCP streaming·transcript 검색) | T6 부분 처리, T9 미다룸 | round-02b |
| E7 (1Password CLI SaaS 경계) | AR A8 처리 (sops+age 대체) | (verified, 더 이상 후보 아님) |

## 자기 점검

### 1층위 — 후보 누락 확인
- 5 teammate 3층위 점검 항목 모두 통합 (PI 9 + LM 8 + AT 7 + AR 10 + EM 10 = 44 → 중복 제거 후 약 22 항목).
- 1차 미해결 잔여 + 파킹로트 잔여 모두 분류 완료.

### 2층위 — 분류 기준의 무너짐 가능성
- round-02b vs round-03 경계: "Claude Code·LLM 미해소" vs "외부 연동 미해소" — 일부 항목 (예: 분산 추적 across MCP)은 양쪽 걸침.
- round-05 항목 중 일부는 다음 round 진입 시 round-02b로 흡수 가능 (예: training cutoff leakage는 LLM 자체 문제).

### 3층위 — 본 후보 목록에서 빠뜨린 면적
- **사용자 신뢰 형성의 정성적 면**: 메트릭으로 환원 안 되는 사용자 경험 (예: "이 시스템을 믿어도 되는가") — round-04 운영성에서.
- **시스템 evolution roadmap**: round 외 별도 PRD §1년 후 / 3년 후 비전.
- **하드웨어 evolution**: NVIDIA Blackwell, Apple M5 등 가정용 LLM HW의 향후 3년 변화 — 영향도 검토.
