---
id: R02-EM-A1-agent-benchmarks
round: 2
teammate: EM
axis_id: A1
axis_name: 에이전트 벤치마크 (AgentBench/GAIA/SWE-bench/τ-bench/WebArena/GPQA/MMLU-Pro)
canonical_axis: agent-benchmarks
kind: digest
created_at: 2026-05-17
source_question: |
  AgentBench (Liu 2023) / GAIA (Mialon 2023) / SWE-bench Verified (Jimenez 2023) / τ-bench (Yao 2024) /
  WebArena (Zhou 2023) / GPQA / MMLU-Pro. 일반 한계 (contamination·Goodhart).
sources:
  - https://arxiv.org/abs/2308.03688 (AgentBench, ICLR 2024)
  - https://arxiv.org/abs/2311.12983 (GAIA, ICLR 2024)
  - https://arxiv.org/abs/2310.06770 (SWE-bench)
  - https://arxiv.org/abs/2406.12045 (τ-bench, Sierra 2024)
  - https://arxiv.org/abs/2307.13854 (WebArena)
  - https://arxiv.org/abs/2311.12022 (GPQA)
  - https://arxiv.org/abs/2406.01574 (MMLU-Pro)
linked:
  - R02-EM-full
extracted_from: R02-EM-full
extracts_sections: ["§A 에이전트 벤치마크"]
tradeoffs:
  - "표준 benchmark = 필요조건만 (충분조건 아님). 도메인 외삽 · contamination 위험"
choices_count: 7  # AgentBench/GAIA/SWE-bench/τ-bench/WebArena/GPQA/MMLU-Pro
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  **τ-bench (Sierra 2024)** = 본 시스템 ANCHOR 준수 평가에 가장 가까움. 5/5 적합.
  Sonnet 3.5 retail pass^k: pass^1 81%, pass^4 49% → 4회 중 1회만 일관. 자동화 시스템에 치명적.
  → τ-bench를 **금융 policy domain으로 fork 권장**.
---

# R02-EM-A1: 에이전트 벤치마크

## 7 벤치마크

| 벤치마크 | 원저자/연도 | 1인 운영자 적합성 | 비고 |
|---|---|---|---|
| **AgentBench** (8 환경) | Liu et al. ICLR 2024 (2308.03688) | 2 | 도메인 외삽 약함, contamination 위험 |
| **GAIA** (3-tier 466q) | Mialon et al. ICLR 2024 (2311.12983) | 2 | L3 GPT-4 14.6% vs 사람 92% |
| **SWE-bench Verified** | Jimenez et al. ICLR 2024 (2310.06770) | 3 | Claude 3.5 Sonnet 49% — 절반 실패 |
| **τ-bench** (tool-agent-user) | Yao et al. 2406.12045 (Sierra 2024) | **5** | pass^k 일관성 metric, ANCHOR 준수 평가 |
| WebArena | Zhou et al. ICLR 2024 (2307.13854) | 1 | broker API 사용 시 불필요 |
| GPQA / MMLU-Pro | Rein 2311.12022 / Wang 2406.01574 | 1 | 모델 선정 sanity |
| **일반 한계** | Sainz EMNLP 2023 / Goodhart 1975 / METR 2024 | 5 (인식) | 필요조건만, 충분조건 아님 |

## 6-field

**작동 원리**:
- AgentBench: 8 환경 가중평균 score.
- GAIA: L1/L2/L3 난이도 466 questions, exact match.
- SWE-bench Verified: GitHub Python issue → patch → unit test (OpenAI 사람 검증 500 subset).
- **τ-bench: tool-agent-user 3자 + Domain(retail, airline) policy. Pass^k = k회 반복 모두 성공**.
- WebArena: 웹사이트 클론 위 자연어 task.
- GPQA: 198 graduate science. MMLU-Pro: 12k reasoning 강화.

**전제 조건**: Docker 환경 컨테이너, dataset, scorer, LLM API/local.

**트레이드오프**:
- 5.A: 표준 benchmark 통과를 모델 선정 게이트 (필요조건).
- 5.B: 정적 dataset이라 운영 중 재실행 무의미 (τ-bench 제외).

**한계**:
- AgentBench: GPT-4 OS 환경 42.4%이나 실제 sysadmin 더 낮음 (inflation).
- GAIA: 정답 deterministic, trading stochastic과 mismatch.
- SWE-bench: Python 한정, lookahead bias 같은 의미적 정확성 unit test 못 잡음.
- **τ-bench pass^4 49%** → 4회 중 1회만 일관 (자동화 시스템 치명).
- GPQA GPT-4o 53.6% → 거시경제 reasoning 위임 한계.
- Contamination: LLM 학습 시점 이후 답이 학습셋 유입 가능.

**반증/실패**: MMLU 95% 모델이 자체 백테스트에서 60% 미만 실현 (Pham et al. 2024 LLM in Finance survey). Goodhart's Law.

**로컬 실행 태그**: 대부분 [LOCAL-OK] (Docker + dataset). LLM 호출은 [LOCAL-PARTIAL].

## PRD 함의

- **τ-bench를 금융 policy domain으로 fork** — 본 시스템 ANCHOR(예: 한 종목 5% 한도) 일관성 평가의 가장 적합한 방법.
- SWE-bench Verified는 PR 회귀 게이트로 응용 (자동 신호 로직 패치 위험 인지).
- GAIA/AgentBench/WebArena = 모델 선정 단계, 운영 중 재실행 무의미.
- "필요조건만, 충분조건 아님" — 도메인 specific eval로 보완 필수.

## Sources

- https://arxiv.org/abs/2406.12045 (τ-bench)
- https://arxiv.org/abs/2310.06770 (SWE-bench)
- METR blog 2024 "Why your benchmark score is a lie"
