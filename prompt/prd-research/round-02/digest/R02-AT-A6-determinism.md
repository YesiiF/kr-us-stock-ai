---
id: R02-AT-A6-determinism
round: 2
teammate: AT
axis_id: A6
axis_name: 결정성·재현성 (LLM 비결정성·Idempotency·Structured layer·Saga)
canonical_axis: determinism-reproducibility
kind: digest
created_at: 2026-05-17
source_question: |
  LLM 비결정성 source / Idempotency (Fielding 2000·Helland 2012) / Determinism layer (Pydantic·instructor·outlines) / Saga (Garcia-Molina 1987).
sources:
  - https://arxiv.org/abs/2304.10513 (LLM non-determinism)
  - https://github.com/NVIDIA/framework-determinism
  - https://queue.acm.org/detail.cfm?id=2187821 (Helland 2012)
  - https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf (Garcia-Molina 1987)
  - https://martinfowler.com/eaaDev/EventSourcing.html (참고)
linked:
  - R02-AT-full
  - R02-LM-A5-structured-output
  - R02-AR-A5-failure-recovery  # Saga·Idempotency
extracted_from: R02-AT-full
extracts_sections: ["§F 결정성·재현성 이론"]
tradeoffs:
  - "결정성 (audit·재현 필수) vs 창의성 (LLM 본질적 비결정성)"
choices_count: 4  # 비결정성 source / Idempotency / Structured layer / Saga
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Claude API는 seed 미지원 (2025 일부 부분 지원). 동일 prompt → 동일 답 보장 불가.
  Idempotency 적용도 5/5 — 모든 주문/상태 변경에 client-side dedup 필수.
  KIS API는 표준 idempotency key 미지원 → 클라이언트 측 5초 윈도우 dedup layer.
---

# R02-AT-A6: 결정성·재현성

## 4 영역

| 영역 | 핵심 출처 | 적용도 | 핵심 |
|---|---|---|---|
| **LLM 비결정성 source** | Ouyang 2304.10513, NVIDIA GTC 2019 | N/A (인식) | sampling + GPU floating-point + batch + KV cache |
| **Idempotency** | Fielding 2000 / Helland CACM 2012 | **5** | 동일 요청 N회 = 1회 효과 |
| **Structured output layer** | Pydantic 2017+ / JSON Schema / TypeChat 2023 | **5** | schema 강제로 비결정성 격리 |
| **Saga** | Garcia-Molina SIGMOD 1987 | **5** | 분산 트랜잭션 대안, compensating action |

## 6-field

**작동 원리**:
- 비결정성 source: (1) Temperature/top-p sampling 확률적, (2) Temperature=0이어도 floating-point non-associativity, (3) batch/tokenizer/model 버전, (4) KV cache.
- Idempotency: requestId 기반 dedupe, 서버 키별 응답 캐시.
- Structured layer: LLM raw text → strict schema (Pydantic, Zod) → 검증 실패 시 retry/fail.
- Saga: 긴 트랜잭션 → 작은 local + compensating action 정의. 실패 시 거꾸로 보상.

**전제 조건**: 결정성 = seed + temperature=0 + 고정 인프라 (Claude API는 seed 미지원). Idempotency = 요청 ID + 상태 저장소. Saga = 각 단계 멱등 + 보상 정의.

**트레이드오프**:
- Modern: LLM 호출 자체 비결정적이나 워크플로우는 idempotent 가능. constrained decoding으로 hallucination 감소.
- Established: financial system audit·재현 필수, type checking 60년 SW 공학, Saga 40년 검증.

**한계**:
- Claude API seed 미지원 — 동일 prompt → 동일 답 보장 불가.
- "효과 idempotency"만 가능, "결과 idempotency"는 불가.
- Schema 강제될수록 LLM 표현력 감소. false positive("schema는 맞지만 값이 거짓") 별도 검증 필요.
- 트레이딩 Saga: "주문 체결 후 보상 = 반대 주문" → 슬리피지·시장 영향으로 완전 복구 불가.

**반증/실패**:
- KIS API 주문 중복 사고 (2023 사용자 보고).
- 동일 prompt 100회 호출 시 답이 미묘하게 다름.
- 구조화 출력 schema OK + 값 NaN → 다운스트림 폭주.

**로컬 실행 태그**:
- 로컬 LLM (llama.cpp + seed): [LOCAL-OK]
- Claude API: [LOCAL-PARTIAL] 또는 [LOCAL-BLOCKED] (결정성 보장 안 함)
- 그 외: [LOCAL-OK]

## PRD 함의

- **모든 의사결정 = structured output + 코드 검증 layer**로 LLM 비결정성 격리.
- **모든 주문/상태 변경은 idempotency key**. KIS 미지원 → 클라이언트 측 5초 윈도우 dedup SQLite.
- **모든 워크플로우 step에 compensating action 정의 의무화** (Saga).
- "동일 결정 재현"이 PRD 요구사항이면 무너짐 → "동일 데이터 → 동일 코드 검증 + LLM 권고 가변"으로 설계.

## Sources

- https://arxiv.org/abs/2304.10513
- https://queue.acm.org/detail.cfm?id=2187821
- https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf
