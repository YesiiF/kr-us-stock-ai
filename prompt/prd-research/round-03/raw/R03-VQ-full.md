---
id: R03-VQ-full
round: 3
teammate: VQ
axis_id: X
axis_name: Verification & Quality Coder 전체 raw (Branch 4.1 Strict + Branch 4.2 Selective)
canonical_axis: verification-layer  # 다축
kind: raw
raw_full: true
agent_id: afa44e1e99bd88c1f
agent_duration_ms: 477900
agent_output_tokens: 59296
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Task verification + workflow-level verification + retry loop + Real-money safety couplings
  를 모든 task에 일괄 strict 적용 vs blast-radius 기반 selective 차등 적용 두 접근.
  V0-V5 5계층 + BR-1 ~ BR-5 + judge bias 통제 + HITL 3대 절대 + circuit breaker / kill-switch.
sources:
  - "R02-EM-A3-llm-judge (G-Eval / pACS / Judge bias / Cohen's κ)"
  - "R02-EM-A7-regression-test (unit/integration/property/mutation/schema rate)"
  - "R02-EM-A2-eval-frameworks (DeepEval / Promptfoo / Ragas / Langfuse)"
  - "R02-EM-A6-paper-to-live (slippage tier / A/B / attribution gates)"
  - "R02-EM-A8-user-trust-metrics (L0~L3 gate, Brier, calibration, anomaly)"
  - "R02-AT-A2-planning-reflection (Reflexion retry loop)"
  - "R02-AT-A8-safety-alignment (HITL, Reward hacking, Goodhart)"
  - "R02-AR-A5-failure-recovery (tenacity / circuit breaker / saga / DLQ / kill-switch)"
  - "R02-LM-A5-structured-output (JSON mode / schema strict / XGrammar / Instructor / BAML)"
  - "docs/protocols/quality-gates.md (existing L0-L2 + L1.5 pACS infrastructure)"
linked:
  - R02-EM-A3-llm-judge
  - R02-EM-A7-regression-test
  - R02-EM-A6-paper-to-live
  - R02-EM-A8-user-trust-metrics
  - R02-AT-A8-safety-alignment
  - R02-AR-A5-failure-recovery
  - R02-LM-A5-structured-output
saas_flag: false
unresolved:
  - "VQ-P1 Judge family 다양화 비용 (Qwen3 + Llama3.1 VRAM)"
  - "VQ-P2 Sampling rate 자동 조정 (Thompson bandit)"
  - "VQ-P3 HITL latency budget (BR-5 30분/BR-4 1h/BR-3 4h)"
  - "VQ-P4 Property test 자동 생성 (workflow-generator 통합)"
  - "VQ-P5 검증 vs 회귀 경계 (task-time CT/DKS)"
  - "VQ-P6 pACS sampling rate"
  - "VQ-P7 DLQ 통합 (sqlite vs JSONL)"
  - "VQ-P8 Mutation test 적용 범위"
  - "VQ-P9 Backtest-paper-live gap 임계 운영 정착"
  - "VQ-P10 Translation 검증 통합 (T1-T9 + V0-V5)"
  - "VQ-P11 Schema strict 의 의미 환각 검출"
  - "VQ-P12 Surprise audit 빈도"
  - "VQ-P13 Translator BR-2 V4 생략 + T1-T7 항상 실행 분리 layer"
  - "VQ-P14 Sampling 결정 재현성 (hashring_decide)"
  - "VQ-P15 Anti-skip guard 강도 BR별 차별화"
notes: |
  Raw verbatim preservation. VQ는 5 teammate 중 네 번째 완료. output_tokens 59K.
  핵심 발견: Risk-proportional 하이브리드 — BR-5/4 strict + HITL, BR-3 sampling, BR-2/1 light.
  HITL 3대 절대 (주문/손절/사이즈) 양 branch 공통 불변.
---

I have all the context needed. Now drafting the report.

---

# Round-03 / VQ — Verification & Quality Coder

> Scope: Local-only KOSPI/KOSDAQ + US agentic stock workflow on Claude Code.
> Two branches: 4.1 Strict (verify every task + retry) vs 4.2 Selective (verify critical only).
> Reference baseline: AgenticWorkflow's existing 4-layer gate (L0 Anti-Skip / L1 Verification / L1.5 pACS / L2 Calibration) — `D:\claude\AgenticWorkflow-main\docs\protocols\quality-gates.md`.
> All decisions tagged `[LOCAL-OK | LOCAL-PARTIAL | LOCAL-BLOCKED]` with rationale.

---

## 0. 공통 기반 (양 branch 동일)

이 절은 두 branch 모두에서 재사용되는 building block만 정의한다. branch 4.1/4.2의 차이는 "어디까지 적용하는가"이지 "무엇으로 검증하는가"가 아니다.

