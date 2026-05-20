---
id: R01-X-parking-lot-merged
round: 1
teammate: X
axis_id: X
axis_name: 4 teammate 파킹 로트 통합 (round-02 cross-update 반영)
canonical_axis: scenario-landscape  # 다축
kind: crosscut
inventory_type: parking-lot
covers_teammates: [WA, SE, OA, SS]
item_count: 14  # 2026-05-17 round-02 cross-update: 27 → 14 (13건 처리, 14건 잔여 — 외부연동 7 + 사용자행동 5 + 법규 2)
created_at: 2026-05-17
last_updated_at: 2026-05-17
last_updated_by: round-02 cross-update
status: final
confidence: high
source_question: |
  4 teammate가 자기 보고서에서 "범위 밖이지만 후속 조사 가치 있음"이라 표시한 항목 통합.
  카테고리(기술 검증·외부 연동·사용자 행동·구조적 리스크·법규)별로 묶음.
sources: []
linked:
  - R01-X-unverified-facts
  - R01-X-assumptions-needed
  - R02-X-new-research-candidates  # round-02 처리 + 신규 후보 통합
saas_flag: false
notes: |
  본 표는 다음 round의 조사 대상 후보. 동일 항목이 R01-X-unverified-facts 또는
  R01-X-assumptions-needed와 중복 가능 — 카테고리만 다름. 신규 round에서 다룬 항목은
  본 표에서 제거 + frontmatter item_count 갱신.

  2026-05-17 round-02 cross-update:
  - 기술 검증 (T1·T2·T3·T4·T5·T7·T8): 7건 verified — round-02에서 처리.
  - 기술 검증 (T6·T9): 2건 잔여 → round-02b 후보.
  - 외부 연동 (E1~E7): 7건 잔여 → round-03 후보.
  - 사용자 행동 (U1~U10): 10건 잔여 → round-04 또는 별도 페르소나 round.
  - 구조적 리스크 R6·R9~R11: 4건 잔여 → round-04. R7·R8: verified.
  - 법규 (R1~R5): 5건 잔여 → round-04.
  - 메타 M1·M3·M4·M5: 4건 verified (round-02 처리). M2: 1건 잔여 → round-04.
  - 처리 = 13건, 잔여 = 14건 (외부연동 7 + 사용자 5 + 구조적 1 + 메타 1).
  - 상세 분류: R02-X-new-research-candidates.md.
---

# 4 teammate 파킹 로트 통합

## 카테고리 1 — 기술 검증 필요

| # | 항목 | 출처 |
|---|---|---|
| T1 | `loop` skill과 외부 스케줄러의 책임 분할 — 진실의 소스 단일화 | WA A-P1 |
| T2 | Sub-agent의 결과 포맷 강제(JSON 강제) 신뢰도 — 파싱 실패율 측정 | WA A-P2 |
| T3 | Windows 환경 파일 락 라이브러리 선택(`portalocker` vs `msvcrt`) | WA A-P3 |
| T4 | `/fork`의 실제 격리 수준 — 메모리 공유 여부 검증 | WA A-P4 |
| T5 | CLAUDE.md import 깊이 한계 — 3단계 이상 중첩 시 동작 (추측) | WA A-P5 |
| T6 | MCP 서버의 streaming 응답(WebSocket 시세) 지원 여부 (2026-05) | WA B-P1, SE B-P1 |
| T7 | LLM 출력의 structured output 안정성 (각 sub-agent 신뢰도) | OA §6.2 |
| T8 | 백테스트 결과의 LLM 해석 신뢰도 — 수치 표 해석 시 환각 빈도 | WA B-P3 |
| T9 | Claude 자체 transcript의 장기 검색·정렬·diff 도구 빈약 → 자체 인덱서 필요성 | SS §1.4 |

## 카테고리 2 — 외부 연동 검증 필요

| # | 항목 | 출처 |
|---|---|---|
| E1 | IBKR Gateway의 항시 가동 부담 (가정용 PC 24/7) — 전력·재부팅 정책 | WA B-P2 |
| E2 | 옵션 체인 데이터 라이선스 (Polygon 유료, OPRA 라이선스 비용) | WA B-P5 |
| E3 | 이베스트/키움 OpenAPI+의 Win32 COM 의존 격리 | SE §2-E |
| E4 | Polygon WebSocket 월 $79 가성비 vs Finnhub free WS | SE §2-E |
| E5 | vectorbt PRO 라이선스 — OSS 시작 후 검증 단계 도입 | SE §2-E |
| E6 | 일부 브로커 "고정 IP 등록" 요구 — ISP·NAT 환경에서 가능 여부 | WA §0 경계선 1 |
| E7 | 클라우드 키체인(1Password CLI) 통합 — OA §1.4에서 환영 항목이지만 SaaS 경계 | OA §1.4 |

