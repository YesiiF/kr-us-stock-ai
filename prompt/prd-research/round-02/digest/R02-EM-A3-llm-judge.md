---
id: R02-EM-A3-llm-judge
round: 2
teammate: EM
axis_id: A3
axis_name: LLM-as-Judge (G-Eval / Pairwise vs Absolute / Self-calibration(pACS) / Bias / Multi-judge)
canonical_axis: llm-as-judge
kind: digest
created_at: 2026-05-17
source_question: |
  G-Eval (Liu 2023) / Pairwise vs Absolute scoring (Zheng NeurIPS 2023) / Self-rated calibration (Tian 2023) /
  Judge bias 카탈로그 (Panickssery 2024) / Multi-judge Cohen κ.
sources:
  - https://arxiv.org/abs/2303.16634 (G-Eval, EMNLP 2023)
  - https://arxiv.org/abs/2404.13076 (self-preference bias)
  - https://arxiv.org/abs/2306.05685 (MT-Bench Pairwise, NeurIPS 2023)
  - https://arxiv.org/abs/2305.17926 (position bias)
  - https://arxiv.org/abs/2305.14975 (verbalized calibration, Tian 2023)
  - Cohen 1960 / Krippendorff 2018
  - https://arxiv.org/abs/2406.12624 (Thakur Judging the Judges)
linked:
  - R02-EM-full
  - R02-EM-A8-user-trust-metrics  # Brier·calibration
extracted_from: R02-EM-full
extracts_sections: ["§C LLM-as-Judge"]
tradeoffs:
  - "Pairwise (안정적, O(n²)) vs Absolute (절대 기준)"
  - "Single judge (저비용, self-preference) vs Multi-judge (Cohen κ, n× 비용)"
choices_count: 5  # G-Eval / Pairwise vs Absolute / Self-cal / Bias / Multi-judge
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Self-preference bias: GPT-4 evaluator가 GPT-4 출력을 평균 0.3 point 더 높게 (Liu 2023).
  Position bias: GPT-4 judge가 첫 번째 위치 답 60%+ 선호 (Wang 2023) — 양방향 swap 필수.
  Tian 2023: verbalized confidence ECE ≈ 0.16, logprob ECE ≈ 0.08.
  pACS (Process Accountability Confidence Score) 적용도 5/5 — 본 시스템에 이미 내재화, 신뢰 형성의 중심축.
---

# R02-EM-A3: LLM-as-Judge

## 5 영역

| 영역 | 원저자/연도 | 적용도 | 핵심 |
|---|---|---|---|
| **G-Eval** | Liu et al. EMNLP 2023 (2303.16634) | 4 | CoT + form-filling + logprob 가중 |
| **Pairwise vs Absolute** | Zheng et al. NeurIPS 2023 (2306.05685) | 4 | Pairwise 안정, O(n²) 비용 |
| **Self-calibration (pACS)** | Tian et al. EMNLP 2023 (2305.14975) / Brier 1950 | **5** | 신뢰 형성 중심축, 운영 drift 조기 신호 |
| **Judge Bias** | Panickssery 2404.13076 / Wang 2305.17926 / Saito 2310.10076 | 5 (인식) | self-preference / length / position / verbosity / formatting |
| **Multi-judge** (Cohen κ / Krippendorff α) | Cohen 1960 / Thakur 2406.12624 (2024) | 3 | 다중 family judge, 비용 |

## 6-field

**작동 원리**:
- G-Eval: CoT prompt + form-filling + token probability 가중. Likert × logprob = 연속값.
- Pairwise: A vs B 비교 (Chatbot Arena lmarena.ai). Absolute: Likert 1-5.
- Self-calibration: agent가 출력과 동시에 자신감 점수 산출 → 실제 정확도 비교 (calibration plot, ECE).
- Bias: self-preference / length / position / verbosity / formatting.
- Multi-judge: 다중 LLM 동시 평가 → κ < 0.4 약함, 0.4-0.6 보통, 0.6-0.8 강함.

**전제 조건**: G-Eval logprob 접근 (Claude 미공개 → workaround sampling). Pairwise 비교 쌍. Self-cal는 ground truth.

**트레이드오프**:
- 5.A: 사전 평가 자동화·재현성. Judge 신뢰성 사전 검증.
- 5.B: 운영 sample 일부 + drift 탐지. Multi-judge disagree → 사람 review.

**한계**:
- G-Eval Logprob 미제공 시 정확도 ↓. Self-preference bias.
- Pairwise position bias 60%+ → 양방향 swap 필수, O(n²) 비용.
- Self-cal: LLM 일반적 overconfident. Verbalized < logprob (Tian 2023: ECE 0.16 vs 0.08).
- 길이 +30% 답을 64% 선호 (Saito 2023 verbosity bias).
- Multi-judge: 모델 간 correlation 높으면 false agreement.

**반증/실패**:
- Liu 2023: GPT-4 judge가 GPT-4 출력을 +0.3 point.
- Wang 2023: position bias 60%+.
- GPT-4·Claude judge가 동일 학습 분포 영향으로 false agreement.

**로컬 실행 태그**: G-Eval [LOCAL-PARTIAL] (Ollama logprob 가능). Multi-judge [LOCAL-PARTIAL] (다중 API 비용). 나머지 [LOCAL-OK].

## PRD 함의

- **pACS 운영 중 calibration drift = regime change 조기 신호**. 본 시스템 신뢰 형성의 중심축.
- **다른 family judge 혼용 의무화** (self-preference 회피).
- Pairwise는 양방향 swap 필수.
- Brier score ≤ 0.20 L1→L2 게이트 (다음 axis 참조).

## Sources

- https://arxiv.org/abs/2303.16634
- https://arxiv.org/abs/2305.14975
- https://arxiv.org/abs/2404.13076