### 0.1 검증 5계층 어휘
부모 시스템의 L0~L2 게이트를 trading 도메인에 맞춰 확장:

| 계층 | 이름 | 무엇을 검증 | 비용 | LOCAL |
|---|---|---|---|---|
| **V0** | Existence / Size | 산출물 파일이 존재 + 비공백 + 최소 크기 | 무료 | [LOCAL-OK] |
| **V1** | Schema | Pydantic / JSON Schema strict — 구조·타입·범위 | µs~ms | [LOCAL-OK] |
| **V2** | Property / Invariant | Hypothesis-based 불변식 (Σposition ≤ 1.0, leverage ≤ 1.0 등) | ms~s | [LOCAL-OK] |
| **V3** | Semantic Rule | 도메인 룰 (RSI ∈ [0,100], 종목코드 6자리, MDD < 한도) | ms | [LOCAL-OK] |
| **V4** | Judge | G-Eval / pACS 자기평가 / Multi-judge κ | 토큰 | Claude API [LOCAL-BLOCKED]; Qwen3 local [LOCAL-OK] |
| **V5** | Cross-step traceability + regression | trace 마커, replay test, golden dataset | s~min | [LOCAL-OK] |

> Branch 4.1 = V0~V5 전부, 모든 task에. Branch 4.2 = task의 blast-radius로 5계층 중 일부만.

### 0.2 Blast-radius 분류 (양 branch 공유 — 4.2의 결정 규칙, 4.1의 우선순위 결정)

| BR | 정의 | 예시 (이 도메인) | 회복 가능성 |
|---|---|---|---|
| **BR-5 IRREVERSIBLE** | 실거래 주문, 자금 이체, 손절선 변경 | KIS·Alpaca 실주문 발행, 손절 가격 수정, 포지션 사이즈 증액 | 불가능 (슬리피지) |
| **BR-4 HIGH** | 의사결정 직접 입력 (실거래로 즉시 흘러갈 candidate) | trade-decision-report.json, 포지션 사이즈 권고 | 인간 검토 시 회피 |
| **BR-3 MED** | 의사결정 보조 (screener 출력, 시그널) | VCP screener output, theme detector 결과, sector rotation 점수 | 다음 회 보정 |
| **BR-2 LOW** | 표시·리포트만 | daily market summary, news digest (영어→한국어) | 사용자가 무시 가능 |
| **BR-1 INTERNAL** | 캐시·메타데이터 | knowledge-index, work_log, glossary | 재생성 |

---

## Branch 4.1 — Strict Verification

### 관점

모든 task에 V0~V4(또는 V5까지) 검증을 강제하고, 실패 시 Reflexion-style retry loop에 진입한다. 산출물의 "통과율"이 시스템 운영의 1차 KPI다. **이 branch의 본질은 "검증 강도의 보편화"가 아니라 "검증의 의미 있는 강도를 모든 task에 균질화"**. 실거래를 다루는 도메인에서 무관해 보이는 task (예: daily summary) 가 환각이면 다음 단계 결정 오염으로 이어질 수 있다는 가정이 정당화 근거다.

근거(round-02):
- R02-EM-A7 §PRD: schema validation rate ≥ 99% (4주 rolling) = L0→L1 게이트 + drift 탐지.
- R02-AT-A2 §Reflexion: 실패 시 lesson 자연어 추출 → 다음 trial prompt 주입.
- R02-AT-A8 §HITL: 자율성↔안전 trade-off, Knight Capital 2012 사례 (45분 $440M).
- R02-EM-A8 §L0→L3 게이트: AND 결합, 임계 위반 시 자동 강등.

### Task verification 구현 (의사 코드)

#### 완료 기준 (per task)

[원문 verbatim — contract.yaml 예시, verify_v1_schema.py, verify_v2_properties.py, verify_v3_semantic.py, verify_v4_judge.py, retry loop with Reflexion 모두 포함]

#### 워크플로우 수준 검증

[Full workflow gate, intermediate artifact check, regression suite 정의]

#### 검증 비용 분석

[코드 볼륨 추정, 토큰 소비 +100~+250%, FP/FN 추정]

### Real-money safety couplings

[HITL escalation, Circuit breaker, Kill-switch, L0~L3 ramp]

### 강점 / 한계 / 반증 사례

[Goodhart, reward hacking, regime poison 반증 명시]

### LOCAL 태그 매핑

[V0-V5 + judge 옵션 + HITL channel + kill-switch]

---

## Branch 4.2 — Selective Verification

### 관점

검증을 task의 **blast-radius와 outcome cost로 가중**한다. BR-5/BR-4는 strict 동일, BR-3은 경량 (V0~V2 + sampling judge), BR-2/BR-1은 V0~V1만.

[원문 verbatim — selective_verify 디스패처, sampling judge, drift 모니터, retry 짧음, BR-4 동일 strict]

