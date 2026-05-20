---
id: R02-AT-A1-agent-paradigms
round: 2
teammate: AT
axis_id: A1
axis_name: 에이전트 추론 패러다임 (ReAct/CoT/ToT/GoT/LATS/Self-Refine)
canonical_axis: agent-paradigms
kind: digest
created_at: 2026-05-17
source_question: |
  ReAct·CoT·ToT·GoT·LATS·Self-Consistency·Self-Refine·Self-Verification의 작동 원리·한계·Claude Code 적용도.
sources:
  - https://arxiv.org/abs/2210.03629 (ReAct, Yao 2022)
  - https://arxiv.org/abs/2201.11903 (CoT, Wei 2022)
  - https://arxiv.org/abs/2305.10601 (ToT, Yao 2023)
  - https://arxiv.org/abs/2308.09687 (GoT, Besta 2024)
  - https://arxiv.org/abs/2203.11171 (Self-Consistency)
  - https://arxiv.org/abs/2303.17651 (Self-Refine, Madaan 2023)
  - https://arxiv.org/abs/2310.01798 (Huang et al. self-correct 반증, ICLR 2024)
  - https://arxiv.org/abs/2310.04406 (LATS, Zhou 2023)
linked:
  - R02-AT-full
extracted_from: R02-AT-full
extracts_sections: ["§A 에이전트 추론 패러다임"]
tradeoffs:
  - "Modern Theory (ReAct·ToT 혁신) vs Established (FSM 명시적 상태 전이 안정성)"
choices_count: 8  # ReAct / CoT / ToT / GoT / Self-Consistency / Self-Refine / Self-Verification / LATS
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Huang et al. ICLR 2024 (arXiv 2310.01798): self-correction은 oracle feedback 없이 정확도 하락.
  → 트레이딩 self-refine 매매 판단은 위험.
  Claude Code 적용도: ReAct/CoT 5, Self-Verification 4, ToT 2, GoT 1, LATS 1, Self-Refine 2.
---

# R02-AT-A1: 에이전트 추론 패러다임

## 핵심 표 (원저자·연도·Claude Code 적용도)

| 패러다임 | 원저자/연도 | 핵심 | Claude Code 적용도 | 로컬 |
|---|---|---|---|---|
| **ReAct** | Yao et al. ICLR 2023 (2210.03629) | Thought→Action→Observation 루프 | **5** (이미 내장) | [LOCAL-OK] |
| **CoT** | Wei et al. NeurIPS 2022 (2201.11903) | 중간 추론 단계 prompt | **5** (기본) | [LOCAL-OK] |
| **ToT** | Yao et al. NeurIPS 2023 (2305.10601) | k 후보 thought + 평가 + BFS/DFS | 2 (비용 폭증) | [LOCAL-PARTIAL] |
| **GoT** | Besta et al. AAAI 2024 (2308.09687) | thought DAG + aggregate/refine | 1 (운영 사례 부재) | [LOCAL-PARTIAL] |
| Self-Consistency | Wang et al. ICLR 2023 (2203.11171) | n CoT 샘플 다수결 | 3 (같은 분포 한계) | [LOCAL-OK] |
| Self-Refine | Madaan et al. NeurIPS 2023 (2303.17651) | 생성→자기비평→수정 | 2 (**Huang 2024 반증**) | [LOCAL-OK] |
| **Self-Verification** | Weng et al. EMNLP 2023 (2212.09561) | 답을 거꾸로 풀어 일관성 | **4** (백테스트 결합) | [LOCAL-OK] |
| **LATS** | Zhou et al. ICML 2024 (2310.04406) | ReAct + MCTS | 1 (rollout 비용 비현실) | [LOCAL-BLOCKED] (실용성) |

## 6-field 요약

**작동 원리**: ReAct = Thought→Action→Observation 루프 (Claude Code 자체가 이 엔진). ToT = k 후보 thought + 평가함수 + 탐색. Self-Refine = 단일 모델 자기 비평·수정. LATS = ReAct + MCTS + Reflexion value function.

**전제 조건**: 모든 패러다임이 강한 reasoner. ToT/GoT/LATS는 토큰 예산.

**트레이드오프 (Modern vs Established)**:
- Modern: ReAct는 모든 후속의 기반. ToT는 Game of 24 GPT-4 4%→74%.
- Established: ReAct는 unbounded loop, FSM 명시적 상태 전이 결여. ToT/GoT 호출 폭증으로 reliability·비용·재현성 악화.

**한계 (이론대로 X / 현실 Y)**:
- ReAct: (a) 도구 출력 길면 context bloat, (b) 동일 도구 무한 반복, (c) rationalization trap.
- ToT/GoT: b^d 분기, 트레이딩은 탐색이 아닌 검증 가능한 데이터 파이프라인 — 부적합.
- Self-Refine: **Huang et al. ICLR 2024**가 oracle feedback 없으면 정확도 하락 입증.
- LATS: rollout 수만큼 백테스트 필요 → look-ahead bias 위험.

**반증/실패**:
- AutoGPT/BabyAGI가 ReAct 무제한 → 비용 폭증·과제 미완.
- GoT 원논문이 sorting·set intersection 같은 toy task에 집중, production 공개 사례 없음.
- LATS production trading agent 공개 사례 없음.

**로컬 실행 태그**: 모두 [LOCAL-OK] 단 LATS는 실용성 [LOCAL-BLOCKED].

## PRD 함의

- ReAct는 Claude Code의 기본 동작 — "도입"이 아니라 "이미 사용 중" 인식.
- **Self-Refine을 매매 판단에 적용 금지** (Huang 2024 반증).
- Self-Verification만 트레이딩에 자연스러움 (백테스트 검증과 결합).
- ToT/GoT/LATS는 본 도메인 부적합 — sub-agent 병렬로 lite ToT만 선택적.

## Sources

- https://arxiv.org/abs/2210.03629
- https://arxiv.org/abs/2305.10601
- https://arxiv.org/abs/2310.01798