## 카테고리 3 — 사용자 행동 가설 검증 필요

| # | 항목 | 출처 |
|---|---|---|
| U1 | 평일 능동 감시 가능 시간대 (수면·직장·여행) | SS §1.8 |
| U2 | 텔레그램 외 알림 채널 필요 여부 (이메일·데스크톱·음성) | SS §1.8 |
| U3 | 백업 의사결정 경로 (Claude 다운 시 GPT/Gemini fallback) 허용 | SS §1.8 |
| U4 | 자율 매매 단계의 권한 게이트(2단계 승인) 허용 | SS §2.8 |
| U5 | 메트릭 시각화 우선 vs 알림 우선 | SS §2.8 |
| U6 | "AI에게 자연어 질문해서 매매 결정" 채팅형 인터페이스 — 책임 소재 모호 | OA §2.7 |
| U7 | 음성 인터페이스 — Nice but not now | OA §2.7 |
| U8 | 옵션·선물·암호화폐 통합 의향 | OA §1.7, SS §1.8 |
| U9 | 멀티 계정/멀티 페르소나 (펀드 운용 vs 가족 공유 — 한국 사정) | OA §1.7, §6.3 |
| U10 | Notion/Slack 알림 통합 — 본인이 추가 의향 | OA §1.7 |

## 카테고리 4 — 구조적 리스크 / 법규 / 운영

| # | 항목 | 출처 |
|---|---|---|
| R1 | 한국 시장 분봉·호가 데이터 합법 소스 (KRX 라이선스 비용·조건) | WA B-P6, SE §6.2 |
| R2 | 한국 자본시장법 (일임매매 금지, 자동매매 등록 의무 임계) — 변호사 자문 시점 | WA §5 3층위, OA §6.3, SS §6 3층위 |
| R3 | 한국 양도세·미국 W-8BEN·자본이득 신고 자동화 | OA §6.3, SS §6 3층위 |
| R4 | 자동매매에 대한 한국 증권사 약관 준수 | WA §5 3층위 |
| R5 | 미국 SEC 규정·인가 요건 | WA §5 3층위 |
| R6 | 데이터 정합성 (survivorship bias, look-ahead) 처리 강제 hook | SE §6.2 |
| R7 | 백테스트↔페이퍼↔라이브 정합성 정량 기준 (M2 통과 조건의 X%) | SS §6 2층위 |
| R8 | 재해 복구·이전성 (PC 교체, MCP·키·캐시·스케줄러 이전 절차) | WA §5 3층위, SS §6 3층위 |
| R9 | 사용자 부재 (휴가·병환) 시 자율 운용 정책 | SS §6 3층위 |
| R10 | 시스템에 대한 사용자 신뢰 메트릭 정량화 (L 레벨 승급 기준) | OA §4.1 |
| R11 | 한국 사정의 가족 공유 PC 시나리오 — OS 레벨 잠금 | OA §4.4 #4 |

## 카테고리 5 — 메타 / 후속 리서치 가치

| # | 항목 | 출처 |
|---|---|---|
| M1 | 모델 라우팅 정책 깊이 (Opus/Sonnet/Haiku/로컬 Ollama 비용·지연·정확도 3축) | WA §5 3층위 |
| M2 | 윤리·실패 보고 루프 (시스템 손실 시 책임 framework) | WA §5 3층위 |
| M3 | 워크플로우 자체의 검증·테스트 전략 (unit/integration/scenario/reproducibility) | WA §5 3층위 |
| M4 | 시스템 자체의 운영 메트릭 (Hook 실행 시간·API 응답·LLM 토큰 추이) | WA §5 3층위 |
| M5 | 시스템 자체에 대한 사용자 신뢰 형성 메트릭 (paper 90일 성과·정합도·실패율) | OA §3층위 |

## 차수별 처리 진척 (갱신 표)

