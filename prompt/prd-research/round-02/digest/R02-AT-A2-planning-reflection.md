---
id: R02-AT-A2-planning-reflection
round: 2
teammate: AT
axis_id: A2
axis_name: 플래닝·리플렉션 (Plan-and-Execute / Reflexion / Voyager / AutoGPT 회고)
canonical_axis: planning-reflection
kind: digest
created_at: 2026-05-17
source_question: |
  Plan-and-Execute (Wang 2023) / Reflexion (Shinn 2023) / Voyager skill library (Wang 2023) / AutoGPT·BabyAGI·HuggingGPT 한계 회고.
sources:
  - https://arxiv.org/abs/2305.04091 (Plan-and-Solve, ACL 2023)
  - https://arxiv.org/abs/2303.11366 (Reflexion, NeurIPS 2023)
  - https://arxiv.org/abs/2305.16291 (Voyager, TMLR 2024)
  - https://arxiv.org/abs/2303.17580 (HuggingGPT, NeurIPS 2023)
linked:
  - R02-AT-full
  - R02-PI-A5-skill-system  # Voyager skill library와 Claude Code skill 시스템 동형
extracted_from: R02-AT-full
extracts_sections: ["§B 플래닝·리플렉션 알고리즘"]
tradeoffs:
  - "Plan-and-Execute (long-horizon 일관성) vs ReAct reactive (환경 변화 강함)"
  - "Reflexion (자동 lesson) vs AutoGPT (unbounded recursion 폭주)"
choices_count: 4  # Plan-and-Execute / Reflexion / Voyager / AutoGPT 반면교사
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Voyager skill library = Claude Code .claude/skills/ 구현체. Claude Code 적용도 5/5.
  Reflexion lesson에는 regime tag + decay 필수 (regime change 시 독).
  AutoGPT는 반면교사 — Claude Code의 HITL/plan mode가 우회.
---

# R02-AT-A2: 플래닝·리플렉션

## 4 패러다임 비교

| 패러다임 | 원저자/연도 | 적용도 | 핵심 한계 |
|---|---|---|---|
| **Plan-and-Execute** | Wang et al. ACL 2023 (2305.04091) | **5** | 사전 계획이 빨리 stale, replanning 필요 |
| **Reflexion** | Shinn et al. NeurIPS 2023 (2303.11366) | **4** | regime change 시 과거 lesson이 독, **timestamp + regime tag 필수** |
| **Voyager skill library** | Wang et al. TMLR 2024 (2305.16291) | **5** | LLM이 만든 skill silent bug → lifelong wrong |
| **AutoGPT/BabyAGI/HuggingGPT** | 2023 GitHub/NeurIPS | **1** (반면교사) | unbounded recursion + worker queue 폭주 |

## 6-field

**작동 원리**:
- Plan-and-Execute: Planner → Executor (ReAct) → Replanner. main agent=planner, sub-agent=executor.
- Reflexion: Actor → Evaluator(보상) → Self-reflection LM(자연어 lesson) → 다음 trial prompt 주입. **verbal RL, weight 업데이트 없음**.
- Voyager: automatic curriculum + skill library + iterative code refinement. **Claude Code `.claude/skills/`가 사실상 구현체**.
- AutoGPT/BabyAGI: GPT-4 self-prompt 무한 task 분해. unbounded recursion.

**전제 조건**: Plan-and-Execute는 사전 계획 가능 구조. Reflexion은 외부 보상 + lesson store. Voyager는 환경 코드 실행 + vector store.

**트레이드오프**:
- Modern: long-horizon 일관성·완수율, lifelong learning.
- Established: 워터폴 변경 관리 + incident postmortem + 함수 라이브러리 + 패키지 매니저. 모두 50년 검증.

**한계**:
- Plan-and-Execute: 사전 최적 계획이 빨리 stale. 분석 중 데이터 결손이 replanning 트리거.
- Reflexion: regime change 시 과거 lesson이 독 ("2024 강세장 lesson을 2026 약세장에 적용"). **lesson timestamp + regime tag 필수**.
- Voyager: LLM 만든 skill silent bug → 트레이딩에서 잘못된 백테스트 함수가 skill 등록되면 모든 후속 분석 오염.
- AutoGPT: 비용 폭증, 무한 루프, 환각 task 생성. 2023 후반부터 사실상 stale.

**반증/실패**:
- AutoGPT GitHub Issues 2023-2024: "stuck in loop", "ran out of budget", "produced nonsense".
- Reflexion 원논문 부록에도 "잘못된 lesson 학습 시 다음 trial 더 나빠짐" 언급. 트레이딩에서 "어제 손절 = 잘못" lesson 학습하면 다음 손실 확대.
- Voyager는 Minecraft (결정성·재현성·즉시 보상)에서 검증. 트레이딩에는 셋 다 부족.

**로컬 실행 태그**: 모두 [LOCAL-OK]. AutoGPT/BabyAGI는 [LOCAL-PARTIAL] (실행은 가능하나 의미 있는 결과 못 냄).

## PRD 함의

- Claude Code sub-agent + TodoWrite = **Plan-and-Execute 자연스러운 구현**.
- Reflexion `lessons.md` 자동 append + 다음 세션 SessionStart hook load. signal-postmortem skill, trader-memory-core skill과 직결. **lesson decay + regime tag 정책 PRD 명문화**.
- Claude Code skill 시스템이 Voyager skill library — 이미 핵심 자산. skill quality control 메커니즘 (코드 review + property test) 필요.
- AutoGPT/BabyAGI 통째 도입 금지 — Claude Code의 HITL/plan mode가 정확히 그 실패를 우회.

## Sources

- https://arxiv.org/abs/2303.11366
- https://arxiv.org/abs/2305.16291
- https://arxiv.org/abs/2305.04091
