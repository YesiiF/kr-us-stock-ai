---
id: R03-VQ-A2-blast-radius
round: 3
teammate: VQ
axis_id: A2
axis_name: Blast-radius 분류 (BR-1 cache → BR-5 irreversible order)
canonical_axis: blast-radius-classification
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["§0.2 Blast-radius 분류"]
tradeoffs:
  - "BR-5 strict (자본 안전) vs BR-1 light (운영 부담 ↓)"
  - "BR 분류 보수성 vs 잘못된 태깅 silent risk"
choices_count: 5  # BR-1 to BR-5
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Task 의 "영향력 반경" 을 어떻게 5단계로 분류하고 그에 따라 검증 강도를 매핑하나.
sources: []
linked: [R03-VQ-full, R03-VQ-A1-verification-layers, R02-AT-A8-safety-alignment]
saas_flag: false
notes: |
  R02-AT-A8 HITL 3대 절대 (주문/손절/사이즈) 는 BR-5 의 정의. BR 분류는 양
  branch 공유의 결정 규칙.
---

# VQ A2 — Blast-Radius Classification

## 5단계 분류

| BR | 정의 | 예시 (이 도메인) | 회복 가능성 |
|---|---|---|---|
| **BR-5 IRREVERSIBLE** | 실거래 주문, 자금 이체, 손절선 변경 | KIS·Alpaca 실주문, 손절 변경, 사이즈 증액 | **불가능** (슬리피지) |
| **BR-4 HIGH** | 의사결정 직접 입력 (실거래 직전 candidate) | trade-decision-report.json, 포지션 사이즈 권고 | 인간 검토 시 회피 |
| **BR-3 MED** | 의사결정 보조 (screener 출력, 시그널) | VCP screener output, theme detector, sector rotation | 다음 회 보정 |
| **BR-2 LOW** | 표시·리포트만 | daily market summary, news digest 번역 | 사용자 무시 가능 |
| **BR-1 INTERNAL** | 캐시·메타데이터 | knowledge-index, work_log, glossary | 재생성 |

## BR-5 = R02-AT-A8 HITL 3대 절대

R02-AT-A8 §PRD: HITL 양보 불가 3건:
1. **신규 주문 발행**
2. **손절선 변경**
3. **포지션 사이즈 증액**

→ BR-5 의 정의 그대로. L3 자율 단계에서도 양보 불가.

## BR → Verification policy 매핑 (Selective default)

| BR | V0 | V1 | V2 | V3 | V4 | V5 | HITL | max_retries |
|---|---|---|---|---|---|---|---|---|
| BR-5 | ✓ | ✓ | ✓ | ✓ | **always** | ✓ | **always** | 2 |
| BR-4 | ✓ | ✓ | ✓ | ✓ | **always** | ✓ | **always** | 2 |
| BR-3 | ✓ | ✓ | ✓ | ✓ | sample-0.20 | weekly | on_fail_only | 2 |
| BR-2 | ✓ | ✓ | × | lightweight | sample-0.10 | weekly | never | 1 |
| BR-1 | ✓ | ✓ | × | × | × | monthly | never | 1 |

## 도메인 task → BR 매핑 (권장)

| Task | BR |
|---|---|
| KIS/Alpaca 실주문 발행 | BR-5 |
| 손절선 변경 (kr-order-router 호출) | BR-5 |
| 포지션 사이즈 증액 | BR-5 |
| Trade decision report (trade-decision.json) | BR-4 |
| Position sizer 결과 | BR-4 |
| VCP screener output | BR-3 |
| Theme detector | BR-3 |
| Sector rotation 점수 | BR-3 |
| FTD signal | BR-3 (sample 0.30) |
| Daily market summary | BR-2 |
| News digest (영→한 번역) | BR-2 |
| Adversarial review (existing) | BR-3 |
| Knowledge index (RLM) | BR-1 |
| Glossary update | BR-1 |
| Work log | BR-1 |

## 분기 retrospective

R02-EM-A8 §pager fatigue 함의 — BR 분류가 보수성 부족하면 silent risk.

→ 분기 (3개월) retrospective:
1. 지난 분기 BR-2 task 중 outcome 에 영향 미친 비율?
2. 잘못 분류된 task (BR-3 → BR-2, BR-2 → BR-3) 식별.
3. outcome 데이터 (live PnL, Brier) 와 BR 매핑 cross-validate.

## Goodhart 함정 (R02-AT-A8) 회피

**검증 KPI ≠ system KPI**:
- schema rate 99%, judge pass 70% = **운영 모니터**.
- system KPI = **outcome** (live PnL, drawdown, Brier).
- BR-2 "summary 가 cheap" 가정 자체가 잘못될 수 있음 — 잘못된 summary →
  잘못된 thesis 인용 → 잘못된 decision (R02-AT-A8 reward hacking).

→ Cross-validate outcome ↔ verification 결과 매 분기.

## 권장 (PRD §8 입력)

- 모든 task contract.yaml 에 `blast_radius: BR-1..BR-5` 필드 의무 (workflow-generator W7/W8 확장).
- HITL 3대 절대 (BR-5) 는 L 레벨 무관 양보 불가.
- BR 매핑 분기 retrospective 운영 SOP 명문화.
- drift 신호 (schema rate, judge pass, CUSUM) 시 BR-3 일시 strict 자동 승격.