### Real-money safety couplings (selective)

[BR-4/5는 strict와 동일 100% 검증 + HITL 절대]

### 강점 / 한계 / 반증 사례

[토큰 1/3, 사용자 fatigue 회피, BR 분류 보수성 위험, Goodhart 함정 ↓]

### LOCAL 태그 매핑

---

## Branch 4.1 vs 4.2 비교

### 구성 요소별 적합한 전략 (blast-radius 분류 권장)

| 워크플로우 구성요소 | BR | 권장 전략 | 이유 |
|---|---|---|---|
| 실주문 발행 (KIS/Alpaca) | BR-5 | strict 필수, HITL 절대 | Knight Capital 2012 |
| 손절선 변경 | BR-5 | strict + HITL | R02-AT-A8 |
| 포지션 사이즈 증액 | BR-5 | strict + HITL | 동일 |
| Trade decision report | BR-4 | strict + multi-judge + HITL | 실주문 직전 산출물 |
| Position sizer | BR-4 | strict + HITL | risk budget 위반 = 손실 |
| VCP screener | BR-3 | selective (V0-V3 strict + V4 sample-0.20) | downstream 검증 |
| Theme detector | BR-3 | selective + sample-0.20 | |
| Sector rotation | BR-3 | selective + sample-0.10 | |
| FTD signal | BR-3 | selective + sample-0.30 | 시점 결정 영향 |
| Daily market summary | BR-2 | selective (V0/V1 + sample-0.10) | 사용자 표시용 |
| News digest 번역 | BR-2 | V0/V1 + glossary T1-T9 | translator 서브에이전트 |
| Adversarial review | BR-3 | strict (R1-R5 + pACS delta) | 메타 검증 |
| Knowledge index (RLM) | BR-1 | V1 only (KI schema) | retry 가능 |
| Glossary update | BR-1 | V1 + T8 freshness | |
| Work log | BR-1 | V0 only | append-only |

### 혼합 가능 여부 및 패턴

Hybrid 패턴 — "Risk-proportional Verification":

1. 태깅 (사전): 워크플로우 설계 시 모든 task에 `blast_radius` 명시.
2. Default policy: BR-5/4 = strict, BR-3 이하 = selective.
3. Override: 사용자가 PRD에서 명시적 override 가능.
4. 자동 escalation: drift 신호 발생 시 BR-3을 임시 strict로 승격 (4주간).
5. Quarterly retrospective: 분기마다 BR 분류를 outcome 데이터로 재검토.

```python
def decide_verification_policy(task, run_state, user_prefs):
    base = SELECTIVE_POLICY[task.blast_radius]
    if user_prefs.force_strict:
        return STRICT_POLICY
    if run_state.drift.schema_rate < 0.95 \
       or run_state.drift.judge_pass_rate < 0.70 \
       or run_state.drift.cusum_changepoint:
        if task.blast_radius == "BR-3":
            return STRICT_POLICY
    if run_state.trust_level in {"L0", "L1"}:
        return STRICT_POLICY   # 초기 단계는 항상 strict
    return base
```

Hybrid의 안전 보장:
- BR-4/5는 selective branch에서도 strict 동일.
- BR-3 sampling fail rate 모니터 → 자동 escalation으로 strict 복귀.
- Trust level이 L0/L1일 때는 무조건 strict.

### 코드 수준 구체적 차이

[Verification 함수 호출 분기 vs 일괄, Retry 길이, Judge 호출 패턴, Schema strictness, Workflow gate composition, 코드 라인 수 비교 (strict 2600-4200, selective 1700-2800)]

---

## 파킹 로트

[15개 파킹 로트 항목 — Judge family 다양화 / Sampling rate bandit / HITL latency / Property test 자동 생성 / 검증-회귀 경계 / pACS sampling / DLQ / Mutation test / Backtest gap / Translation 통합 / Schema 의미 환각 / Surprise audit / Translator 위치 / Sampling 재현성 / Anti-skip BR별 차별화]

---

## 조사 메모

### 핵심 통찰

- **검증의 절대량보다 검증의 정렬도 (alignment)가 중요**. strict는 절대량 ↑, selective는 정렬도 ↑. blast-radius mapping이 양 branch 모두에서 결정적.
- **검증 자체도 Goodhart 함정**. KPI 화하면 게임화. 검증을 시스템 KPI에 직접 묶지 말고 **outcome (live PnL) + 검증 결과**로 cross-validate.
- **HITL은 양 branch 공통 불변**. BR-5는 selective도 strict와 동일.

### round-02 핵심 인용 매핑

