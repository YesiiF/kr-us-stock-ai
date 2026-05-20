---
id: R03-VQ-A6-judge-bias-controls
round: 3
teammate: VQ
axis_id: A6
axis_name: Judge bias 통제 + 로컬 Qwen3 대안 (V4 layer 안전 운영)
canonical_axis: judge-bias-controls
kind: digest
extracted_from: R03-VQ-full
extracts_sections: ["Branch 4.1 §V4 (Judge — LLM-as-Judge / pACS) §Bias 통제"]
tradeoffs:
  - "Multi-judge family 분리 (VRAM ↑) vs Single judge (self-preference bias)"
  - "Claude API judge [LOCAL-BLOCKED] vs Qwen3 local [LOCAL-OK]"
choices_count: 4  # 4 bias 종류
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  LLM-as-judge 의 4가지 bias 가 어떻게 통제되나. 로컬 Qwen3 가 Claude API
  judge 를 대체 가능한가.
sources: []
linked: [R03-VQ-full, R03-VQ-A1-verification-layers, R02-EM-A3-llm-judge, R02-LM-A4-tool-calling-paradigms]
saas_flag: false
notes: |
  R02-EM-A3 §Bias 4 종을 본 도메인 그대로 적용. Qwen3-32B 로컬 = [LOCAL-OK]
  대안 — VRAM 한계 (multi-judge 직렬화).
---

# VQ A6 — Judge Bias Controls

## 4가지 bias (R02-EM-A3)

### 1. Self-preference (Liu 2023)
- Generator (Claude) ≠ Judge family (Qwen3) — **family 분리 의무**.
- Same-family self-judge → +0.3pt 자기 편향.

### 2. Position bias (Wang 2023)
- Pairwise judge 시 첫 번째 옵션 선호 경향.
- → **양방향 swap** 강제: A→B 평가 + B→A 평가 동시.

### 3. Length bias (Saito 2023)
- 긴 답변 선호 경향.
- → Rubric 명문화: "length must not affect score" + **length-normalized** scoring.

### 4. False agreement (Multi-judge κ)
- Same-family multi-judge → 같은 bias 공유 → 가짜 합의.
- → **Multi-family 의무**: Qwen3 + Llama3.1, never Qwen3 ×2.
- κ < 0.4 시 HITL escalation.

## Bias 통제 코드 패턴

```python
def verify_judge(parsed, contract, run_ctx):
    if not contract.get("judge", {}).get("enabled", False):
        return VerifyResult(passed=True, layer="V4", skipped=True)

    rubric = Path(contract["judge"]["rubric"]).read_text()
    judge_model = contract["judge"]["judge_model"]  # qwen3-32b-local
    min_pass = contract["judge"]["min_pass_score"]

    judge_input = {
        "rubric": rubric, "task_id": contract["task_id"],
        "output": parsed.model_dump(),
        "scoring": "G-Eval form-filling, output JSON only",
    }
    raw = call_local_llm(judge_model, system="judge",
                         messages=[judge_input], temperature=0)
    score_doc = json.loads(raw)
    score = score_doc["overall"]
    pacs = score_doc.get("pacs", {})
    pacs_min = min(pacs.values()) if pacs else None

    # Multi-judge (옵션) — Cohen κ 로 false agreement 탐지
    if contract["judge"].get("multi", False):
        scores = [score]
        for jm in contract["judge"]["multi_models"]:  # different family
            r = json.loads(call_local_llm(jm, ...))
            scores.append(r["overall"])
        agreement = cohen_kappa_binary(scores, threshold=min_pass)
        if agreement < 0.4:
            return fail(layer="V4", reason=f"multi-judge κ={agreement:.2f} < 0.4",
                        escalate_hitl=True)

    if score < min_pass:
        return fail(layer="V4", reason=f"score {score:.2f} < {min_pass}",
                    fix_hint=_format_judge_fix_hint(score_doc))
    if pacs_min is not None and pacs_min < 50:
        return fail(layer="V4", reason=f"pACS RED (min={pacs_min})",
                    fix_hint=score_doc["pre_mortem"])
    return pass(score=score, pacs=pacs)
```

## Judge model 선택지

| Judge | LOCAL | 비용 | Bias 통제 |
|---|---|---|---|
| Claude Sonnet / Opus | [LOCAL-BLOCKED] + [SaaS-FLAG] | API 토큰 | Generator 와 family 동일 시 self-preference |
| **Qwen3-32B local (Ollama)** | **[LOCAL-OK]** | 전기·VRAM | Anthropic-family 와 분리 → self-preference 회피 |
| Llama 3.1 70B local | [LOCAL-OK] | 전기·VRAM | Multi-judge 2번째 family 권장 |
| Mixtral 8×22B local | [LOCAL-OK] | VRAM 큰 | Multi-judge 3번째 옵션 |
| Voyage voyage-3-large | [LOCAL-BLOCKED] | API | (embedding 용도 별도) |

## VRAM 제약 (실제 운영)

| 구성 | VRAM | Multi-judge 동시 |
|---|---|---|
| RTX-4090 24GB | Qwen3-32B 4-bit 가능 | **직렬화 필수** (한 모델씩 swap) |
| A100 40GB | Qwen3-32B 8-bit + Llama 3.1 70B 4-bit | 동시 1+1 |
| H100 80GB | Qwen3-32B + Llama 3.1 70B 둘 다 8-bit | 동시 2 |

→ 본 PRD (RTX-4090 가정) 는 **multi-judge 시 직렬화** — sampling judge 가
직렬화 비용 흡수 가능.

## Bias 통제 보조 기법

| 기법 | 적용 |
|---|---|
| Generator-Judge family 분리 | 자동 (Claude generator + Qwen3 judge) |
| Pairwise swap | rubric 에 "evaluate both orderings" 명문화 |
| Length normalization | rubric "score not influenced by length" + post-process |
| Multi-judge κ | BR-4/5 task 의무, κ < 0.4 → HITL |
| Verbalized confidence vs logprob | logprob 가 ECE 0.08 (verbalized 0.16) — logprob 권장 |
| Process supervision (R02-AT-A8) | 단계별 reasoning trace 평가 |

## 본 PRD 권장 (PRD §8/§13 입력)

- V4 default judge = Qwen3-32B local (Anthropic generator 와 family 분리).
- Multi-judge (Qwen3 + Llama3.1) = BR-4/5 task 의무.
- Cohen κ < 0.4 → HITL escalation 자동.
- Rubric 에 4 bias 통제 명문화 (length, position, family, multi).
- VRAM 24GB 가정: Multi-judge 직렬화 + sampling rate 조정.
- Confidence 측정: logprob > verbalized (ECE 0.08 vs 0.16).
