---
id: R03-VQ-A4-selective-policy
round: 3
teammate: VQ
axis_id: A4
axis_name: Selective 정책 + sampling judge (BR 기반 차등 + drift escalation)
canonical_axis: verification-layer  # 다축
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["Branch 4.2 §관점 + §Task verification 구현 + §검증 비용 분석"]
tradeoffs:
  - "토큰 -67% vs FN +13~18%p (BR-2/1)"
  - "사용자 fatigue 회피 vs BR 분류 silent risk"
choices_count: 5  # BR-1 to BR-5 policy
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Selective 정책 — BR 별 차등 적용. Sampling judge + drift 자동 escalation
  으로 안전성 회복.
sources: []
linked: [R03-VQ-full, R03-VQ-A2-blast-radius, R03-VQ-A8-risk-proportional-hybrid, R02-EM-A8-user-trust-metrics]
saas_flag: false
notes: |
  Selective 의 본질: 검증 정렬도 (alignment) > 절대량. blast-radius mapping
  이 양 branch 모두 결정 규칙이지만 selective 가 차등 적용.
---

# VQ A4 — Selective Policy

## SELECTIVE_POLICY 매핑

```python
SELECTIVE_POLICY = {
    "BR-5": dict(v0=True, v1=True, v2=True, v3=True, v4="always", v5=True,
                 hitl="always", max_retries=2),
    "BR-4": dict(v0=True, v1=True, v2=True, v3=True, v4="always", v5=True,
                 hitl="always", max_retries=2),
    "BR-3": dict(v0=True, v1=True, v2=True, v3=True, v4="sample-0.20", v5="weekly",
                 hitl="on_fail_only", max_retries=2),
    "BR-2": dict(v0=True, v1=True, v2=False, v3="lightweight", v4="sample-0.10",
                 v5="weekly", hitl="never", max_retries=1),
    "BR-1": dict(v0=True, v1=True, v2=False, v3=False, v4=False, v5="monthly",
                 hitl="never", max_retries=1),
}
```

## Selective dispatcher

```python
def selective_verify(task_id, contract, output_path, run_ctx):
    br = contract["blast_radius"]
    policy = SELECTIVE_POLICY[br]
    results = []
    if policy["v0"]: results.append(verify_existence(...))
    if policy["v1"]: results.append(verify_schema(...))
    if policy["v2"] and contract.get("properties"):
        results.append(verify_properties(...))
    if policy["v3"]:
        rules = contract.get("semantic_rules", [])
        if policy["v3"] == "lightweight":
            rules = [r for r in rules if r in LIGHTWEIGHT_RULES]
        results.append(verify_semantic_subset(parsed, rules))
    # V4 — judge 또는 sampling
    if policy["v4"] == "always":
        results.append(verify_judge(...))
    elif isinstance(policy["v4"], str) and policy["v4"].startswith("sample-"):
        rate = float(policy["v4"].split("-")[1])
        if hashring_decide(run_ctx.run_id, task_id, rate):
            jr = verify_judge(...)
            record_sampling_judge(task_id, jr)  # drift 모니터 누적
    # Cross-step traceability (BR-3 이상만)
    if br in {"BR-3", "BR-4", "BR-5"}:
        results.append(verify_traceability(task_id, run_ctx))
    return aggregate(results)
```

`hashring_decide(run_id, task_id, rate)`: 결정적, 재현 가능, uniform [0,1).

## Sampling judge → drift 탐지

Sampling 결과를 rolling window 로 누적:

```python
def update_drift_signals(sampling_results, window_days=28):
    df = load_sampling_log(window_days)
    schema_rate = df["v1_pass"].sum() / len(df)
    judge_pass_rate = df[df["v4_executed"]]["v4_pass"].mean()
    avg_pacs = df["pacs_min"].mean() if "pacs_min" in df else None

    if schema_rate < 0.95:
        emit_alert("schema_rate_drift", schema_rate)
        downgrade_trust_level()
    if judge_pass_rate is not None and judge_pass_rate < 0.70:
        emit_alert("judge_pass_drift", judge_pass_rate)
    if avg_pacs is not None and avg_pacs < 0.60:
        emit_alert("pacs_drift", avg_pacs)
        downgrade_trust_level()
    if cusum_change_point(df["v1_pass"]):  # Page 1954
        emit_alert("cusum_changepoint")
```

