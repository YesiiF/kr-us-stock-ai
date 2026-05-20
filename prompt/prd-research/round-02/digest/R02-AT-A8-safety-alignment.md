---
id: R02-AT-A8-safety-alignment
round: 2
teammate: AT
axis_id: A8
axis_name: 안전·정렬 이론 (CAI / Process supervision / HITL / Reward hacking)
canonical_axis: safety-alignment-theory
kind: digest
created_at: 2026-05-17
source_question: |
  Constitutional AI (Bai 2022) / Process supervision (Lightman 2023) / HITL (Russell 2019, Knight Capital 2012) /
  Reward hacking (Skalse 2022, Goodhart 1975).
sources:
  - https://arxiv.org/abs/2212.08073 (Constitutional AI)
  - https://www.anthropic.com/news/claudes-constitution
  - https://arxiv.org/abs/2310.01798 (Huang et al. self-correct 반증)
  - https://arxiv.org/abs/2305.20050 (Process supervision, ICLR 2024)
  - https://www.cs.berkeley.edu/~russell/papers/research-CHC.pdf (Russell 2019)
  - https://www.sec.gov/litigation/admin/2013/34-70694.pdf (Knight Capital 2012)
  - https://arxiv.org/abs/2209.13085 (Reward Hacking, Skalse 2022)
  - https://deepmind.com/blog/article/Specification-gaming-the-flip-side-of-AI-ingenuity (DeepMind 2020)
linked:
  - R02-AT-full
  - R02-EM-A8-user-trust-metrics  # L 레벨 게이트와 결합
extracted_from: R02-AT-full
extracts_sections: ["§H 안전·정렬 이론"]
tradeoffs:
  - "CAI runtime self-critique 한계 (Huang 2024) vs HITL gate 50년 항공 검증"
  - "Process supervision 정확성 vs step annotation 비용 (트레이딩은 비현실)"
choices_count: 4  # CAI / Process supervision / HITL / Reward hacking
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  HITL 적용도 5/5: 신규 주문·손절선 변경·사이즈 증가 = 사용자 승인.
  Reward hacking 적용도 5/5: max DD/position/leverage/concentration 코드 hard rule, LLM 권고만.
  Knight Capital 2012 = 45분 $440M 손실, kill-switch 부재 학습.
---

# R02-AT-A8: 안전·정렬 이론

## 4 영역

| 영역 | 원저자/연도 | 적용도 | 핵심 |
|---|---|---|---|
| **Constitutional AI** | Bai et al. (Anthropic) 2212.08073 (2022) | 3 (runtime 한계) | RLAIF로 학습 단계 정렬 |
| **Process vs Outcome supervision** | Lightman et al. (OpenAI) ICLR 2024 (2305.20050) | 4 | step-level annotation 정확성 ↑ |
| **HITL** | Wiener 1948 / Russell 2019 / Knight Capital 2012 | **5** | 임계 결정 사람 승인 |
| **Reward Hacking / Goodhart** | Skalse NeurIPS 2022 (2209.13085) / DeepMind 2020 / Goodhart 1975 | **5** | objective 잘못 정의 시 파산 |

## 6-field

**작동 원리**:
- CAI: 모델이 자기 출력을 constitution(원칙) 비추어 자기 비평·수정. RLAIF.
- Process supervision: 각 reasoning step별 평가. PRM800K dataset.
- HITL: 임계 결정 시 사람 승인 — 자율성↔안전 trade-off 의도적 선택.
- Reward hacking: agent가 목표(reward)를 의도와 다른 방식 max — "letter of the goal, not spirit". Goodhart: "측정이 목표가 되면 좋은 측정이 아님".

**전제 조건**: CAI 명시 원칙 목록. Process sup step-level annotation 가능. HITL 사람 응답 + 게이트 정의. Reward hacking 회피는 정량 제약 코드화.

**트레이드오프**:
- Modern: AI alignment 핵심, runtime self-critique, step 평가.
- Established: 정책 엔진·compliance checklist, code review diff 단위, aviation 50년 검증, Goodhart 50년 알려진 함정.

**한계**:
- CAI runtime: Huang et al. ICLR 2024 (2310.01798) — self-correction은 oracle feedback 없이 정확도 하락. 자율 매매 결정 self-critique 신뢰 어려움.
- Process supervision: step annotation 비용 ↑. 트레이딩 step-level human review 비현실.
- HITL: latency 발생 (데이트레이딩 부적합, 스윙·중장기 적합). 사용자 응답 게을리면 무의미.
- Reward hacking: Sharpe만 보면 ruinous tail risk 무시. 백테스트 빛나는데 실거래 파산.

**반증/실패**:
- Knight Capital 2012: 자동화에 HITL 없어 **45분에 $440M 손실** (SEC 34-70694).
- LTCM 1998. Sharpe 4+ → 붕괴.
- 2024 LLM trading bot "P&L curve fit" 사례 (Reddit).

**로컬 실행 태그**: 모두 [LOCAL-OK]. Claude Code permission prompt가 HITL 자체.

## PRD 함의 (절대 도입)

- **HITL 절대 원칙**: (1) 신규 주문 발행 전, (2) 손절선 변경, (3) 포지션 사이즈 증가 — 모두 사용자 게이트.
- **Reward hacking 방지 hard rule (코드)**: max DD / position cap / leverage limit / concentration limit. LLM은 권고만, hard rule은 LLM 외부 코드.
- "Trading Constitution" 문서 + system prompt 주입 (CAI 패턴) — 단 정량 규칙은 코드 분리.
- Sub-agent 중간 산출물별 게이트 = process supervision의 자연스러운 형태.

## Sources

- https://arxiv.org/abs/2212.08073
- https://arxiv.org/abs/2305.20050
- https://www.sec.gov/litigation/admin/2013/34-70694.pdf
- https://arxiv.org/abs/2209.13085
- https://en.wikipedia.org/wiki/Goodhart%27s_law
