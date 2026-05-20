---
id: R03-VQ-A1-verification-layers
round: 3
teammate: VQ
axis_id: A1
axis_name: 5계층 검증 분류 (V0 Existence → V5 Regression)
canonical_axis: verification-layer
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["§0.1 검증 5계층 어휘"]
tradeoffs:
  - "비용 (V0 무료 → V4 토큰 의존) vs 검증 강도"
  - "결정적 (V0-V3) vs 비결정적 (V4)"
choices_count: 6  # V0-V5
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  검증을 어떻게 layer 로 분류하나. 각 layer 의 비용·LOCAL 태그·실패 모드는?
sources: []
linked: [R03-VQ-full, R03-WS-A3-exit-criteria, R02-EM-A3-llm-judge, R02-EM-A7-regression-test]
saas_flag: false
notes: |
  V0-V5 분류가 양 branch (Strict / Selective) 의 공통 building block.
  Branch 4.1 = 모든 task 에 V0-V4(또는 V5). Branch 4.2 = BR 별 차등.
---

# VQ A1 — 5계층 검증 분류

## V0-V5 분류표

| 계층 | 이름 | 무엇을 검증 | 비용 | LOCAL |
|---|---|---|---|---|
| **V0** | Existence / Size | 산출물 파일 존재 + 비공백 + 최소 크기 | 무료 | [LOCAL-OK] |
| **V1** | Schema | Pydantic V2 / JSON Schema strict — 구조·타입·범위 | µs~ms | [LOCAL-OK] |
| **V2** | Property / Invariant | Hypothesis-based 불변식 (Σposition ≤ 1.0, leverage ≤ 1.0) | ms~s | [LOCAL-OK] |
| **V3** | Semantic Rule | 도메인 룰 (RSI ∈ [0,100], 종목코드 6자리, MDD < 한도) | ms | [LOCAL-OK] |
| **V4** | Judge | G-Eval / pACS / Multi-judge κ | 토큰 | Claude API [LOCAL-BLOCKED]; Qwen3 local [LOCAL-OK] |
| **V5** | Cross-step traceability + regression | trace 마커, replay test, golden dataset | s~min | [LOCAL-OK] |

## V0 Existence — `verify_existence`

```python
def verify_existence(path, contract):
    p = Path(path)
    if not p.exists(): return fail("missing")
    if p.stat().st_size < contract["output"]["min_size_bytes"]:
        return fail("too_small")
    return pass()
```

L0 Anti-Skip Guard 와 동일 — 본 시스템 기존.

## V1 Schema — Pydantic V2 strict

```python
def verify_schema(path, contract):
    raw = json.loads(open(path).read())
    Model = import_class(contract["output"]["pydantic_model"])
    try:
        Model.model_validate(raw)
    except ValidationError as ve:
        return fail(layer="V1", errors=[...],
                    fix_hint=_format_schema_fix_hint(...))
    return pass()
```

R02-LM-A5: schema 보장은 결정성 1단계. **의미 검증은 별도 layer** (V2/V3).

## V2 Property — Hypothesis property test

```python
@given(seed=st.integers())
def test_vcp_screener_never_returns_duplicate_tickers(seed):
    out = run_vcp_screener(seed=seed)
    assert len(out.items) == len({i.ticker for i in out.items})

@given(seed=st.integers(), cap=st.floats(0.05, 0.5))
def test_portfolio_position_sum_invariant(seed, cap):
    plan = run_position_sizer(seed=seed, max_single=cap)
    assert sum(p.weight for p in plan.positions) <= 1.0 + 1e-9
    assert all(p.weight <= cap + 1e-9 for p in plan.positions)
```

R02-EM-A7 적용도 5/5. **ANCHOR 보호 정량 도구**.

## V3 Semantic Rule — RULE_REGISTRY

