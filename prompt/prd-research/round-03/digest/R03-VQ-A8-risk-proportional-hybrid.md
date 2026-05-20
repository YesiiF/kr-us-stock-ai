---
id: R03-VQ-A8-risk-proportional-hybrid
round: 3
teammate: VQ
axis_id: A8
axis_name: Risk-proportional hybrid (BR-mapped selective + critical strict + drift escalation)
canonical_axis: hybrid-layered-architecture
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["§Branch 4.1 vs 4.2 §혼합 가능 여부 — Risk-proportional Verification"]
tradeoffs:
  - "Strict baseline 비용 vs Selective 안전 회복 메커니즘"
  - "운영 모니터 KPI vs system KPI 분리 (Goodhart 회피)"
choices_count: 3  # default policy + drift escalation + trust ramp
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Strict 와 Selective 의 hybrid — Risk-proportional Verification 의 권장
  3 메커니즘.
sources: []
linked: [R03-VQ-full, R03-VQ-A2-blast-radius, R03-VQ-A4-selective-policy, R03-WS-A7-hybrid-pattern, R03-OC-A7-hybrid-4layer, R03-SH-A7-hybrid-4layer, R03-SR-A8-hybrid-control-data, R02-AT-A7-classical-principles]
saas_flag: false
notes: |
  본 axis 가 5 영역 hybrid 의 VQ 도메인. Risk-proportional = "검증 정렬도
  (alignment) > 검증 절대량". BR-mapped + drift escalation + L ramp 의 3 layer.
---

# VQ A8 — Risk-Proportional Hybrid

## 권장: 4 메커니즘 layered hybrid

```
┌────────────────────────────────────────────────────────────────┐
│ Layer 4: System KPI (outcome — never verification KPI)         │
│   Live PnL / Drawdown / Brier / live-paper divergence          │
├────────────────────────────────────────────────────────────────┤
│ Layer 3: L0~L3 Trust ramp + 자동 강등                          │
│   schema rate <95% → L1→L0, ECE >0.15 → L2→L1, ...             │
├────────────────────────────────────────────────────────────────┤
│ Layer 2: Drift escalation (BR-3 자동 strict 승격)              │
│   schema_rate_drift / judge_pass_drift / CUSUM changepoint     │
├────────────────────────────────────────────────────────────────┤
│ Layer 1: SELECTIVE_POLICY default (BR 기반 차등)              │
│   BR-5/4 strict + HITL, BR-3 sample-0.20, BR-2/1 V0/V1         │
└────────────────────────────────────────────────────────────────┘
```

## 1. SELECTIVE_POLICY default

[[R03-VQ-A4-selective-policy]] §SELECTIVE_POLICY 참조.

## 2. Drift escalation

```python
def decide_verification_policy(task, run_state, user_prefs):
    base = SELECTIVE_POLICY[task.blast_radius]
    if user_prefs.force_strict:
        return STRICT_POLICY
    # drift escalation
    if run_state.drift.schema_rate < 0.95 \
       or run_state.drift.judge_pass_rate < 0.70 \
       or run_state.drift.cusum_changepoint:
        if task.blast_radius == "BR-3":
            return STRICT_POLICY  # BR-3 일시 strict 승격
    # trust level
    if run_state.trust_level in {"L0", "L1"}:
        return STRICT_POLICY  # 초기 단계 항상 strict
    return base
```

→ Drift 신호 발생 시 BR-3 임시 strict (4주간), drift 정상화 시 자동 강등.

## 3. L0~L3 ramp

[[R03-VQ-A5-hitl-circuit-killswitch]] §L0~L3 ramp 참조.
초기 (L0/L1) = 항상 strict, 운영 정착 시 (L2/L3) = selective + 자동 강등.

## 4. Outcome cross-validation

