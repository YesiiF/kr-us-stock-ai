---
id: R02-AT-A5-tool-learning-theory
round: 2
teammate: AT
axis_id: A5
axis_name: 도구 학습·발견 이론 (Toolformer/Gorilla/ToolLLM/stage framing)
canonical_axis: tool-learning-theory
kind: digest
created_at: 2026-05-17
source_question: |
  Toolformer (Schick 2023) / Gorilla (Patil 2023) / ToolLLM (Qin 2023) / 도구 stage framing (Qin 2023 survey).
sources:
  - https://arxiv.org/abs/2302.04761 (Toolformer)
  - https://arxiv.org/abs/2305.15334 (Gorilla)
  - https://arxiv.org/abs/2307.16789 (ToolLLM)
  - https://arxiv.org/abs/2304.08354 (Tool Learning survey)
linked:
  - R02-AT-full
  - R02-LM-A4-tool-calling-paradigms
extracted_from: R02-AT-full
extracts_sections: ["§E 도구 사용·함수 호출 이론"]
tradeoffs:
  - "Tool 학습 단계 내재화 (Toolformer fine-tuning) vs 후예 function calling API (Anthropic/OpenAI)"
  - "대규모 tool retrieval (Gorilla 1600+) vs 트레이딩 10-20개로 충분"
choices_count: 4
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Claude Code 사용자는 fine-tuning 불가 — Toolformer 직접 적용 0.
  Berkeley Function Calling Leaderboard는 Gorilla 후속.
  도구 stage framing (discovery/selection/invocation/composition)이 skill 설계 원칙으로 유용.
---

# R02-AT-A5: 도구 학습·발견 이론

## 4 패러다임

| 이론 | 원저자/연도 | 적용도 | 비고 |
|---|---|---|---|
| **Toolformer** | Schick et al. (Meta) NeurIPS 2023 (2302.04761) | 2 | self-supervised tool use 학습, fine-tuning 필요 (Claude Code 사용자 불가) |
| **Gorilla** | Patil et al. NeurIPS 2024 (2305.15334) | 2 | 1600+ API RAG retrieval. 본 시스템 10-20개로 충분, 과한 솔루션 |
| **ToolLLM** | Qin et al. (THU) ICLR 2024 (2307.16789) | 1 | DFSDT + ToolBench 16000+ API, 학술 평가 도구 |
| **Tool stage framing** | Qin et al. 2304.08354 (2023) survey | **4** | discovery / selection / invocation / composition 4-stage |

## 6-field

**작동 원리**:
- Toolformer: self-supervised로 LLM에 도구 호출 시점·인자·결과 검증 학습.
- Gorilla: 1600+ API spec RAG 검색 → 가장 적합한 API 호출 생성. AST 기반 hallucination 측정.
- ToolLLM: DFSDT (Depth-First Search Decision Tree) + ToolBench 데이터셋.
- Stage framing: tool 사용을 4 단계로 분해.

**전제 조건**: Toolformer는 fine-tuning. Gorilla는 API 스펙 잘 정리. Stage framing은 메타데이터 표준화.

**트레이드오프**:
- Modern: 도구 사용 학습 단계 내재화, 대규모 retrieval.
- Established: 함수 호출 = OS syscall, service discovery (Consul, etcd), SOA/WSDL — 모두 잘 정의된 abstraction.

**한계**:
- Claude Code 사용자 fine-tuning 불가 → Toolformer 후예인 function calling API가 실용적.
- 트레이딩 도구 10-20개 → Gorilla급 retrieval 불필요. 그냥 prompt에 다 넣는 게 정확.
- ToolLLM 벤치마크 점수와 production 성능 괴리.
- Gorilla benchmarks가 ML API에 한정, 트레이딩 API (KIS·키움·IBKR·Alpaca) 직접 평가 없음.

**반증/실패**: Toolformer 원논문 5개 도구로 한정. 도구 조합 잘못된 sequence로 hallucinate 빈번.

**로컬 실행 태그**:
- Toolformer fine-tuning: [LOCAL-BLOCKED]
- function calling 후예 사용: [LOCAL-OK]
- Gorilla self-host: [LOCAL-OK] (단 과한 솔루션)

## PRD 함의

- Toolformer/Gorilla/ToolLLM 통째 도입 불필요 — 영감만 차용.
- **Stage framing은 skill 설계 원칙**: discovery(skill description budget) / selection(model 자동 매칭) / invocation(skill body 로드) / composition(workflow.md).
- Claude Code skill 시스템이 stage 1+2+3 자동화, composition은 사용자 책임.

## Sources

- https://arxiv.org/abs/2302.04761
- https://arxiv.org/abs/2305.15334
- https://arxiv.org/abs/2304.08354