```python
KR_TICKER = re.compile(r"^\d{6}$")
US_TICKER = re.compile(r"^[A-Z]{1,5}$")

RULE_REGISTRY = {
    "VCP-SR-01": lambda out: all(_check_ticker_format(i.ticker) for i in out.items),
    "VCP-SR-02": lambda out: all(i.contraction_count >= 4 for i in out.items),
    "POS-SR-01": lambda out: sum(p.weight for p in out.positions) <= 1.0,
    "POS-SR-02": lambda out: all(p.weight <= 0.10 for p in out.positions),
    "ORD-SR-01": lambda out: all(o.idempotency_key for o in out.orders),
    "ORD-SR-02": lambda out: all(o.stop_loss is not None for o in out.orders),
    # ... 약 60개
}
```

→ **하드 룰은 LLM 외부 코드** (R02-AT-A8 §reward hacking 함의).

## V4 Judge — LLM-as-judge with bias controls

```python
def verify_judge(parsed, contract, run_ctx):
    rubric = Path(contract["judge"]["rubric"]).read_text()
    judge_model = contract["judge"]["judge_model"]  # qwen3-32b-local
    raw = call_local_llm(judge_model, system="judge",
                         messages=[{"rubric": rubric, "output": parsed.model_dump()}],
                         temperature=0)
    score_doc = json.loads(raw)
    score = score_doc["overall"]
    pacs = score_doc.get("pacs", {})  # {"F": int, "C": int, "L": int}

    if contract["judge"].get("multi"):
        scores = [score]
        for jm in contract["judge"]["multi_models"]:
            r = json.loads(call_local_llm(jm, ...))
            scores.append(r["overall"])
        agreement = cohen_kappa_binary(scores, threshold=min_pass)
        if agreement < 0.4:
            return fail("multi-judge κ < 0.4 (no agreement)", escalate_hitl=True)

    if score < min_pass: return fail(...)
    if pacs.get("min", 100) < 50:
        return fail(f"pACS RED (min={pacs['min']})")
    return pass(score=score, pacs=pacs)
```

**Bias 통제 (R02-EM-A3)**:
- self-preference: generator (Claude) ≠ judge family (Qwen3).
- position bias: pairwise → 양방향 swap.
- length bias: rubric 에 "length must not affect" + length-normalized.

## V5 Regression — pytest + hypothesis + scenario replay

```python
def regression_suite_pr():
    return aggregate([
        run_pytest_unit(),
        run_pytest_integration(),
        run_hypothesis_property_tests(),
        run_scenario_replay([
            "2008-09-15..2008-10-31",    # GFC
            "2020-02-19..2020-03-23",    # COVID crash
            "2022-01-03..2022-06-17",    # 2022 bear
            "2024-08-05",                 # JPY carry unwind
        ]),
        run_schema_validation_rate(window_days=28),  # >=99%
    ])
```

R02-EM-A7 §PRD: schema rate ≥ 99% (4주 rolling) = drift 탐지 + 자동 L 강등.

## False Positive / Negative 추정 (BR-3 시나리오)

| 계층 | FP (정답 reject) | FN (오답 accept) | 비고 |
|---|---|---|---|
| V0 | ~0% | ~5% | 빈 JSON 도 100B 넘으면 pass — min_size BR별 |
| V1 | <0.1% | <0.5% | Pydantic strict |
| V2 | ~1% | ~3% | property 표현식 버그 / property 누락 |
| V3 | ~2% | ~10% | rule 보수 / rule 부재 도메인 |
| V4 | **8~15%** | **5~12%** | Tian 2023 verbalized ECE ≈ 0.16 |
| V5 | ~0% | ~5% | deterministic / regime mismatch |

## 권장 (PRD §8 입력)

- 모든 task contract 에 V0-V3 explicit 명시.
- V4 enabled = BR-3 이상 (Strict) 또는 sampling (Selective).
- V5 regression 매 PR + scenario replay weekly + mutation test monthly.
- Judge bias 통제 명문화 — family 분리, multi-judge κ < 0.4 시 HITL escalation.
