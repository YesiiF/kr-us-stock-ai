---
id: R02-AT-A3-multi-agent-patterns
round: 2
teammate: AT
axis_id: A3
axis_name: 멀티에이전트 협업 (CAMEL/Debate/AutoGen/MetaGPT/SoM/CAI/Swarm vs Hierarchical)
canonical_axis: multi-agent-patterns
kind: digest
created_at: 2026-05-17
source_question: |
  CAMEL (Li 2023) / Debate (Du 2023) / AutoGen (Wu 2023) / MetaGPT (Hong 2023) / SoM (Minsky 1986) / CAI (Bai 2022) /
  OpenAI Swarm 2024 / BDI (Rao 1991). Claude Code 환경 적용성.
sources:
  - https://arxiv.org/abs/2303.17760 (CAMEL)
  - https://arxiv.org/abs/2305.14325 (Debate, ICML 2024)
  - https://arxiv.org/abs/2308.08155 (AutoGen, COLM 2024)
  - https://arxiv.org/abs/2308.00352 (MetaGPT, ICLR 2024 Oral)
  - https://arxiv.org/abs/2212.08073 (Constitutional AI)
  - https://github.com/openai/swarm
linked:
  - R02-AT-full
  - R02-PI-A2-subagent-fork-worktree  # Claude Code sub-agent 격리와 결합
extracted_from: R02-AT-full
extracts_sections: ["§C 멀티에이전트 협업 패턴"]
tradeoffs:
  - "MetaGPT SOP (구조 = 능력) vs AutoGen group chat (유연 + 발언자 결정 못해 무한 회의 위험)"
  - "Hierarchical (predictable, audit) vs Swarm (emergent, 본 도메인 부적합)"
choices_count: 6  # CAMEL / Debate / AutoGen / MetaGPT / SoM-CAI / Swarm-vs-Hierarchical
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  MetaGPT SOP가 본 PRD 워크플로우의 직접 영감. Claude Code 적용도 5/5.
  Swarm은 Claude Code의 sub-agent 격리 제약(직접 통신 불가, main 경유)으로 도입 불가.
---

# R02-AT-A3: 멀티에이전트 협업

## 패턴 비교

| 패턴 | 원저자/연도 | 적용도 | 핵심 |
|---|---|---|---|
| **CAMEL** role-playing | Li et al. NeurIPS 2023 (2303.17760) | 3 | 동일 모델 echo chamber 위험 |
| **Multi-agent Debate** | Du et al. ICML 2024 (2305.14325) | 3 | n×r 비용, EOD 분석 적합 |
| **AutoGen** group chat | Wu et al. COLM 2024 (2308.08155) | 2 | Claude Code 단일 main 제약 — 직접 옮기기 어려움 |
| **MetaGPT** SOP-driven | Hong et al. ICLR 2024 Oral (2308.00352) | **5** | 본 PRD 워크플로우의 직접 영감 |
| **SoM** (Minsky 1986) / **CAI** (Bai 2022, Anthropic) | — | SoM 5 / CAI 4 | SoM = microservices·Unix 철학. CAI는 학습 단계 정렬, runtime self-critique 한계 |
| **Hierarchical** (BDI, Rao 1991) | NeurIPS 2023+ | **5** | Claude Code 기본 구조 |
| **Swarm** (OpenAI 2024) | github.com/openai/swarm | 2 | "교육용/실험용" 명시, production 아님 |

## 6-field

**작동 원리**:
- CAMEL: 두 에이전트(AI User + AI Assistant) inception prompting + 대화로 task 해결.
- Debate: n agents 독립 답변 → 서로 보고 r 라운드 수정 → 합의.
- AutoGen: Conversable agent 추상화 + group chat manager 발언자 선택 + nested chat hierarchy.
- MetaGPT: SOP (PM → Architect → Engineer → QA) 코드 인코딩 + 정해진 schema 산출.
- CAI: AI가 자기 출력을 constitution(원칙)에 비추어 자기 비평·수정.
- Hierarchical: top-level orchestrator → sub-agent 위임. Swarm: handoff between specialized agents, no central.

**전제 조건**: AutoGen Python 인프라. MetaGPT는 SOP 명시 + schema 정의.

**트레이드오프 (Modern vs Established)**:
- Modern: CAI runtime 정렬, emergent behavior, 유연 group chat.
- Established: code review dual-author, panel/Delphi, workflow engine (Camunda/Airflow), microservices, call stack vs continuation. 모두 검증.

**한계**:
- CAMEL/Debate: 동일 base model이면 echo chamber. 비용 ↑.
- AutoGen: Claude Code는 단일 main + 격리 sub-agent → AutoGen group chat 직접 옮기기 불가.
- MetaGPT: LLM이 SOP를 "이해"하는 게 아니라 "표면 prompt 따른다". 만든 코드가 "잘 정리된 빈 껍질" 비판 (HackerNews 2023-09).
- CAI runtime: Huang 2024 (2310.01798) 한계 지적.
- Swarm: production 아님.

**반증/실패**: AutoGen group chat에서 agents가 "다음 발언자 결정 못함" 무한 회의 (GitHub 2024). Debate가 작업 종류에 따라 정확도 떨어뜨림 (arXiv 2402.18272).

**로컬 실행 태그**: 모두 [LOCAL-OK].

## PRD 함의

- 본 PRD 워크플로우 자체가 MetaGPT SOP 영감 — T1-T8 영역 분담, sub-agent별 산출물 schema.
- "Trading Constitution" 문서 + system prompt 주입 (CAI 패턴) — 단 정량 규칙은 코드 hard rule.
- **Swarm 거부**: sub-agent 격리 제약. **Hierarchical only** (main 경유).
- Debate는 EOD 분석 한정, bull/bear/quant 3명 패턴은 비용 vs 가치 검토 후 도입.

## Sources

- https://arxiv.org/abs/2308.00352
- https://arxiv.org/abs/2212.08073
- https://github.com/openai/swarm