| 항목 ID | 차수 | 상태 | 결과 위치 |
|---|---|---|---|
| T1 (loop skill vs OS 스케줄러 책임 분할) | round-02 | **verified** — 계층 분담 결론 (4.B backbone + 4.A 의사결정) | R02-AR-A1-scheduling.md |
| T2 (Sub-agent JSON 강제 신뢰도) | round-02 | **verified** — Claude parallel tool use 실패율 비공식 5~15% (GitHub #29181), vLLM+XGrammar 로컬 대안 | R02-LM-A4-tool-calling-paradigms.md |
| T3 (Windows 파일락 — `portalocker` vs `msvcrt`) | round-02 | **verified** — filelock cross-platform OK, portalocker Win mandatory | R02-AR-A4-file-locking.md |
| T4 (`/fork` 실제 격리 수준 — 메모리 공유) | round-02 | **verified** — git worktree FS 격리 + cwd 캐시 클리어, 메모리 공유 없음 | R02-PI-A2-subagent-fork-worktree.md |
| T5 (CLAUDE.md import 깊이 한계 — 3단계 이상 중첩) | round-02 | **verified** — import 최대 **5 hops** (공식 문서) | R02-PI-A3-claudemd-hierarchy.md |
| T6 (MCP 서버 streaming WebSocket 시세 지원 — 2026-05) | round-02 | **partial verified** — WebSocket schema 존재하나 docs 빈약 (실험적 추정). 후속 보강은 round-02b. | R02-PI-A6-mcp-transport.md |
| T7 (Structured output 안정성 — 각 sub-agent 신뢰도) | round-02 | **verified** — BAML production 95%+ retry, OpenAI strict 보장하나 schema 외부 의미 환각 | R02-LM-A5-structured-output.md |
| T8 (백테스트 결과의 LLM 해석 신뢰도 — 수치 표 환각 빈도) | round-02 | **verified** — 재무 표 QA GPT-4 정확도 60-75%. **Hard rule: 표는 코드 추출 + LLM은 해석만** | R02-AT-A4-memory-architecture.md (RAG vs SQL), R02-AT-full §T8 |
| T9 (Claude transcript 장기 검색·정렬·diff 빈약) | round-02 | **unresolved** → round-02b 후보 | R02-X-new-research-candidates.md |
| M1 (모델 라우팅 정책 깊이 — Opus/Sonnet/Haiku/로컬 Ollama) | round-02 | **verified** — 3-tier mix $5.50/일 (Local-heavy $1.62, Opus-only $21.55). FrugalGPT/RouteLLM 이론 + LiteLLM self-host 권장 | R02-LM-A6-model-routing.md, R02-AT-A2 (M1 이론) |
| M3 (워크플로우 자체의 검증·테스트 전략) | round-02 | **verified** — 7 영역 (unit/integration/scenario/reproducibility/property/mutation/schema rate). Property-based test가 ANCHOR 보호 | R02-EM-A7-regression-test.md |
| M4 (시스템 자체의 운영 메트릭) | round-02 | **verified** — LLM 메트릭 8 항목 카탈로그 (cache hit/tokens/tool success/schema pass/hallucination/latency/retry/refusal) | R02-AR-A6-observability.md |
| M5 (사용자 신뢰 형성 메트릭 — paper 90일 성과·정합도) | round-02 | **verified** — L0→L3 승급 게이트 정량표 (AND 결합 + 자동 강등 + 2 regime 최소 + 자유도 N ledger) | R02-EM-A8-user-trust-metrics.md |
| R7 (백테스트↔페이퍼↔라이브 정합성 정량 기준) | round-02 | **verified** — \|live − paper\|/paper ≤ 25% (90일 rolling), paper-backtest sharpe gap ≤ 0.5, signal alpha share ≥ 50% | R02-EM-A6-paper-to-live.md |
| R8 (재해 복구·이전성 — PC 교체·백업·복구) | round-02 | **verified** — RPO 5분 / RTO 30분 (SOT), sops+age+YubiKey 2부 | R02-AR-A8-disaster-recovery.md |
| E7 (1Password CLI 통합 — SaaS 경계) | round-02 | **verified** — 1Password [LOCAL-PARTIAL] + SaaS-FLAG, sops+age fully local 대체 권장 | R02-AR-A3-sandbox.md |
| E1·E2·E3·E4·E5·E6 (외부 연동 7건) | — | **unresolved** → round-03 후보 | R02-X-new-research-candidates.md |
| U1~U10 (사용자 행동 가설 10건) | — | **unresolved** → round-04 또는 별도 페르소나 round | R02-X-new-research-candidates.md |
| R1·R2·R3·R4·R5 (법규 5건) | — | **unresolved** → round-04 후보 | R02-X-new-research-candidates.md |
| R6·R9·R10·R11 (구조적 리스크 4건) | — | **unresolved** → round-04 | R02-X-new-research-candidates.md |
| M2 (윤리·실패 보고 framework) | — | **unresolved** → round-04 | R02-X-new-research-candidates.md |

본 표는 신규 round 진행 시 처리한 항목을 위 표에 추가하고 카테고리 표에서 제거하여 진행도 가시화.

## 변경 이력

- 2026-05-17: 초기 작성 (27개 항목 통합).
- 2026-05-17: round-02 cross-update — 13건 verified, 14건 잔여 (외부연동 7 + 사용자 10 + 법규 5 + 구조적 4 + 메타 1 + 기술 T9·T6 partial). item_count 27→14 (verified·partial 제외). 상세: R02-X-new-research-candidates.md.