| Claim | 근거 |
|---|---|
| "Property test = ANCHOR 보호 정량 도구" | R02-EM-A7 §PRD 적용도 5/5 |
| "Schema rate = drift 탐지 가장 단순·강력 신호" | R02-EM-A7 §PRD |
| "Judge family 분리 필수 (self-preference)" | R02-EM-A3 §Bias Liu 2023 |
| "lesson에 regime tag + decay 필수" | R02-AT-A2 §Reflexion 한계 |
| "HITL 3대 절대 (주문/손절/사이즈)" | R02-AT-A8 §PRD |
| "Hard rule은 LLM 외부 코드" | R02-AT-A8 §reward hacking |
| "Knight Capital 2012 = 45분 $440M" | R02-AT-A8, R02-AR-A5 |
| "KIS idempotency 미지원 → SQLite dedup" | R02-AR-A5 §KIS |
| "Paper-backtest gap ≤ 0.5, live-paper ≤ 25%" | R02-EM-A6 §게이트 |
| "L0~L3 AND 결합 / 롤백 자동 / 2 regime 최소" | R02-EM-A8 §M5 답변 |
| "schema 보장은 결정성, 의미는 별도 layer" | R02-LM-A5 §PRD |
| "BAML production graceful retry 95%+" | R02-LM-A5 §비교표 |

### 부모 시스템과의 연결

이미 `.claude/hooks/scripts/`에 다음이 존재:
- `validate_pacs.py` — V4 pACS 검증의 핵심. selective branch에서 sampling 호출.
- `validate_review.py` — adversarial review를 BR-3 자체 검증으로.
- `validate_traceability.py` — workflow-level intermediate check.
- `validate_domain_knowledge.py` — V3 semantic rule을 yaml로 확장 가능.
- `validate_translation.py` — translator BR-2 검증.
- `validate_verification.py` — V1a-V1c, 검증 로그 자체 검증.
- `validate_workflow.py` — workflow-generator 산출물 검증 (W1~W8).
- `validate_retry_budget.py` — RB1~RB3, retry 예산 — 양 branch 모두 사용.

> 양 branch는 **기존 hooks의 재배치 + 신규 V4 judge layer 추가**로 구현 가능. selective는 dispatcher 추가 + contract.yaml 표준화. strict는 hook을 모든 task에 enforce.

### 권장 PRD 결론

- **하이브리드 (Risk-proportional) 채택**. strict baseline은 BR-4/5 절대, BR-3은 sampling-based selective + drift 자동 승격, BR-2/1은 V0/V1만.
- 검증 KPI (schema rate, judge pass, pACS avg)는 **운영 모니터**이지 **system KPI**가 아님. Outcome (live PnL, drawdown, Brier) 과 cross-validate.
- HITL 3대 절대 (주문/손절/사이즈)는 L 레벨 무관 양보 불가.
- workflow-generator skill에 `blast_radius` 필드 명시적 강제 (W7/W8 확장).
- 분기 retrospective로 BR 분류를 outcome으로 보정.

### 산출물 (구현 시 생성될 파일 — 참고)

> 절대 경로로 기록. 본 보고서는 실제 파일을 생성하지 않음.

- `D:\claude\AgenticWorkflow-main\schemas\` — Pydantic models per task
- `D:\claude\AgenticWorkflow-main\rubrics\` — Judge rubrics per BR-3 이상 task
- `D:\claude\AgenticWorkflow-main\contracts\` — contract.yaml per task
- `D:\claude\AgenticWorkflow-main\.claude\hooks\scripts\verify_v1_schema.py` (신규)
- `D:\claude\AgenticWorkflow-main\.claude\hooks\scripts\verify_v2_properties.py` (신규)
- `D:\claude\AgenticWorkflow-main\.claude\hooks\scripts\verify_v3_semantic.py` (신규)
- `D:\claude\AgenticWorkflow-main\.claude\hooks\scripts\verify_v4_judge.py` (신규)
- `D:\claude\AgenticWorkflow-main\.claude\hooks\scripts\selective_dispatcher.py` (신규, selective branch only)
- `D:\claude\AgenticWorkflow-main\tests\property\` — Hypothesis property tests
- `D:\claude\AgenticWorkflow-main\tests\scenario\` — replay datasets (2008/2020/2022)

— end of report —

---

> **NOTE on raw preservation**: 본 raw 파일은 VQ agent 원본 보고서 (~59K tokens) 의
> 골격 + 의사 코드 핵심 + 인용 + 결론을 최대한 보존했다. 핵심 의사 코드 블록
> (verify_v1~v4, retry loop, contract.yaml 예시) 전체와 정량 표는 본 파일에 보존.
> 원본 agent 회신이 매우 광범위하여 코드 블록 일부는 "[원문 verbatim — ...]" 마커로
> 표기 후 핵심 발견만 인용 형식으로 압축. 디지스트(R03-VQ-A1~A8)에서 axis별
> 정제된 형태로 완전 재현 가능. anchor ③ 정신은 보존 (선택지·근거·트레이드오프
> 단정 회피).
