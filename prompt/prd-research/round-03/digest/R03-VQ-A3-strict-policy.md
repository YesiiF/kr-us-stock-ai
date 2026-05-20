---
id: R03-VQ-A3-strict-policy
round: 3
teammate: VQ
axis_id: A3
axis_name: Strict 정책 구현 (모든 task V0-V4 + Reflexion retry)
canonical_axis: verification-layer  # 다축
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["Branch 4.1 §관점 + §Retry loop (Reflexion-style) + §검증 비용 분석"]
tradeoffs:
  - "토큰 +100~+250% vs 모든 task silent bug 차단"
  - "Reflexion lesson 누적 가치 vs regime poison 위험"
choices_count: 1  # Strict 단일 정책
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Strict 정책 — 모든 task 에 V0-V4 강제 + retry loop. 비용 +100-250% 와
  안정성 trade-off.
sources: []
linked: [R03-VQ-full, R03-VQ-A1-verification-layers, R02-AT-A2-planning-reflection]
saas_flag: false
notes: |
  Strict 본질: "검증의 의미 있는 강도를 모든 task 에 균질화".
  실거래 도메인에서 무관해 보이는 task 도 다음 단계 결정 오염 가능성.
---

# VQ A3 — Strict Policy

## Strict 의 본질

> **검증 강도의 보편화 아님 — 검증의 의미 있는 강도를 모든 task 에 균질화.**

실거래를 다루는 도메인에서 무관해 보이는 task (예: daily summary) 가 환각이면
다음 단계 결정 오염으로 이어질 수 있다는 가정이 정당화 근거.

## 모든 task 에 V0-V5 적용

```yaml
# tasks/vcp_screener.contract.yaml (Strict 변종 — BR-3 도 V0-V4 강제)
task_id: vcp-screener-T03
agent: subagent:screener-vcp
output:
  path: outputs/screener/{date}/vcp.json
  pydantic_model: schemas.vcp.VCPOutput
  min_size_bytes: 200
properties:
  - "len(items) <= 50"
  - "len({i.ticker for i in items}) == len(items)"
  - "all(i.contraction_count >= 4 for i in items)"
semantic_rules: [VCP-SR-01, VCP-SR-02, VCP-SR-03]
judge:
  enabled: true   # Strict: 항상 enabled
  judge_model: qwen3-32b-local
  rubric: rubrics/vcp_quality.md
  min_pass_score: 0.70
blast_radius: BR-3
max_retries: 3
```

## Reflexion retry loop (R02-AT-A2)

```python
MAX_RETRIES = 3  # ULW I-3 활성 시 4
RETRY_BUDGET_GLOBAL = 50

def run_task_with_verification(task_id, contract, run_ctx):
    lessons = load_reflexion_lessons(task_id)
    attempt = 0
    history = []

    while attempt <= MAX_RETRIES:
        # 1) Agent 실행 (lesson 주입)
        agent_input = {
            "task_id": task_id, "contract": contract,
            "lessons_from_past": _filter_lessons_by_regime(lessons, current_regime()),
            "previous_failures": history,
        }
        out_path = run_agent(task_id, agent_input)

        # 2) 5계층 검증 (early-stop on failure)
        for verifier in (verify_existence, verify_schema, verify_properties,
                         verify_semantic, verify_judge):
            result = verifier(out_path, contract)
            if not result.passed:
                history.append({...})
                if result.escalate_hitl:
                    return TaskResult("ESCALATED_HITL", history=history)
                break
        else:
            _persist_pacs_log(task_id, result)
            return TaskResult("PASSED", attempts=attempt+1, history=history)

        # 3) Retry budget
        attempt += 1
        retries_used_global += 1
        if retries_used_global > RETRY_BUDGET_GLOBAL:
            return TaskResult("BUDGET_EXHAUSTED", history=history)

        # 4) Reflexion: 자연어 lesson 추출 + 다음 시도 prompt 에 주입
        lesson = synthesize_lesson(history[-1], current_regime())
        lessons.append(lesson)
        persist_lesson(task_id, lesson)

    return TaskResult("MAX_RETRY_EXCEEDED", history=history)
```

**`_filter_lessons_by_regime`**: R02-AT-A2 핵심 제약 — "regime change 시 과거 lesson 이 독".
- lesson 에 `regime_tag` (예: "bull-low-vol", "bear-high-vol") + `created_at` 부착.
- 90일 decay (weight ×0.5).
- Outcome-based weighting (실제 PnL 부정 시 weight ↓).

## 검증 비용 정량

### 코드 분량 (task 당 추가)
- contract.yaml: 30-80줄
- Pydantic model: 20-50줄
- Semantic rule 등록: 2-5줄
- Judge rubric: 30-80줄 markdown
- Property hypothesis test: 10-30줄
- **합계 task 당 ~100-250줄 + judge rubric**

전체 워크플로우 15 task → **검증 코드 ~1500-3700줄 + 공통 라이브러리 ~500줄**.

### 토큰 소비 증가

| 항목 | base | strict 추가 | 합계 | 증가율 |
|---|---|---|---|---|
| Generator 1회 | 4K | — | 4K | — |
| V1-V3 (코드 검증) | 0 | 0 | 0 | 0% |
| V4 judge single | 0 | ~2K | 2K | +50% |
| V4 multi×2 | 0 | ~4K | 4K | +100% |
| 평균 retry 0.6회 (실패율 40%) | 0 | ~3.6K | 3.6K | +90% |
| Reflexion lesson 추출 | 0 | 0.3K | 0.3K | +7.5% |
| **합산 (single judge + retry)** | 4K | **~6K** | **10K** | **+150%** |
| **합산 (multi judge + retry)** | 4K | **~9K** | **13K** | **+225%** |

→ Strict 보수적 추정: **+100~+250%**.

### Wall-clock impact
- V1-V3: +50-500ms/task
- V4 judge single (Qwen3-32B, RTX-4090): +8-25초/task
- Retry 평균 0.6회: +30-60초/task
- 15 task 워크플로우: **+10-25분/run** (+60-120%).

## 강점 / 한계

**강점**:
- 단일 task 실패가 downstream 오염 전 차단 (R02-EM-A7 schema rate).
- pACS 운영 drift = regime change 조기 신호 (R02-EM-A3 self-cal).
- Voyager skill silent bug 회피 (R02-AT-A2).
- BR-4 산출물 100% HITL 통과 보장.

**한계**:
- 토큰 +100~+250%: 1인 운영자에게 무겁다.
- judge bias false confidence 위험 (Liu 2023 self-preference +0.3pt).
- property/rule 불완전한 영역 V2/V3 통과 ≠ 정답 (R02-AT-A8 Goodhart).

## 반증 사례

- judge rubric "thesis ≥ 50자" KPI 화 → agent 가 50자 채워 통과 (verbosity bias).
- schema rate 99% KPI → "쉬운 schema" 로 산출 다양성 ↓.
- "all-pass" 압력 누적 → 어려운 task (변동성 높은 regime) 회피.
- **R02-AT-A2 반증**: "어제 손절 = 잘못" lesson 무비판 누적 → 다음 동일 신호 손절 회피 → 손실 확대.

→ **반드시 regime tag + 90일 decay + outcome-based weighting**.

## 권장 (Phase 3 시나리오)

Full-Defensive 시나리오에 적용. Balanced 는 Risk-proportional 으로 BR-4/5 만.