R02-EM-A8 §Anomaly: Isolation Forest / CUSUM / EWMA 누적. Anomaly = 자동 롤백 trigger.

## Retry loop (selective 단축)

```python
def run_task_selective(task_id, contract, run_ctx):
    policy = SELECTIVE_POLICY[contract["blast_radius"]]
    attempt = 0
    history = []
    while attempt <= policy["max_retries"]:
        out_path = run_agent(task_id, contract, history, lessons=...)
        res = selective_verify(task_id, contract, out_path, run_ctx)
        if res.passed: return TaskResult("PASSED", attempts=attempt+1)
        history.append(res.first_failure)
        # HITL 분기
        if policy["hitl"] == "never" and attempt >= policy["max_retries"]:
            return TaskResult("FAILED_SOFT", history=history)
        if policy["hitl"] == "on_fail_only" and attempt >= policy["max_retries"]:
            escalate_hitl(task_id, history)
            return TaskResult("ESCALATED_HITL", history=history)
        if policy["hitl"] == "always" and attempt >= policy["max_retries"]:
            escalate_hitl(task_id, history, urgency="HIGH")
            return TaskResult("ESCALATED_HITL", history=history)
        attempt += 1
    return TaskResult("MAX_RETRY_EXCEEDED")
```

## 검증 비용 정량 비교 (vs strict)

| BR | 토큰 추가 strict | 토큰 추가 selective | 차이 |
|---|---|---|---|
| BR-5 | +2K judge + retry | 동일 | 0 |
| BR-4 | +4K multi-judge + retry | 동일 | 0 |
| BR-3 | +5K | sample-0.20 → +0.8K | **-84%** |
| BR-2 | +5K | sample-0.10 → +0.2K | **-96%** |
| BR-1 | +2K | 0 | **-100%** |

**워크플로우 task 분포** (BR-5:0, BR-4:2, BR-3:6, BR-2:5, BR-1:2):
- strict: +150%
- **selective: +30~50%** (1/3~1/5 수준)

Wall-clock: **+3-8분/run** (strict 대비 1/3).

## FP/FN 정량 비교

| BR | strict FP/FN | selective FP/FN | 차이 |
|---|---|---|---|
| BR-5 | 동일 | 동일 | — |
| BR-4 | 동일 | 동일 | — |
| BR-3 | 5/12% | 6/18% | FN +6%p |
| BR-2 | 5/12% | 3/25% | FN +13%p |
| BR-1 | 5/12% | 1/30% | FN +18%p |

**FN 증가 = 의도된 trade-off**. BR-2/1 의 FN 이 BR-3 이상 입력으로 흘러가면
의미 — `validate_contract_chain_for_next` 로 입력 schema 는 항상 강제.

## 강점 / 한계 / 반증

**강점**:
- 토큰 1/3 — 1인 운영자에게 현실적.
- BR-2 daily summary 잡음 알림 ↓ → pager fatigue 회피 (R02-EM-A8).
- 검증 자체 Goodhart 위험 ↓ (task 별 차별).

**한계**:
- BR-2/1 FN 13~18%p 높음.
- sampling rate 결정 어려움 (너무 낮으면 drift 탐지 ↓, 너무 높으면 strict 와 차이 없음).
- BR 분류 보수성 부족 시 silent risk.

**반증 사례**:
- "BR-3 sampling 20%" KPI 화 → agent 가 sampling 안 걸리는 분포로 drift.
- daily summary BR-2 → agent 가 그 task 만 lazy 출력.
- BR 분류 자체가 사람 추정 — 6개월 outcome 데이터로 재분류 필수.

## 권장 (PRD §8 입력)

- Selective default, drift 시 BR-3 자동 strict 승격.
- Surprise audit: 사용자가 무작위 BR-2 에 강제 V4 호출 (월 1회 권장).
- 분기 BR 재분류 retrospective.
