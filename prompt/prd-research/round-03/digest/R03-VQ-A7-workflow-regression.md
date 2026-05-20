---
id: R03-VQ-A7-workflow-regression
round: 3
teammate: VQ
axis_id: A7
axis_name: Workflow-level 검증 + regression suite (4 scenario replay)
canonical_axis: system-regression-test
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["§워크플로우 수준 검증 (양 branch)", "§Regression suite"]
tradeoffs:
  - "Strict workflow gate (모든 task PASSED) vs Selective gate (critical PASSED + low_soft OK)"
  - "회귀 PR-단위 강도 vs weekly/monthly"
choices_count: 3  # PR / weekly / monthly tiers
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Task 단위 검증을 넘어 workflow 수준 검증 + regression 어떻게 구성?
sources: []
linked: [R03-VQ-full, R03-VQ-A1-verification-layers, R02-EM-A6-paper-to-live, R02-EM-A7-regression-test]
saas_flag: false
notes: |
  R02-EM-A7 §PRD schema rate ≥ 99% + Paper-backtest gap ≤ 0.5 + live-paper ≤ 25%
  이 본 axis 의 정량 게이트.
---

# VQ A7 — Workflow-level Verification + Regression

## Full-workflow gate (Strict)

```python
def workflow_final_qa(state):
    checks = [
        ("all_tasks_passed", all(t.state == "PASSED" for t in state.tasks)),
        ("no_skipped_tasks", state.skipped_tasks == 0),
        ("retry_budget_remaining", state.retries_used <= RETRY_BUDGET_GLOBAL),
        ("no_hitl_rejected", not any(t.state == "HITL_REJECTED" for t in state.tasks)),
        ("kill_switch_armed_consistent", _kill_switch_consistent(state)),
        ("traceability_chain_intact", validate_traceability_chain(state)),
        ("avg_pacs_min_C_L >= 60", avg_min(state.pacs_history) >= 60),
        ("regression_no_red", run_regression_suite(state) == "GREEN"),
        ("backtest_paper_gap_ok", state.backtest_paper_sharpe_gap <= 0.5),  # R02-EM-A6
    ]
    failed = [name for name, ok in checks if not ok]
    return WorkflowVerdict(passed=not failed, failed_checks=failed)
```

## Full-workflow gate (Selective — 부분 통과 허용)

```python
def workflow_final_qa_selective(state):
    critical_ok = all(t.state == "PASSED" for t in state.tasks
                      if t.contract["blast_radius"] in {"BR-4", "BR-5"})
    medium_ok = (sum(1 for t in state.tasks
                     if t.contract["blast_radius"] == "BR-3" and t.state == "PASSED")
                 / max(1, sum(1 for t in state.tasks
                              if t.contract["blast_radius"] == "BR-3"))) >= 0.95
    low_ok_or_soft = all(t.state in {"PASSED", "FAILED_SOFT"} for t in state.tasks
                         if t.contract["blast_radius"] in {"BR-1", "BR-2"})
    drift_ok = state.drift.schema_rate >= 0.95 \
               and (state.drift.judge_pass_rate is None or state.drift.judge_pass_rate >= 0.70) \
               and state.drift.cusum_changepoint == False
    no_anomaly = state.anomaly.score < 3.0  # σ
    return WorkflowVerdict(passed=critical_ok and medium_ok and low_ok_or_soft and drift_ok and no_anomaly,
                            critical_ok=critical_ok, medium_ok=medium_ok,
                            low_soft=low_ok_or_soft, drift_ok=drift_ok)
```

## Intermediate-artifact verification

각 task 통과 후 즉시:

```python
def post_task_intermediate_check(task_id, state):
    # B1. cross-step trace marker (CT1~CT5, 이미 존재)
    run_subprocess("python", ".claude/hooks/scripts/validate_traceability.py", task_id)
    # B2. 다음 task 입력 schema 일치 (contract chaining)
    for nt in workflow.downstream(task_id):
        ok, err = validate_contract_chain(task_id, nt)
        if not ok: raise IntermediateContractMismatch(task_id, nt, err)
    # B3. domain-knowledge graph (DK1~DK7)
    run_subprocess("python", ".claude/hooks/scripts/validate_domain_knowledge.py", task_id)
    # B4. Distribution sanity z-score < 4
    z = distribution_zscore(task_id, state.output)
    if z > 4: record_anomaly(task_id, z)  # CUSUM/IF
```

## Regression tier 3 종

### PR-단위 (cheap)
```python
def regression_suite_pr():
    return aggregate([
        run_pytest_unit(),
        run_schema_validation_rate(window_days=28),
        run_hypothesis_property_tests(sample=0.3),  # 30%만 — full은 weekly
    ])
```

### Weekly (full)
```python
def regression_suite_weekly():
    return aggregate([
        run_pytest_unit(), run_pytest_integration(),
        run_hypothesis_property_tests(),
        run_scenario_replay([
            "2008-09-15..2008-10-31",   # GFC
            "2020-02-19..2020-03-23",   # COVID crash
            "2022-01-03..2022-06-17",   # 2022 bear
            "2024-08-05",                # JPY carry unwind
        ]),
        run_schema_validation_rate(window_days=28),  # ≥ 99%
    ])
```

### Monthly (mutation)
```python
def regression_suite_monthly():
    return aggregate([..., run_mutation_test_subset()])
```

## 정량 게이트 (PRD §17 입력)

| Gate | 임계 | 출처 |
|---|---|---|
| Schema validation rate | ≥ 99% (4주 rolling) | R02-EM-A7 §PRD |
| Paper-backtest Sharpe gap | ≤ 0.5 | R02-EM-A6 §게이트 |
| Live-paper divergence | ≤ 25% | R02-EM-A6 §게이트 |
| Avg pACS min(F,C,L) | ≥ 60 (워크플로우 평균) | 본 보고서 |
| Drift CUSUM changepoint | False | R02-EM-A8 |
| Anomaly σ | < 3.0 | R02-EM-A8 |
| Multi-judge κ | ≥ 0.4 | R02-EM-A3 |

## Scenario replay 데이터셋 (4건 권장)

| 시나리오 | 기간 | 시장 reality |
|---|---|---|
| GFC | 2008-09-15..2008-10-31 | 대형 위기, KR/US 동시 폭락 |
| COVID crash | 2020-02-19..2020-03-23 | 급락 후 V자 회복 |
| 2022 bear | 2022-01-03..2022-06-17 | 점진적 bear (1년) |
| JPY carry unwind | 2024-08-05 | 단일일 충격 |

→ 시나리오 별 통과율 모니터링, 모든 시나리오 ≥ 70% 통과 의무.

## 권장 (PRD §17 입력)

- PR 게이트: cheap suite 자동, schema rate 28일 rolling 확인.
- Weekly: 4 scenario replay 의무.
- Monthly: mutation test (시장 휴장일 자동 실행).
- 임계 위반 시 자동 trust level 강등 (R02-EM-A8 L AND 결합).
