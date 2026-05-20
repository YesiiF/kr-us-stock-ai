---
id: R02-AT-A4-memory-architecture
round: 2
teammate: AT
axis_id: A4
axis_name: 메모리 architectures (triad·MemGPT/Letta·Generative Agents·RAG vs SQL·Hierarchical Summarization)
canonical_axis: memory-architecture
kind: digest
created_at: 2026-05-17
source_question: |
  Working/Episodic/Semantic memory (Tulving 1972, CoALA 2023) / MemGPT (Packer 2023) / Generative Agents (Park 2023) /
  RAG vs in-context vs SQL / Hierarchical Summarization. T8 (LLM 표 환각)과 결합.
sources:
  - https://arxiv.org/abs/2309.02427 (CoALA memory triad)
  - https://arxiv.org/abs/2310.08560 (MemGPT)
  - https://arxiv.org/abs/2304.03442 (Generative Agents)
  - https://arxiv.org/abs/2005.11401 (RAG, Lewis 2020)
  - https://arxiv.org/abs/2307.03172 (Lost in the Middle)
  - https://arxiv.org/abs/2109.10862 (Recursive summarization)
linked:
  - R02-AT-full
  - R02-LM-A8-embedding-rag
extracted_from: R02-AT-full
extracts_sections: ["§D 메모리 Architectures"]
tradeoffs:
  - "RAG vs SQL: 정형 데이터는 SQL 우월, 비정형 리서치 노트만 RAG 적합"
  - "Hierarchical Summarization 압축 vs 정량 데이터 절대 압축 금지"
choices_count: 5  # triad / MemGPT / Generative Agents / RAG vs SQL vs in-context / Summarization
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  T8 결론과 결합: LLM은 raw 표 직접 해석 금지. 표는 코드가 추출, LLM은 해석.
  Memory triad 적용도 5/5: episodic=trade log, semantic=strategy lib, working=현재 세션.
---

# R02-AT-A4: 메모리 Architectures

## 다섯 모델

| 패턴 | 원저자/연도 | 적용도 | 핵심 |
|---|---|---|---|
| **Memory triad** | Tulving 1972 / CoALA Sumers 2023 (2309.02427) | **5** | working/episodic/semantic 명시적 분리 |
| **MemGPT/Letta** | Packer et al. 2310.08560 (2023) | 3 | OS paging 차용, Claude 1M context로 대체 가능 |
| **Generative Agents** memory stream | Park et al. UIST 2023 (2304.03442) | 4 | recency × importance × relevance retrieval + reflection |
| **RAG vs in-context vs SQL** | RAG: Lewis 2020 (2005.11401) | SQL 5 / RAG 3 / in-ctx 5 | **정형은 SQL 우월, 비정형 리서치만 RAG** |
| **Hierarchical Summarization** | Wu et al. 2109.10862 (2021) | 4 | map-reduce LLM, **정성 분석만** |

## 6-field

**작동 원리**:
- Triad: working=context window / episodic=timeline 로그 / semantic=일반 지식.
- MemGPT: main context=RAM, external=disk. LLM이 self-directed memory edit.
- Generative Agents: 모든 관찰 timestamp+embedding 저장 + 가중 검색 + 주기 reflection.
- RAG: vector retrieval top-k 삽입. SQL: structured 조회.
- Hierarchical Sum: chunk 요약 → 요약 재귀.

**전제 조건**: 메모리 종류별 저장소·인출 경로 분리. RAG는 embedding + vector store.

**트레이드오프**:
- Modern: 인지심리학 차용·자연스러운 model.
- Established: cache hierarchy (L1/L2/disk), paging (Multics 1965), IR + relevance, map-reduce (2004).

**한계**:
- 모든 메모리 시스템 본질적 병목: working memory 재로드.
- MemGPT 잘못된 paging → 중요 정보 (이번 분기 실적 발표 일정) evict 시 치명.
- Generative Agents: importance scoring LLM 잘못 → 노이즈 누적.
- **RAG 정형 데이터 부적합**: 수치 표 환각 (T8). 분기 매출 표 RAG → LLM 숫자 hallucinate.
- Long context "Lost in the Middle" (Liu 2024 TACL): 표 중간 위치 정보 누락.
- Hierarchical Summarization: 트레이딩 정량 데이터 압축 시 "부채 비율 250%"가 사라짐 → 분석 망함.

**반증/실패**:
- MemGPT 초기 잘못된 메모리 인출 빈번 (Letta로 진화 중).
- Generative Agents 시뮬레이션은 게임 환경, 트레이딩에서 memory stream 빠르게 커져 검색 품질 저하.
- 재무제표 요약 시 숫자 누락 빈번 (2024 사용자 보고).

**로컬 실행 태그**: 모두 [LOCAL-OK] (SQLite/Chroma/LanceDB/FAISS).

## PRD 함의

- **트레이딩 메모리 권장**: episodic=trade log (SQLite append-only) / semantic=strategy library (Markdown + skill) / working=현재 세션.
- **정형 데이터 = SQL, 비정형 리서치 노트 = RAG**, in-context는 working만.
- **정량 데이터 절대 압축 금지** — Hierarchical Sum은 정성 리서치 노트만.
- 표 데이터 LLM 직접 해석 금지 (T8 hard rule) — 코드가 추출, LLM은 해석만.

## Sources

- https://arxiv.org/abs/2309.02427
- https://arxiv.org/abs/2310.08560
- https://arxiv.org/abs/2304.03442
- https://arxiv.org/abs/2307.03172