```python
# 분기 (3개월) retrospective
def quarterly_review(state):
    outcome = compute_quarterly_outcome(state)  # PnL, Brier, Sharpe
    verification = compute_quarterly_verification(state)  # schema rate, judge pass, pACS avg
    # Cross-validate
    discrepancies = identify_discrepancies(outcome, verification)
    # 예: verification 모두 PASS 인데 outcome 손실 → BR 분류 보수성 부족
    #     verification FAIL 인데 outcome 정상 → 검증 false-positive
    return RetroReport(discrepancies, suggested_br_reclass=..., suggested_threshold_tuning=...)
```

→ 매 분기 outcome ↔ verification cross-validate, BR 매핑 재조정.

## 안전 보장 (hybrid 의 핵심)

1. **BR-4/5 는 selective 에서도 strict 동등** — 실거래 안전 양보 없음.
2. **BR-3 sampling fail rate 모니터** → 자동 escalation 으로 strict 복귀.
3. **Trust L0/L1 무조건 strict** — 사용자 신뢰 형성 단계 (R02-EM-A8 AND 결합).
4. **HITL 3대 절대** — L 레벨 무관 양보 불가 (R02-AT-A8).

## 코드 라인 수 비교 (15 task 워크플로우)

| 항목 | strict | **hybrid (selective + escalation)** | selective |
|---|---|---|---|
| Contract YAML 합계 | ~900-1500줄 | ~700-1300줄 | ~600-1200줄 |
| Pydantic model | ~500-800줄 | ~500-800줄 | ~500-800줄 |
| Rule registry | ~200줄 | ~200줄 | ~200줄 |
| Judge rubric | ~600-1200줄 (15개) | ~400-800줄 (10개) | ~200-400줄 (4-5개) |
| Property hypothesis | ~300-500줄 | ~250-450줄 | ~200-400줄 |
| Dispatcher (selective + drift) | ~100줄 | ~350줄 | ~200줄 |
| **합계** | **~2,600-4,200줄** | **~2,400-3,950줄** | **~1,700-2,800줄** |

→ Hybrid 가 strict 대비 -5~10% 만 절감 (드물게 사용) — 본질은 **운영 부담 분배**.

## 토큰 비용 비교

| 정책 | 일일 token 증가 vs base |
|---|---|
| Strict | +150-250% |
| **Hybrid Risk-proportional** | **+50-80%** (Selective + 가끔 drift escalation) |
| Selective | +30-50% |

→ Hybrid 가 안전성 (strict 수준 BR-4/5) + 토큰 (selective 2배 미만) 균형.

## 5 영역 hybrid 결합

본 VQ Risk-proportional + 다른 영역:
- WS Pattern H-1 → procedural backbone 에 BR-4/5 strict 적용
- OC 4-Layer → L3 specialist subagent 의 V0-V4 게이트
- SH 4-Layer → L2 검증 infra skill + L3 verification specific
- SR control plane FSM → BR-5 ORDERED state 전이 시 V0-V5 강제

→ 5 영역 모두 hybrid 동일 메타 패턴 (R02-AT-A7 §5 "검증된 인프라 위에 modern agentic").

## Goodhart 회피 (PRD §11 의 critical 인용)

**Verification KPI ≠ System KPI**:
- Verification: schema rate, judge pass, pACS avg = **운영 모니터**
- System KPI: live PnL, drawdown, Brier = **outcome**
- Cross-validate 의무 (분기 retrospective)

검증 KPI 가 system KPI 가 되는 순간 게임화 — Goodhart 함정 (R02-AT-A8).

## 권장 (PRD §8/§17/§18 입력)

- Default: SELECTIVE_POLICY (BR 기반 차등)
- Drift escalation: BR-3 자동 strict 4주, 정상화 시 강등
- L0/L1: 무조건 strict (사용자 신뢰 형성)
- BR-4/5: selective 에서도 strict 동등 + HITL 3대 절대
- Outcome cross-validate: 분기 retrospective 의무
- 검증 KPI 와 system KPI 분리 명문화

세부 통합 시나리오: [[R03-X-phase234-synthesis]] §Phase 4.
