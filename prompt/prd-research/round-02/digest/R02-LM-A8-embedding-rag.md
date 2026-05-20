---
id: R02-LM-A8-embedding-rag
round: 2
teammate: LM
axis_id: A8
axis_name: Embedding · 벡터 DB (로컬 단일 PC)
canonical_axis: embedding-rag
kind: digest
created_at: 2026-05-17
source_question: |
  로컬 임베딩 모델 (BGE-M3 / Qwen3 / Nomic / E5) + 벡터 DB (LanceDB / Qdrant / pgvector / Chroma / FAISS) 단일 PC 적합성.
sources:
  - https://zc277584121.github.io/rag/2026/03/20/embedding-models-benchmark-2026.html
  - https://knowledgesdk.com/blog/embedding-model-comparison-2026
  - https://callsphere.ai/blog/vector-database-benchmarks-2026-pgvector-qdrant-weaviate-milvus-lancedb
  - https://www.marktechpost.com/2026/05/10/best-vector-databases-in-2026
linked:
  - R02-LM-full
  - R02-AT-A4-memory  # RAG vs SQL 트레이드오프와 결합
extracted_from: R02-LM-full
extracts_sections: ["§H Embedding·RAG 스택"]
tradeoffs:
  - "BGE-M3 (한·중·영 동급) vs Qwen3-embedding 8B (MTEB 70.58 top tier) vs Nomic (저자원)"
  - "LanceDB (임베디드, 2026 mindshare +9.6%) vs Qdrant (Rust single binary) vs pgvector (RDB 통합)"
choices_count: 8  # 4 embedding + 4 vector DB
status: final
confidence: high
unresolved:
  - "한국 주식 종목명·재무용어 임베딩 품질 — KFinEval 외 자료 부족"
saas_flag: false
notes: |
  Voyage voyage-3-large만 [LOCAL-BLOCKED] (API only). 나머지 가중치 공개.
  Chroma는 ~100만 벡터 이상에서 ingest·query 둔화.
---

# R02-LM-A8: Embedding · RAG 스택

## 임베딩 모델

| 모델 | 특성 | 로컬 |
|---|---|---|
| **BGE-M3** | **다국어 강점 (한·중·영 동급)** | [LOCAL-OK] |
| Nomic Embed v1.5/v2 | 8192 token, 274MB, Matryoshka | [LOCAL-OK] |
| E5-Small | 33M param, CPU 가능 | [LOCAL-OK] |
| mxbai-embed-large | MTEB 64.68 | [LOCAL-OK] |
| **Qwen3-embedding 8B** | MTEB **70.58 (top tier)** | [LOCAL-OK], GPU 권장 |
| NV-Embed-v2 | MTEB top | [LOCAL-OK] (공개) |
| Voyage voyage-3-large | top retrieval | **[LOCAL-BLOCKED]** (API only) |

**한국어 주식 뉴스 + 영어 SEC filings 혼합** → **BGE-M3 최우선**.
**영어 단일·품질 최고** → Qwen3-embedding 8B.
**저자원·CPU** → Nomic.

**한계**: 8B embedding은 RTX 4090에 70B LLM과 공존 어려움 → 별도 머신 또는 CPU fallback. MTEB는 일반 도메인 — 금융 jargon은 fine-tune (FinE5, FinBGE) 권장.

## 벡터 DB (단일 PC)

| DB | 특성 | 단일 PC 적합 |
|---|---|---|
| **Qdrant** | Rust, single binary. local + production scale | [LOCAL-OK] 분리 서비스 |
| **Chroma** | Python, embedded 친화. 프로토타입 최적 | [LOCAL-OK] ~100만 벡터 한계 |
| **LanceDB** | in-process, Lance columnar, 0-copy, 멀티모달. **2026 mindshare +9.6% (최고 성장)** | **[LOCAL-OK] 임베디드 권장** |
| **pgvector** | Postgres 확장, v0.9 HNSW 향상 | [LOCAL-OK] 기존 RDB 통합 시 |
| **FAISS** | 인덱스 라이브러리 only, persistence/메타 없음 | [LOCAL-OK] 라이브러리 |

**임베디드 단순** → **LanceDB** or Chroma.
**기존 Postgres 있음** → **pgvector**.
**다른 서비스(거래 DB)와 분리** → **Qdrant** 단일 컨테이너.

**한계**: Chroma ~100만 벡터 이상에서 ingest·query 둔화. 수년치 뉴스 + 분봉 reasoning trace는 수백만~수천만 벡터 → Qdrant 권장.

## 6-field

**작동 원리**: 텍스트 → 고정 차원 벡터, MTEB 평가. 벡터 DB는 HNSW/IVF 인덱스 + ANN + 메타 필터.

**전제 조건**: 모델별 가중치 다운로드, 라이선스 검토. DB는 단일 binary 또는 Python in-process.

**트레이드오프**:
- 한국+영어 혼합: BGE-M3
- 임베디드 단순: LanceDB
- 기존 RDB 통합: pgvector

**한계**: 8B 임베딩 모델 + 70B LLM 공존 VRAM 부담. 금융 jargon 도메인 fine-tune 부족.

**반증/실패**: Reddit 340M 벡터에서 Qdrant vs Milvus 비교 후 Milvus 채택 — 가정용 단일 PC 범위 초과 사례.

**로컬 실행 태그**: 모두 **[LOCAL-OK]** (Voyage만 [LOCAL-BLOCKED]).

## PRD 함의

- 트레이딩 시스템 권장: **정형 = SQLite, 비정형 리서치 = RAG (LanceDB or Qdrant + BGE-M3), 현재 세션 = in-context**.
- 한국 종목 명·재무용어 임베딩 fine-tune은 round-02b 보충 조사 후보.
- 100만 벡터 초과 예상 시 Chroma 회피.

## Sources

- https://zc277584121.github.io/rag/2026/03/20/embedding-models-benchmark-2026.html
- https://callsphere.ai/blog/vector-database-benchmarks-2026-pgvector-qdrant-weaviate-milvus-lancedb
