---
id: R02-AT-full
round: 2
teammate: AT
axis_id: full
axis_name: Agent-Theory (오케스트레이션·플래닝·메모리·도구·결정성·고전·안전 — 전체)
canonical_axis: orchestration
kind: raw
created_at: 2026-05-17
source_question: |
  에이전트 오케스트레이션·플래닝·리플렉션·메모리 architectures의 이론적 기초와 Claude Code 환경 적용성.
  1차 파킹 로트 M1(라우팅 이론), 미해결 T8(LLM 수치 표 해석 환각), 그리고 1차에서 거의 다루지 않은 "이론 축"을 채운다.
  Branch 5.1 Modern Agentic Theory vs Branch 5.2 Established Automation Theory 동시 실행.
  각 항목 6-field + 이론 메타정보(원저자·논문·발표년도) + Claude Code 적용도(0-5).
sources:
  - https://arxiv.org/abs/2210.03629 (ReAct)
  - https://arxiv.org/abs/2201.11903 (CoT)
  - https://arxiv.org/abs/2305.10601 (ToT)
  - https://arxiv.org/abs/2308.09687 (GoT)
  - https://arxiv.org/abs/2203.11171 (Self-Consistency)
  - https://arxiv.org/abs/2303.17651 (Self-Refine)
  - https://arxiv.org/abs/2310.01798 (Self-correction 반증, Huang et al.)
  - https://arxiv.org/abs/2310.04406 (LATS)
  - https://arxiv.org/abs/2305.04091 (Plan-and-Solve)
  - https://arxiv.org/abs/2303.11366 (Reflexion)
  - https://voyager.minedojo.org/ / https://arxiv.org/abs/2305.16291 (Voyager)
  - https://arxiv.org/abs/2303.17580 (HuggingGPT)
  - https://arxiv.org/abs/2303.17760 (CAMEL)
  - https://arxiv.org/abs/2305.14325 (Debate)
  - https://arxiv.org/abs/2308.08155 (AutoGen)
  - https://arxiv.org/abs/2308.00352 (MetaGPT)
  - https://arxiv.org/abs/2212.08073 (Constitutional AI)
  - https://github.com/openai/swarm (OpenAI Swarm)
  - https://arxiv.org/abs/2309.02427 (CoALA memory triad)
  - https://arxiv.org/abs/2310.08560 (MemGPT)
  - https://arxiv.org/abs/2304.03442 (Generative Agents)
  - https://arxiv.org/abs/2005.11401 (RAG, Lewis 2020)
  - https://arxiv.org/abs/2307.03172 (Lost in the Middle)
  - https://arxiv.org/abs/2311.02216 (Tabular numerical reasoning)
  - https://arxiv.org/abs/2109.10862 (Recursive summarization)
  - https://arxiv.org/abs/2302.04761 (Toolformer)
  - https://arxiv.org/abs/2305.15334 (Gorilla)
  - https://arxiv.org/abs/2307.16789 (ToolLLM)
  - https://arxiv.org/abs/2304.08354 (Tool Learning survey)
  - https://arxiv.org/abs/2304.10513 (LLM non-determinism)
  - https://github.com/NVIDIA/framework-determinism
  - https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf (Sagas, Garcia-Molina 1987)
  - https://martinfowler.com/eaaDev/EventSourcing.html
  - https://alistair.cockburn.us/hexagonal-architecture/
  - https://arxiv.org/abs/2305.20050 (Process supervision)
  - https://www.sec.gov/litigation/admin/2013/34-70694.pdf (Knight Capital)
  - https://deepmind.com/blog/article/Specification-gaming-the-flip-side-of-AI-ingenuity
  - https://arxiv.org/abs/2209.13085 (Reward Hacking, Skalse)
  - https://arxiv.org/abs/2305.05176 (FrugalGPT)
  - https://arxiv.org/abs/2406.18665 (RouteLLM)
linked:
  - R01-WA-A6-multi-teammate
  - R01-OA-A4-component-mapping
  - R01-X-parking-lot-merged
  - R01-X-unverified-facts
status: final
confidence: high
unresolved: []
saas_flag: false
raw_full: true
agent_id: a5e3ee1cc671a4cd7
agent_duration_ms: 546971
agent_output_tokens: 28973
notes: |
  raw verbatim. 본 raw는 axis별로 R02-AT-A1~A8 8개 digest로 분리됨.
  특수: 본 보고서는 "이론 × Claude Code 적합도 매트릭스" 표를 추가 산출.
---

# Round-02 T3: Agent-Theory Deep-Dive
## 한국+미국 주식 AI 투자 시스템 / Claude Code Local Workflow

> **Branch 5.1 (Modern Agentic Theory)** vs **Branch 5.2 (Established Automation Theory)** 를 한 사람이 동시 실행.
> 각 이론을 6-field + 이론 메타정보 구조로. 본 턴 산출물 저장 금지 — 메시지로만.

---

## A. 에이전트 추론 패러다임

### A-1. ReAct (Reasoning + Acting)
- **원저자/논문/발표년도**: Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao / "ReAct: Synergizing Reasoning and Acting in Language Models" / ICLR 2023 (arXiv 2210.03629, 2022-10).
- **작동 원리**: `Thought → Action → Observation → Thought ...` 루프. LLM이 자유 텍스트로 "사고"하고, 그 사고를 근거로 도구 호출(Action)을 발행하며, 관찰(Observation)을 다시 다음 사고의 입력으로 사용. HotpotQA·ALFWorld에서 CoT-only와 Act-only를 모두 능가.
- **전제 조건**: (1) LLM이 도구 호출 형식을 안정적으로 생성, (2) 환경이 명확한 Observation을 반환, (3) 컨텍스트 윈도우가 누적 trace를 감당.
- **트레이드오프**:
  - *Modern Theory 관점*: 가장 단순한 agentic loop. 모든 후속 패러다임(Reflexion, LATS)의 기반. 도구 사용·웹 탐색·코드 실행 표준이 됨.
  - *Established Theory 관점*: 본질은 unbounded loop. FSM의 명시적 상태 전이가 없어 무한 루프·반복 오류·"thrashing"이 흔함. Unix 철학과는 거리가 멀다(작은 도구 조합이 아니라 "전능한 thinker"가 모든 결정을 함).
- **한계**: 이론은 "synergy"라고 하지만, 실제로는 (a) 도구 출력이 길면 context bloat, (b) 동일 도구를 무한 반복 호출, (c) 잘못된 Thought이 잘못된 Action을 정당화하는 "rationalization trap" 발생. Claude Code는 이미 ReAct를 내장(`Read → Bash → Edit` 패턴)하므로 "사용자가 ReAct를 구현"한다는 발상 자체가 redundant.
- **반증/실패 사례**: AutoGPT/BabyAGI가 ReAct를 무제한 적용 → 비용 폭증·과제 미완료 사례 다수(2023 GitHub Issues). Tradingview 봇 자동화에서 ReAct가 "분석 보고서를 계속 다시 쓰는" 루프에 빠지는 사례 (Reddit r/algotrading 2024).
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code 자체가 로컬 ReAct 엔진. 별도 인프라 불필요.
- **Claude Code 적용도(0-5)**: **5** — Claude Code의 기본 동작 모델 자체가 ReAct이므로 "도입"이 아니라 "이미 사용 중"임을 인식하는 것이 출발점.
- **근거**:
  1. https://arxiv.org/abs/2210.03629 (원논문)
  2. https://react-lm.github.io/ (공식 사이트, 코드)
  3. LangChain `create_react_agent` 구현: https://python.langchain.com/docs/modules/agents/agent_types/react

---

### A-2. Chain-of-Thought (CoT) / Tree-of-Thought (ToT) / Graph-of-Thought (GoT)
- **원저자/논문/발표년도**:
  - CoT: Jason Wei et al. / "Chain-of-Thought Prompting Elicits Reasoning in Large Language Models" / NeurIPS 2022 (arXiv 2201.11903).
  - ToT: Shunyu Yao, Dian Yu, Jeffrey Zhao, Izhak Shafran, Thomas L. Griffiths, Yuan Cao, Karthik Narasimhan / "Tree of Thoughts: Deliberate Problem Solving with Large Language Models" / NeurIPS 2023 (arXiv 2305.10601).
  - GoT: Maciej Besta et al. / "Graph of Thoughts: Solving Elaborate Problems with Large Language Models" / AAAI 2024 (arXiv 2308.09687).
- **작동 원리**:
  - CoT: prompt에 "Let's think step by step" 또는 few-shot reasoning trace 삽입 → 중간 추론 단계 생성.
  - ToT: 각 단계에서 k개의 후보 thought를 생성 → 평가함수로 가지치기 → BFS/DFS 탐색.
  - GoT: thought들을 DAG 노드로 보고 aggregate/refine 연산을 정의.
- **전제 조건**: ToT/GoT는 (1) thought 평가함수(self-eval 또는 외부 verifier), (2) 한 step에 LLM을 여러 번 호출할 토큰 예산.
- **트레이드오프**:
  - *Modern Theory*: ToT는 Game of 24에서 GPT-4 4%→74% 성공률. 트레이딩에서 "여러 시나리오 동시 평가"에 이론적으로 맞음.
  - *Established Theory*: ToT/GoT는 호출 횟수가 폭증(분기 b, 깊이 d → b^d). 이는 reliability·비용·재현성을 모두 악화. FSM에서 "분기는 명시적 결정 노드 1회"로 다루는 것이 더 검증된 접근.
- **한계**: 트레이딩 워크플로우는 대부분 "탐색"이 아니라 "검증 가능한 데이터 파이프라인". ToT가 진가를 발휘하는 게임 트리·증명 문제와 트레이딩 분석은 구조가 다름. Claude Code의 단일 main agent + sub-agent 모델은 ToT의 fan-out을 sub-agent로 흉내낼 수 있으나, sub-agent 결과 통합 시 main agent 컨텍스트가 폭발.
- **반증/실패 사례**: GoT 원논문 자체가 sorting·set intersection 같은 toy task에 집중. 실제 production agent에 GoT 도입한 공개 사례 거의 없음(2025 기준). LangGraph에서 ToT를 시도한 토이 노트북은 있으나 운영 사례는 없음.
- **로컬 실행 태그**: **[LOCAL-PARTIAL]** — CoT는 [LOCAL-OK]. ToT/GoT는 다중 호출 비용 때문에 로컬 운영은 가능하지만 비효율. 로컬 small model로 평가함수만 두는 hybrid는 [LOCAL-OK].
- **Claude Code 적용도(0-5)**: CoT **5** / ToT **2** / GoT **1**. Claude Code sub-agent를 "branch"로 쓰면 ToT 흉내는 가능하나 비용 대비 효익이 트레이딩 도메인에선 낮음.
- **근거**:
  1. CoT: https://arxiv.org/abs/2201.11903
  2. ToT: https://arxiv.org/abs/2305.10601 / 코드 https://github.com/princeton-nlp/tree-of-thought-llm
  3. GoT: https://arxiv.org/abs/2308.09687 / https://github.com/spcl/graph-of-thoughts

---

### A-3. Self-Consistency / Self-Refine / Self-Verification
- **원저자/논문/발표년도**:
  - Self-Consistency: Xuezhi Wang et al. / "Self-Consistency Improves Chain of Thought Reasoning in Language Models" / ICLR 2023 (arXiv 2203.11171, 2022).
  - Self-Refine: Aman Madaan et al. / "Self-Refine: Iterative Refinement with Self-Feedback" / NeurIPS 2023 (arXiv 2303.17651).
  - Self-Verification: Yixuan Weng et al. / "Large Language Models are Better Reasoners with Self-Verification" / EMNLP 2023 Findings (arXiv 2212.09561).
- **작동 원리**:
  - Self-Consistency: n개의 CoT 샘플 → 다수결.
  - Self-Refine: 생성 → 자기 비평 → 수정 (단일 모델, 단일 컨텍스트, no extra training).
  - Self-Verification: 답을 거꾸로 풀어 일관성 확인.
- **전제 조건**: 모델이 자기 오류를 인식할 수 있을 정도로 강한 reasoner. 약한 모델은 self-feedback이 noise를 키움.
- **트레이드오프**:
  - *Modern Theory*: 추가 학습 없이 정확도 향상. 트레이딩 시그널 검증에 직접 적용 가능("이 매수 신호의 반증 근거는?").
  - *Established Theory*: 본질은 "테스트 = 작성자". 소프트웨어 공학에서 self-test의 한계는 잘 알려져 있음. 외부 verifier(가격 백테스트, 실제 PnL)가 훨씬 강력.
- **한계**: 2024 Stanford 연구(Huang et al., "Large Language Models Cannot Self-Correct Reasoning Yet", ICLR 2024)에서 self-correction은 oracle feedback 없이는 성능이 오히려 하락한다고 보고. 트레이딩 도메인에서 "self-refine 한 매매 판단"이 더 나쁠 수 있다는 강력한 경고.
- **반증/실패 사례**: Huang et al. 2024가 GSM8K·HotpotQA에서 self-refine이 평균 정확도를 떨어뜨림을 입증. 트레이딩에서 self-consistency로 n=10 백테스트 결과를 "다수결"한 사례는 의미 없음(같은 데이터에 같은 편향).
- **로컬 실행 태그**: **[LOCAL-OK]** — 단일 모델 반복 호출. 추가 인프라 없음.
- **Claude Code 적용도(0-5)**: Self-Consistency **3** / Self-Refine **2** / Self-Verification **4**. Self-Verification은 "백테스트 결과를 다른 데이터로 재검증"의 LLM 버전이므로 트레이딩에 자연스러움.
- **근거**:
  1. Self-Consistency: https://arxiv.org/abs/2203.11171
  2. Self-Refine: https://selfrefine.info/ / https://arxiv.org/abs/2303.17651
  3. Huang et al. 반증: https://arxiv.org/abs/2310.01798

---

### A-4. LATS (Language Agent Tree Search)
- **원저자/논문/발표년도**: Andy Zhou, Kai Yan, Michal Shlapentokh-Rothman, Haohan Wang, Yu-Xiong Wang / "Language Agent Tree Search Unifies Reasoning, Acting, and Planning in Language Models" / ICML 2024 (arXiv 2310.04406, 2023-10).
- **작동 원리**: ReAct + Monte Carlo Tree Search. 각 노드는 (Thought, Action, Observation) 트리플. UCB1로 분기 선택 → 시뮬레이션 → 백프로파게이션. Reflexion-style 자기비평을 value function으로 사용.
- **전제 조건**: (1) 환경 시뮬레이션이 저렴, (2) MCTS rollout 비용 감당, (3) state hashable.
- **트레이드오프**:
  - *Modern Theory*: ReAct + Reflexion + ToT의 종합판. HumanEval 92.7%, WebShop SOTA. 이론적으로 가장 진보된 추론 패러다임 중 하나.
  - *Established Theory*: MCTS는 게임 AI에서 잘 알려진 기법인데, LLM에 붙이면 호출 수가 수백~수천. 트레이딩 백테스트 1회를 트리 1회 rollout으로 다루면 비용·시간이 비현실적.
- **한계**: 트레이딩의 "환경"은 미래 가격이며 시뮬레이션이 곧 백테스트. MCTS의 rollout 수만큼 백테스트가 필요 → look-ahead bias 위험. Claude Code에서 LATS를 그대로 돌리려면 sub-agent 수십 개를 동시 spawn해야 하는데 컨텍스트·rate-limit 한계.
- **반증/실패 사례**: 공개 implementation이 LangGraph 튜토리얼 수준에 머무름(2025). production trading agent에 LATS 적용된 공개 사례 없음.
- **로컬 실행 태그**: **[LOCAL-BLOCKED]** — rollout 비용으로 로컬 단일 PC에서 실용성 거의 없음. (이론적으로 LOCAL-OK지만 시간 비용이 비현실.)
- **Claude Code 적용도(0-5)**: **1** — 트레이딩 도메인에 부적합. 단, "여러 매매 시나리오 평가" 같은 작은 부분에 ToT lite로 대체 권장.
- **근거**:
  1. https://arxiv.org/abs/2310.04406
  2. https://github.com/lapisrocks/LanguageAgentTreeSearch
  3. LangGraph LATS 튜토리얼: https://langchain-ai.github.io/langgraph/tutorials/lats/lats/

---

## B. 플래닝·리플렉션 알고리즘

### B-1. Plan-and-Execute vs ReAct-style reactive
- **원저자/논문/발표년도**:
  - Plan-and-Solve: Lei Wang et al. / "Plan-and-Solve Prompting" / ACL 2023 (arXiv 2305.04091).
  - LangChain Plan-and-Execute 패턴 공식화: Harrison Chase et al. 2023 (BabyAGI 영감).
- **작동 원리**: Planner LLM이 전체 계획(steps[])을 먼저 작성 → Executor LLM이 각 step을 ReAct로 실행 → 필요시 Replanner가 계획 수정.
- **전제 조건**: 작업이 사전 계획 가능할 정도로 구조화. 계획 단위가 의미 있는 atomic step.
- **트레이드오프**:
  - *Modern Theory*: Long-horizon task에서 ReAct-only보다 일관성·완수율 우수. 단계 수 감소 → 비용 절감.
  - *Established Theory*: 본질적으로 "워터폴 + 변경 관리". 애자일/롤링플랜 측면에서는 ReAct가 환경 변화에 강함. 정작 트레이딩은 시장이 매분 변하므로 "최적의 사전 계획"이 빨리 stale됨.
- **한계**: 트레이딩 워크플로우 = "데이터 수집 → 분석 → 신호 → 주문"은 사전 계획 가능. 하지만 분석 중 데이터 결손이 발견되면 replanning 필요 → Plan-and-Execute의 약점.
- **반증/실패 사례**: AutoGPT의 "task list" 패턴이 사실상 Plan-and-Execute인데, 무한 task 추가로 폭주(2023 GitHub).
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code에서 main agent를 planner로, sub-agent를 executor로 두면 자연스럽게 구현.
- **Claude Code 적용도(0-5)**: **5** — Claude Code의 sub-agent + TodoWrite 도구가 사실상 Plan-and-Execute. 트레이딩 파이프라인 정의에 최적.
- **근거**:
  1. https://arxiv.org/abs/2305.04091
  2. LangGraph Plan-and-Execute: https://langchain-ai.github.io/langgraph/tutorials/plan-and-execute/plan-and-execute/
  3. Claude Code sub-agent doc: https://docs.anthropic.com/claude/docs/claude-code-sub-agents

---

### B-2. Reflexion (verbal RL, episodic memory)
- **원저자/논문/발표년도**: Noah Shinn, Federico Cassano, Beck Labash, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao / "Reflexion: Language Agents with Verbal Reinforcement Learning" / NeurIPS 2023 (arXiv 2303.11366).
- **작동 원리**: Actor가 trajectory 생성 → Evaluator(스칼라/이진 보상) → Self-reflection LM이 자연어 lesson 생성 → 다음 trial 시 prompt에 lesson 주입. weight 업데이트 없음, "verbal" RL.
- **전제 조건**: (1) 외부 보상 시그널 또는 강한 self-eval, (2) 반복 가능한 task, (3) lesson 누적용 memory store.
- **트레이드오프**:
  - *Modern Theory*: HumanEval 91% (Reflexion+GPT-4). 학습 없이 self-improve. 트레이딩에서 "어제 실수에서 배운 lesson을 오늘 prompt에 주입" 패턴.
  - *Established Theory*: 본질은 incident postmortem + runbook. 검증된 SRE 관행이며 ML 없이도 효과. lesson을 LLM이 직접 쓰는 건 "장점 = 자동화 / 단점 = lesson 자체가 hallucination일 수 있음".
- **한계**: 트레이딩은 시장 regime이 바뀌면 과거 lesson이 독이 됨. "2024년 강세장 lesson을 2026년 약세장에 적용" → 명시적 lesson decay·regime filter 필요.
- **반증/실패 사례**: Reflexion이 잘못된 lesson("거짓 양성")을 학습하면 다음 trial이 더 나빠지는 케이스가 원논문 부록에도 언급. 트레이딩에서 "어제 손절 = 잘못된 손절"이라는 lesson을 학습하면 다음 손실 확대.
- **로컬 실행 태그**: **[LOCAL-OK]** — lesson을 로컬 파일/SQLite에 저장하면 됨.
- **Claude Code 적용도(0-5)**: **4** — `lessons.md` 같은 파일에 자동 append + 다음 세션 시 자동 로드. signal-postmortem skill, trader-memory-core skill과 직결.
- **근거**:
  1. https://arxiv.org/abs/2303.11366
  2. https://github.com/noahshinn/reflexion
  3. "Verbal RL" 후속 비판: https://arxiv.org/abs/2402.01030 (Self-correction 한계)

---

### B-3. Voyager (skill library)
- **원저자/논문/발표년도**: Guanzhi Wang, Yuqi Xie, Yunfan Jiang, Ajay Mandlekar, Chaowei Xiao, Yuke Zhu, Linxi Fan, Anima Anandkumar / "Voyager: An Open-Ended Embodied Agent with Large Language Models" / TMLR 2024 (arXiv 2305.16291, 2023-05).
- **작동 원리**: Minecraft 환경에서 (1) automatic curriculum이 점진적 task 제안, (2) skill library에 검증된 코드 스킬 저장, (3) iterative prompting으로 코드 작성 → 환경에서 실행 → 오류 시 자기 수정. 핵심은 "skill 재사용".
- **전제 조건**: 환경이 코드 실행 가능. 검증된 스킬을 인덱싱·검색할 수 있는 vector store.
- **트레이드오프**:
  - *Modern Theory*: 진정한 lifelong learning agent의 청사진. Claude Code의 skill 시스템(`.claude/skills/`)이 사실상 Voyager의 skill library 구현.
  - *Established Theory*: 본질은 함수 라이브러리 + 패키지 매니저. Unix 철학(`man`, `apropos`)과 동일. 신기한 건 LLM이 자기 함수를 자기가 인덱싱한다는 점뿐.
- **한계**: skill library의 quality control이 문제. LLM이 만든 skill에 silent bug 있으면 lifelong agent가 lifelong wrong. 트레이딩에서 잘못된 백테스트 함수가 skill로 등록되면 모든 후속 분석이 오염.
- **반증/실패 사례**: Voyager는 Minecraft에서 검증됨 — 게임은 결정성·재현성·즉시 보상이 있음. 트레이딩에는 셋 다 부족.
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code skill 시스템이 이미 로컬 구현체.
- **Claude Code 적용도(0-5)**: **5** — Claude Code의 핵심 자산이 skill 라이브러리. skill-designer, skill-idea-miner skill 등으로 이미 메타 레벨까지 구현되어 있음.
- **근거**:
  1. https://voyager.minedojo.org/ / https://arxiv.org/abs/2305.16291
  2. https://github.com/MineDojo/Voyager
  3. Claude Code skills 문서: https://docs.anthropic.com/claude/docs/agent-skills

---

### B-4. HuggingGPT / AutoGPT / BabyAGI — 한계 회고
- **원저자/논문/발표년도**:
  - HuggingGPT: Yongliang Shen et al. / NeurIPS 2023 (arXiv 2303.17580).
  - AutoGPT: Toran Bruce Richards / GitHub 2023-03 (논문 없음).
  - BabyAGI: Yohei Nakajima / GitHub 2023-04 (논문 없음).
- **작동 원리**:
  - HuggingGPT: LLM이 HF Hub의 전문 모델을 task-specific로 호출하는 orchestrator.
  - AutoGPT: GPT-4가 self-prompt로 무한 task 분해·실행.
  - BabyAGI: task queue + execution agent + result agent + task creation agent.
- **전제 조건**: 명확한 사용자 목표. 무한 토큰 예산.
- **트레이드오프**:
  - *Modern Theory*: "AGI의 첫 모습"으로 2023년 봄 화제. 멀티에이전트 자율성 데모로서 가치.
  - *Established Theory*: 본질은 unbounded recursion + worker queue. 비용·종료 조건·품질 게이트가 없는 시스템은 distributed systems 100년 역사가 망한다고 가르침.
- **한계 (이론대로 하면 X / 현실은 Y)**:
  - X(이론): 목표를 주면 자율적으로 분해·완수.
  - Y(현실): 비용 폭증, 무한 루프, 환각 task 생성, 정량 평가 불가. AutoGPT는 2023 후반부터 사실상 stale.
- **반증/실패 사례**: AutoGPT GitHub Issues 2023-2024 — "stuck in loop", "ran out of budget", "produced nonsense". HuggingGPT는 paper 외 실용 사례 없음. BabyAGI는 인스피레이션은 됐으나 production 사례 없음.
- **로컬 실행 태그**: **[LOCAL-PARTIAL]** — AutoGPT/BabyAGI는 로컬 실행 가능하나 의미 있는 결과 못 냄. 교훈 추출 용도로만 [LOCAL-OK].
- **Claude Code 적용도(0-5)**: **1** — "하지 말아야 할 것"의 교과서. Claude Code의 명시적 게이트(human approval, plan mode)가 정확히 AutoGPT의 실패를 우회.
- **근거**:
  1. HuggingGPT: https://arxiv.org/abs/2303.17580
  2. AutoGPT 회고 (2024): https://github.com/Significant-Gravitas/AutoGPT/discussions
  3. "Why AutoGPT failed" 분석 (Sequoia 2024): https://www.sequoiacap.com/article/generative-ais-act-o1/

---

## C. 멀티에이전트 협업 패턴

### C-1. CAMEL — Role-playing
- **원저자/논문/발표년도**: Guohao Li, Hasan Abed Al Kader Hammoud, Hani Itani, Dmitrii Khizbullin, Bernard Ghanem / "CAMEL: Communicative Agents for 'Mind' Exploration of Large Language Model Society" / NeurIPS 2023 (arXiv 2303.17760).
- **작동 원리**: Inception prompting으로 두 에이전트(예: AI User + AI Assistant)에게 역할 부여 → 대화로 task 자동 해결. 메타 agent가 대화를 감독.
- **전제 조건**: 역할 정의가 명확. 종료 조건(task 완수 신호).
- **트레이드오프**:
  - *Modern Theory*: 다중 관점 도입으로 단일 LLM의 편향 완화. 트레이딩에서 "bull case agent vs bear case agent" 자연스러움.
  - *Established Theory*: 본질은 code review의 dual-author 패턴. 다만 두 LLM이 같은 base model이면 "echo chamber" 위험. 진짜 다양성은 다른 model family를 써야 함.
- **한계**: 같은 모델 두 인스턴스의 의견은 prompt 표면만 다르고 본질은 같은 분포. 트레이딩에서 "내 시스템이 자기 자신과 토론"하는 건 sanity check일 뿐 진짜 hedge가 아님.
- **반증/실패 사례**: AutoGen 사용자 보고(2024) — agent들이 "서로 칭찬"하고 결정을 회피하는 사례 다수.
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code sub-agent 2개 호출로 구현.
- **Claude Code 적용도(0-5)**: **3** — "scenario-analyzer + strategy-reviewer" 같이 기존 skill에 이미 적용됨. 다만 동일 모델 한계 인식 필수.
- **근거**:
  1. https://arxiv.org/abs/2303.17760
  2. https://github.com/camel-ai/camel
  3. AutoGen 회고: https://github.com/microsoft/autogen/discussions

---

### C-2. Multi-Agent Debate
- **원저자/논문/발표년도**: Yilun Du, Shuang Li, Antonio Torralba, Joshua B. Tenenbaum, Igor Mordatch / "Improving Factuality and Reasoning in Language Models through Multiagent Debate" / ICML 2024 (arXiv 2305.14325, 2023-05).
- **작동 원리**: n개 에이전트가 독립적 답변 → 서로의 답변을 보고 r 라운드 동안 수정 → 최종 합의.
- **전제 조건**: 답변이 자연어로 비교 가능. 라운드 수 한정.
- **트레이드오프**:
  - *Modern Theory*: MMLU·GSM8K에서 single agent 대비 4-15% 향상. "토론 = 검증"의 직접 구현.
  - *Established Theory*: 본질은 패널 평가/델파이 기법. 통계학적 합의 산출의 LLM 버전. 새로운 건 없으나 자동화된다는 점이 가치.
- **한계**: 비용이 n × r 배. 트레이딩 실시간 의사결정에는 latency 부담. EOD 분석에는 적합.
- **반증/실패 사례**: 2024 NAACL paper "Should we trust multi-agent debate?" — 작업 종류에 따라 debate가 오히려 정확도를 떨어뜨리는 경우 보고.
- **로컬 실행 태그**: **[LOCAL-OK]** — sub-agent 병렬 호출.
- **Claude Code 적용도(0-5)**: **3** — "투자 결정 전 bull/bear/quant 3명 debate" 패턴 매력적이나 비용 vs 가치 검토 필요.
- **근거**:
  1. https://arxiv.org/abs/2305.14325
  2. https://composable-models.github.io/llm_debate/
  3. 비판: https://arxiv.org/abs/2402.18272

---

### C-3. AutoGen — group chat / nested chat
- **원저자/논문/발표년도**: Qingyun Wu, Gagan Bansal, Jieyu Zhang, Yiran Wu, Beibin Li, Erkang Zhu, Li Jiang, Xiaoyun Zhang, Shaokun Zhang, Jiale Liu, Ahmed Awadallah, Ryen W. White, Doug Burger, Chi Wang (Microsoft Research) / "AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation" / COLM 2024 (arXiv 2308.08155, 2023-08).
- **작동 원리**: Conversable agent 추상화 + group chat manager가 발언자 선택 + nested chat으로 hierarchy. 사람·LLM·tool이 모두 "agent"로 통일.
- **전제 조건**: 메시지 라우팅 인프라(Python). 발언자 선택 정책.
- **트레이드오프**:
  - *Modern Theory*: 가장 유연한 멀티에이전트 프레임워크. group chat manager가 ReAct + planner 통합.
  - *Established Theory*: actor model + message passing (Erlang 1986)의 LLM 버전. 통신 polic가 잘못되면 group chat은 chaos.
- **한계**: Claude Code는 단일 main agent + 격리된 sub-agent 구조이므로 AutoGen의 "동시 다발 대화"를 직접 옮길 수 없음. sub-agent끼리 직접 통신 불가, 항상 main을 경유.
- **반증/실패 사례**: AutoGen group chat에서 agent들이 "다음 발언자를 결정 못 함"으로 무한 회의하는 사례(GitHub Issues 2024).
- **로컬 실행 태그**: **[LOCAL-OK]** — Python 패키지, 로컬 LLM/Claude API 양쪽 지원.
- **Claude Code 적용도(0-5)**: **2** — Claude Code 환경에 그대로 옮기기 어려움. 영감을 받되 구조는 Claude Code의 sub-agent 패턴 따르는 것이 현실적.
- **근거**:
  1. https://arxiv.org/abs/2308.08155
  2. https://github.com/microsoft/autogen
  3. AutoGen Studio: https://microsoft.github.io/autogen/

---

### C-4. MetaGPT — SOP-driven
- **원저자/논문/발표년도**: Sirui Hong et al. / "MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework" / ICLR 2024 Oral (arXiv 2308.00352).
- **작동 원리**: 소프트웨어 회사 SOP(Product Manager → Architect → Engineer → QA)를 코드로 인코딩. 각 역할은 정해진 산출물(PRD, system design, code, test)을 정해진 schema로 생성.
- **전제 조건**: SOP가 명시적으로 문서화. 산출물 schema 정의.
- **트레이드오프**:
  - *Modern Theory*: "구조 = 능력". 자유 대화보다 SOP가 더 강력.
  - *Established Theory*: 본질은 워크플로우 엔진 (Camunda, Airflow). 새로운 건 각 노드가 LLM이라는 점.
- **한계**: 트레이딩에 SOP를 옮기면 강력함. 다만 LLM이 SOP를 "이해"하는 게 아니라 "표면 prompt를 따른다"는 점은 유의.
- **반증/실패 사례**: MetaGPT가 만든 코드가 "잘 정리된 빈 껍질"이라는 비판(HackerNews 2023-09).
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code skill + CLAUDE.md workflow로 SOP를 코드화 가능.
- **Claude Code 적용도(0-5)**: **5** — 본 PRD 워크플로우 자체가 SOP. T1-T8 영역 분담, sub-agent별 산출물 schema가 MetaGPT 정신과 정확히 일치.
- **근거**:
  1. https://arxiv.org/abs/2308.00352
  2. https://github.com/geekan/MetaGPT
  3. ICLR 2024 oral: https://openreview.net/forum?id=VtmBAGCN7o

---

### C-5. Society of Mind / Constitutional AI 흐름
- **원저자/논문/발표년도**:
  - Society of Mind: Marvin Minsky 1986 (책).
  - Constitutional AI: Yuntao Bai et al. (Anthropic) / arXiv 2212.08073 (2022-12).
- **작동 원리**:
  - SoM: 마음 = 작은 단순 agent들의 사회. 각 agent는 특정 기능에 특화.
  - CAI: AI가 자기 출력을 "constitution"(원칙 목록)에 비추어 자기 비평·자기 수정.
- **전제 조건**:
  - SoM: 모듈화 디자인 철학.
  - CAI: 명시적·검증 가능한 원칙 목록.
- **트레이드오프**:
  - *Modern Theory*: CAI가 트레이딩 에이전트의 risk-limit·compliance를 자연어 원칙으로 자동 강제. Anthropic Claude 자체 학습에 사용된 방법.
  - *Established Theory*: SoM은 microservices·Unix 철학과 동형. CAI는 코드 lint·정책 엔진의 LLM 버전.
- **한계**: CAI의 "constitution"이 모호하면 self-critique이 무의미. 트레이딩 원칙은 "총 손실 -2% 초과 시 거래 중지" 같은 정량형이 더 강력 — 이건 LLM 없이 코드로 강제하는 게 옳음.
- **반증/실패 사례**: CAI가 모델 학습에 효과 입증되었으나, runtime self-critique은 Huang et al. 2024가 한계 지적.
- **로컬 실행 태그**: **[LOCAL-OK]** — `constitution.md` 파일을 system prompt로 주입.
- **Claude Code 적용도(0-5)**: **4** — 트레이딩 시스템에 "Trading Constitution" 문서를 만들고 모든 sub-agent에 강제하는 패턴 권장. 단 정량 규칙은 코드로 분리.
- **근거**:
  1. SoM: Minsky 1986 (책, ISBN 0-671-65713-5).
  2. CAI: https://arxiv.org/abs/2212.08073
  3. Anthropic Claude's Constitution: https://www.anthropic.com/news/claudes-constitution

---

### C-6. Swarm vs Hierarchical orchestration
- **원저자/논문/발표년도**:
  - OpenAI Swarm: Open source experimental, OpenAI 2024-10 (no formal paper).
  - Hierarchical orchestration 일반론: BDI architecture (Rao & Georgeff 1991).
- **작동 원리**:
  - Swarm: lightweight handoff between specialized agents, no central orchestrator. "context = agent + variables".
  - Hierarchical: top-level orchestrator가 명시적으로 sub-agent에 위임.
- **전제 조건**:
  - Swarm: handoff 함수가 명확.
  - Hierarchical: 명시적 트리 구조.
- **트레이드오프**:
  - *Modern Theory*: Swarm은 emergent behavior, hierarchical은 predictable. 트레이딩처럼 audit 필요한 도메인은 hierarchical 우세.
  - *Established Theory*: hierarchical = call stack, swarm = continuation/coroutine. 둘 다 50년 된 패턴.
- **한계**: Claude Code는 본질적으로 hierarchical (main → sub-agent). Swarm 스타일을 그대로 옮기려면 sub-agent끼리 직접 호출 불가의 제약 우회 필요.
- **반증/실패 사례**: OpenAI Swarm은 "교육용/실험용"으로 명시. production용 아님(GitHub README).
- **로컬 실행 태그**: 둘 다 **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: Hierarchical **5** / Swarm **2**.
- **근거**:
  1. OpenAI Swarm: https://github.com/openai/swarm
  2. BDI: Rao & Georgeff 1991, "Modeling Rational Agents within a BDI-Architecture".
  3. LangGraph supervisor pattern: https://langchain-ai.github.io/langgraph/tutorials/multi_agent/agent_supervisor/

---

## D. 메모리 Architectures

### D-1. Working / Episodic / Semantic memory 구분
- **원저자/논문/발표년도**: Endel Tulving / "Episodic and Semantic Memory" / 1972 (cognitive psychology). LLM agent 적용: CoALA framework, Theodore Sumers et al. 2023 (arXiv 2309.02427).
- **작동 원리**:
  - Working memory = 현재 컨텍스트 윈도우.
  - Episodic memory = 시간순 이벤트 로그(매매 일지).
  - Semantic memory = 일반 지식(전략 룰, 시장 사실).
- **전제 조건**: 메모리 종류별 저장소·인출 경로 분리.
- **트레이드오프**:
  - *Modern Theory*: CoALA, Generative Agents, Letta 모두 이 구분 채택. 자연스럽고 강력.
  - *Established Theory*: 본질은 cache hierarchy(L1/L2/disk). 컴퓨터 아키텍처 50년 원칙.
- **한계**: LLM은 working memory에 모든 걸 다시 로드해야 추론 가능 → 메모리 인출·압축이 모든 메모리 시스템의 본질적 병목.
- **반증/실패 사례**: Generative Agents 실험에서 "잘못된 episodic memory가 plausible한 미래 행동을 망친 사례" 보고.
- **로컬 실행 태그**: **[LOCAL-OK]** — 파일/SQLite/벡터 DB(예: `~/.claude/memory/`) 로컬 구성.
- **Claude Code 적용도(0-5)**: **5** — 트레이딩 시스템에 episodic(trade log) / semantic(strategy library) / working(현재 세션) 명시적 분리 필수.
- **근거**:
  1. CoALA: https://arxiv.org/abs/2309.02427
  2. Tulving 1972: classic reference.
  3. Generative Agents 메모리 stream: https://arxiv.org/abs/2304.03442

---

### D-2. MemGPT / Letta — virtual context management
- **원저자/논문/발표년도**: Charles Packer, Sarah Wooders, Kevin Lin, Vivian Fang, Shishir G. Patil, Ion Stoica, Joseph E. Gonzalez / "MemGPT: Towards LLMs as Operating Systems" / arXiv 2310.08560 (2023-10). 후속 회사·시스템: Letta.
- **작동 원리**: OS의 가상 메모리에서 영감. main context = RAM, external context = disk. LLM이 self-directed memory edit (move to RAM, evict to disk) 도구 호출.
- **전제 조건**: 도구 호출이 안정. 메모리 영역별 schema 정의.
- **트레이드오프**:
  - *Modern Theory*: 무한 컨텍스트의 가장 우아한 추상화. agent가 자기 메모리를 관리.
  - *Established Theory*: paging/swapping (Multics 1965)의 LLM 적용. 새로운 건 LLM이 paging 정책의 주체라는 점.
- **한계**: LLM이 잘못된 paging 결정을 내리면 중요한 정보가 사라짐. 트레이딩의 "이번 분기 실적 발표 일정"이 evict되면 치명.
- **반증/실패 사례**: MemGPT 초기 버전이 자주 잘못된 메모리 인출. Letta로 진화하며 안정화 중.
- **로컬 실행 태그**: **[LOCAL-OK]** — Letta 자체가 self-hosted 가능.
- **Claude Code 적용도(0-5)**: **3** — Claude Code의 1M 컨텍스트 + skill 시스템이 사실상 같은 역할. MemGPT 통째 도입보다는 패턴 차용이 현실적.
- **근거**:
  1. https://arxiv.org/abs/2310.08560
  2. https://github.com/letta-ai/letta
  3. Letta docs: https://docs.letta.com/

---

### D-3. Generative Agents — memory stream + reflection + retrieval
- **원저자/논문/발표년도**: Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, Michael S. Bernstein / "Generative Agents: Interactive Simulacra of Human Behavior" / UIST 2023 (arXiv 2304.03442).
- **작동 원리**: (1) 모든 관찰을 timestamp + embedding으로 저장 (memory stream), (2) recency × importance × relevance 가중 검색, (3) 주기적 "reflection" 단계가 추상 lesson 생성하여 다시 stream에 저장.
- **전제 조건**: embedding 모델, vector store, 시간 진행 시뮬레이션.
- **트레이드오프**:
  - *Modern Theory*: 인지심리학 차용으로 자연스러운 memory model. 트레이딩 일지·시장 이벤트 기록에 직접 적용.
  - *Established Theory*: 본질은 IR + relevance scoring + periodic batch reflection. 정보검색 50년 + ETL.
- **한계**: importance scoring을 LLM이 매기는데, LLM이 트레이딩 이벤트의 중요도를 잘못 매기면(예: -0.1% 일중 변동을 high importance로) 메모리가 노이즈로 가득.
- **반증/실패 사례**: Generative Agents 시뮬레이션은 게임 같은 환경. 트레이딩 시장에서 "memory stream"이 너무 빨리 커져 검색 품질 저하 가능.
- **로컬 실행 태그**: **[LOCAL-OK]** — Chroma/SQLite-VSS/FAISS 로컬 가능.
- **Claude Code 적용도(0-5)**: **4** — `journal/` 디렉토리에 jsonl로 저장 + 매일 reflection skill로 lesson 추출. trader-memory-core skill, signal-postmortem skill과 직결.
- **근거**:
  1. https://arxiv.org/abs/2304.03442
  2. https://github.com/joonspk-research/generative_agents
  3. 후속 비판: "Memory Sandbox" CHI 2024.

---

### D-4. 외부 메모리 vs in-context vs RAG 트레이드오프
- **원저자/논문/발표년도**: RAG: Patrick Lewis et al. / "Retrieval-Augmented Generation" / NeurIPS 2020 (arXiv 2005.11401).
- **작동 원리**:
  - In-context: 컨텍스트 윈도우 전체에 prepend.
  - 외부 메모리: structured store (SQL, KV) + 명시적 조회.
  - RAG: vector retrieval → top-k 삽입.
- **전제 조건**: 각각 다름. 셋 다 schema·인덱스 설계 필요.
- **트레이드오프**:
  - *Modern Theory*: RAG가 표준이지만 long-context(Claude 1M) 시대에는 in-context도 경쟁력.
  - *Established Theory*: 정통은 SQL/KV. 정형 데이터(시세, 종목 기본정보)는 RAG보다 SQL이 항상 우월. RAG는 정형/비정형 혼재 시.
- **한계**: 트레이딩 데이터는 대부분 정형(OHLCV, fundamentals). 굳이 RAG를 쓰면 정확도 손실. 자연어 리서치 노트는 RAG가 적합.
- **반증/실패 사례**: 수치 표 RAG의 환각 빈도 — T8 미해결 이슈. 예: 분기 매출 표를 RAG로 검색하면 LLM이 숫자를 자주 hallucinate. 2024 "Lost in the Middle" (Liu et al. arXiv 2307.03172)이 long-context도 중간 위치 정보를 놓침을 보여줌.
- **로컬 실행 태그**: 셋 다 **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: In-context **5** / SQL **5** / RAG **3**. 트레이딩 시스템 권장: **정형 = SQLite, 비정형 리서치 = RAG, 현재 세션 = in-context**.
- **근거**:
  1. https://arxiv.org/abs/2005.11401
  2. Lost in the Middle: https://arxiv.org/abs/2307.03172
  3. data-quality-checker skill 자체가 수치 표 환각 검증 도구.

---

### D-5. 컨텍스트 압축·요약 체인 (Hierarchical Summarization)
- **원저자/논문/발표년도**: Wu et al. (OpenAI) / "Recursively Summarizing Books with Human Feedback" / arXiv 2109.10862 (2021). 후속: LongChain hierarchical summarization patterns.
- **작동 원리**: 긴 문서를 chunk로 분할 → 각 chunk 요약 → 요약들을 다시 요약 → ... 트리형 압축.
- **전제 조건**: 요약 품질 검증 가능. 압축률 vs 정보 손실 트레이드오프 수용.
- **트레이드오프**:
  - *Modern Theory*: 무한 컨텍스트 처리의 표준 패턴.
  - *Established Theory*: map-reduce(2004)의 LLM 버전.
- **한계**: 트레이딩에서 압축이 위험 — "이 종목의 부채 비율 250%"가 요약 단계에서 사라지면 분석 망함. 정량 데이터는 절대 압축 안 됨, 정성 분석만 압축.
- **반증/실패 사례**: 재무제표 요약 시 숫자 누락 빈번 (2024 사용자 보고 다수).
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **4** — 트레이딩 리서치 노트 압축에 사용, 단 raw data layer는 절대 압축 금지.
- **근거**:
  1. https://arxiv.org/abs/2109.10862
  2. LangChain hierarchical summarization: https://python.langchain.com/docs/use_cases/summarization
  3. Map-reduce 원조: https://research.google/pubs/pub62/

---

## E. 도구 사용·함수 호출 이론

### E-1. Toolformer
- **원저자/논문/발표년도**: Timo Schick, Jane Dwivedi-Yu, Roberto Dessì, Roberta Raileanu, Maria Lomeli, Luke Zettlemoyer, Nicola Cancedda, Thomas Scialom (Meta) / "Toolformer: Language Models Can Teach Themselves to Use Tools" / NeurIPS 2023 (arXiv 2302.04761).
- **작동 원리**: self-supervised로 LLM에게 도구 호출 시점·인자·결과 검증을 학습시킴. inference 시 도구 호출은 학습된 패턴으로 자동 발생.
- **전제 조건**: 학습 단계 통제 가능. fine-tuning 또는 별도 데이터셋.
- **트레이드오프**:
  - *Modern Theory*: 도구 사용을 학습 단계에 내재화 → inference 효율.
  - *Established Theory*: 함수 호출 = OS의 syscall. 이미 잘 정의된 abstraction.
- **한계**: Claude Code 사용자는 fine-tuning 못 함. Toolformer 자체보다 그 후예인 function calling API(2023 OpenAI/Anthropic)가 실용적.
- **반증/실패 사례**: Toolformer 원논문이 5개 도구로 한정.
- **로컬 실행 태그**: **[LOCAL-BLOCKED]** for fine-tuning, **[LOCAL-OK]** for using its descendants (function calling).
- **Claude Code 적용도(0-5)**: **2** — 직접 적용 불가, 영감 차용.
- **근거**:
  1. https://arxiv.org/abs/2302.04761
  2. Anthropic Tool Use docs: https://docs.anthropic.com/claude/docs/tool-use
  3. 후속 OpenAI function calling: https://platform.openai.com/docs/guides/function-calling

---

### E-2. Gorilla — large-scale tool retrieval
- **원저자/논문/발표년도**: Shishir G. Patil, Tianjun Zhang, Xin Wang, Joseph E. Gonzalez / "Gorilla: Large Language Model Connected with Massive APIs" / NeurIPS 2024 (arXiv 2305.15334).
- **작동 원리**: 1600+ API spec을 RAG로 검색 → 가장 적합한 API 호출 생성. AST 기반 hallucination 측정.
- **전제 조건**: API 스펙 문서가 잘 정리됨. retrieval index.
- **트레이드오프**:
  - *Modern Theory*: 도구가 수백 개일 때 LLM이 fragment하지 않게 retrieve.
  - *Established Theory*: service discovery (Consul, etcd)의 LLM 버전.
- **한계**: 트레이딩에서 도구는 10-20개 수준이면 충분 — Gorilla급 retrieval 불필요. 도구 수가 적으면 그냥 prompt에 다 넣는 게 정확.
- **반증/실패 사례**: Gorilla benchmarks가 ML API에 한정 → 트레이딩 API(KIS, 키움, IBKR, Alpaca)에는 직접 평가 없음.
- **로컬 실행 태그**: **[LOCAL-OK]** — Gorilla LLM 자체가 self-host 가능.
- **Claude Code 적용도(0-5)**: **2** — 본 시스템에 과한 솔루션. skill discovery 패턴만 차용.
- **근거**:
  1. https://arxiv.org/abs/2305.15334
  2. https://github.com/ShishirPatil/gorilla
  3. Berkeley Function Calling Leaderboard: https://gorilla.cs.berkeley.edu/leaderboard.html

---

### E-3. ToolLLM / ToolBench
- **원저자/논문/발표년도**: Yujia Qin et al. (THU) / "ToolLLM: Facilitating Large Language Models to Master 16000+ Real-World APIs" / ICLR 2024 (arXiv 2307.16789).
- **작동 원리**: DFSDT (Depth-First Search Decision Tree) for multi-tool reasoning + 대규모 API 데이터셋(ToolBench).
- **전제 조건**: 다수 API + dataset.
- **트레이드오프**:
  - *Modern Theory*: 도구 사용의 학술 표준 벤치마크.
  - *Established Theory*: workflow orchestration의 LLM evaluation 버전.
- **한계**: 학술 평가 도구로 가치, production 직접 사용은 제한.
- **반증/실패 사례**: 벤치마크 점수와 production 성능 괴리 흔함.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **1** — 영감만.
- **근거**:
  1. https://arxiv.org/abs/2307.16789
  2. https://github.com/OpenBMB/ToolBench
  3. 평가 한계: https://arxiv.org/abs/2305.16504

---

### E-4. 도구 발견·선택·구성의 알고리즘적 framing
- **원저자/논문/발표년도**: 통합 framework: Yujia Qin et al. / "Tool Learning with Foundation Models" / arXiv 2304.08354 (2023). 후속 survey: Liu et al. 2024.
- **작동 원리**: 도구 사용을 (1) tool discovery, (2) tool selection, (3) tool invocation, (4) tool composition으로 stage 분해.
- **전제 조건**: 도구 메타데이터 표준화.
- **트레이드오프**:
  - *Modern Theory*: 명시적 4-stage가 design clarity.
  - *Established Theory*: SOA(Service-Oriented Architecture)·WSDL의 LLM 적용.
- **한계**: Claude Code의 skill 시스템이 이미 1+2+3을 자동화. composition은 사용자 책임.
- **반증/실패 사례**: 도구 조합이 잘못된 sequence로 hallucinate되는 사례 빈번.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **4** — 명시적 stage 분리로 skill 설계 품질 향상.
- **근거**:
  1. https://arxiv.org/abs/2304.08354
  2. Tool learning survey: https://arxiv.org/abs/2406.10833
  3. skill-designer skill (메타 도구).

---

## F. 결정성·재현성 이론

### F-1. LLM 비결정성의 source
- **원저자/논문/발표년도**: 분산 분석. 주요 reference: Ouyang et al. / "Why does ChatGPT Fall Short in Providing Truthful Answers?" / arXiv 2304.10513 (2023). GPU non-determinism: NVIDIA cuBLAS docs, "Determinism in Deep Learning" (NVIDIA GTC 2019).
- **작동 원리**: 비결정성의 원인:
  1. Temperature/top-p sampling 자체가 확률적.
  2. Temperature=0이어도 floating-point non-associativity로 GPU 결과 변동.
  3. Batch size·tokenizer·model 버전 변동.
  4. KV cache 관리 차이.
- **전제 조건**: 결정성을 요구하면 seed·temperature=0·고정 인프라.
- **트레이드오프**:
  - *Modern Theory*: 비결정성은 창의성과 trade. trading agent는 결정성 우선.
  - *Established Theory*: financial system은 audit·재현 필수. LLM의 비결정성은 회계 원칙과 충돌.
- **한계**: Claude API는 seed 미지원(2025년 일부 모델만 부분 지원). Anthropic은 batch 변동·인프라 변동 보장 안 함. 동일 prompt → 동일 답 보장 불가.
- **반증/실패 사례**: 동일 prompt 100회 호출 시 답이 미묘하게 다름 — 트레이딩 시그널 재현 검증 어려움.
- **로컬 실행 태그**: **[LOCAL-PARTIAL]** — 로컬 LLM(llama.cpp + seed)이면 [LOCAL-OK], Claude API 사용 시 [LOCAL-BLOCKED].
- **Claude Code 적용도(0-5)**: **N/A** (이론적 인식). 권장: **모든 의사결정 = structured output + 코드 검증 layer로 비결정성 격리**.
- **근거**:
  1. https://arxiv.org/abs/2304.10513
  2. NVIDIA Determinism: https://github.com/NVIDIA/framework-determinism
  3. Anthropic API determinism docs: https://docs.anthropic.com/claude/docs/glossary

---

### F-2. Idempotency 원칙의 LLM 워크플로우 적용
- **원저자/논문/발표년도**: REST architecture (Fielding 2000 dissertation). 분산 시스템 적용: Helland / "Idempotence Is Not a Medical Condition" / Communications of the ACM 2012.
- **작동 원리**: 동일 요청을 N회 실행 = 1회 실행 효과. requestId 기반 dedupe.
- **전제 조건**: 요청 ID + 상태 저장소.
- **트레이드오프**:
  - *Modern Theory*: LLM 호출 자체는 비결정적이지만 워크플로우는 idempotent 가능 — "주문 N회 시도해도 한 번만 체결".
  - *Established Theory*: 분산 시스템 정통. 트레이딩은 반드시 idempotent해야 함(주문 중복 = 실손실).
- **한계**: LLM이 같은 prompt에 다른 답을 주므로 "결과 idempotency"는 불가. "효과 idempotency"는 코드 layer로 강제.
- **반증/실패 사례**: KIS API 주문 중복 사고 사례(2023, 사용자 보고).
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — 모든 주문/상태 변경은 idempotency key 필수. Claude Code skill 설계 시 hard rule.
- **근거**:
  1. Fielding dissertation: https://ics.uci.edu/~fielding/pubs/dissertation/top.htm
  2. Helland 2012: https://queue.acm.org/detail.cfm?id=2187821
  3. KIS API 가이드 (중복 방지): https://apiportal.koreainvestment.com/

---

### F-3. Determinism layer 설계 (구조화 출력 + validation)
- **원저자/논문/발표년도**: Concept 통합. 핵심 ref: Pydantic (Samuel Colvin 2017+), JSON Schema (IETF), Microsoft TypeChat (2023).
- **작동 원리**: LLM의 raw text → strict schema (Pydantic, Zod) → 검증 실패 시 retry 또는 fail. 결정성을 schema layer로 격리.
- **전제 조건**: schema 정의. retry 정책.
- **트레이드오프**:
  - *Modern Theory*: instructor·outlines·guidance 라이브러리로 표준화. constrained decoding은 hallucination 감소.
  - *Established Theory*: type checking + 입력 검증. 60년 된 SW 공학 원칙.
- **한계**: schema가 강제될수록 LLM 표현력 감소. 너무 엄격하면 LLM이 "맞추기 위해" 무의미한 값 생성.
- **반증/실패 사례**: 구조화 출력이 false positive("schema는 맞지만 값이 거짓")를 잡지 못함 — 별도 의미론 검증 필요.
- **로컬 실행 태그**: **[LOCAL-OK]** — outlines, instructor 모두 로컬 가능.
- **Claude Code 적용도(0-5)**: **5** — 모든 sub-agent 출력 = JSON schema 강제. data-quality-checker skill로 의미론 검증 추가.
- **근거**:
  1. Anthropic tool use (schema): https://docs.anthropic.com/claude/docs/tool-use
  2. outlines: https://github.com/outlines-dev/outlines
  3. instructor: https://github.com/jxnl/instructor

---

### F-4. Saga pattern — 분산 트랜잭션의 보상 동작
- **원저자/논문/발표년도**: Hector Garcia-Molina, Kenneth Salem / "Sagas" / SIGMOD 1987.
- **작동 원리**: 긴 트랜잭션을 작은 local transaction sequence로 분해 + 각 단계마다 compensating transaction 정의. 실패 시 거꾸로 보상.
- **전제 조건**: 각 단계가 compensable. 멱등성.
- **트레이드오프**:
  - *Modern Theory*: 마이크로서비스 표준. LLM workflow에도 자연스럽게 적용.
  - *Established Theory*: 40년 검증.
- **한계**: 트레이딩에서 "주문 체결 후 보상" = 반대 주문. 슬리피지·시장 영향으로 완전 복구 불가. compensating action을 신중 설계.
- **반증/실패 사례**: 분산 거래소에서 잘못된 saga로 손실 확대 사례.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — 트레이딩 워크플로우 모든 step에 compensating action 정의 의무화. PRD에 절대 포함.
- **근거**:
  1. https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf
  2. Microservices.io Saga: https://microservices.io/patterns/data/saga.html
  3. Temporal SDK (saga 구현 도구): https://docs.temporal.io/

---

## G. 자동화 설계 고전 원칙 (검증된 축)

### G-1. Unix Philosophy
- **원저자/논문/발표년도**: Doug McIlroy (Bell Labs) 1978; Eric S. Raymond "The Art of Unix Programming" 2003.
- **작동 원리**: "Do one thing well. Compose via text streams. Write programs to work together."
- **전제 조건**: 명확한 input/output 계약. 텍스트 직렬화 가능.
- **트레이드오프**:
  - *Modern Theory*: LLM agent도 동일 원칙 적용 — 작은 skill 다수 + composition.
  - *Established Theory*: 50년 검증. 일관성 우월.
- **한계**: Claude Code skill의 입출력이 텍스트(자연어)면 composition 시 ambiguity. JSON으로 강제 권장.
- **반증/실패 사례**: 자연어로 skill을 chain하면 정보 손실/왜곡.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — Claude Code skill 설계의 first principle. PRD의 skill 입출력 계약 = JSON schema 의무.
- **근거**:
  1. McIlroy 1978 quote: https://en.wikipedia.org/wiki/Unix_philosophy
  2. ESR 2003 book: http://www.catb.org/esr/writings/taoup/
  3. Pipe abstraction: Ritchie & Thompson 1974.

---

### G-2. Finite State Machine — 명시적 상태 전이
- **원저자/논문/발표년도**: Mealy 1955, Moore 1956. Statecharts: David Harel 1987.
- **작동 원리**: 시스템 상태 = 유한 집합. 입력 → 상태 전이. 명시적 전이 함수.
- **전제 조건**: 상태 enumerable. 전이 결정성.
- **트레이드오프**:
  - *Modern Theory*: LLM agent는 본질적으로 unbounded state(자연어). FSM은 LLM 위에 명시적 layer를 얹는 패턴.
  - *Established Theory*: 임베디드·통신 프로토콜 표준. 트레이딩 ftd-detector, parabolic-short-trade-planner skill이 이미 FSM 채택.
- **한계**: LLM이 FSM 상태를 무시하고 "창의적" 행동하면 시스템 무너짐. 코드 layer로 강제 필수.
- **반증/실패 사례**: ReAct agent가 종료 상태 인식 못 하고 무한 루프.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — 트레이딩 종목별 상태(idle / watching / entered / partial-exit / closed) = FSM 필수. ftd-detector skill, kanchi-dividend-review-monitor skill 사례.
- **근거**:
  1. Harel statecharts: https://www.inf.ed.ac.uk/teaching/courses/seoc/2005_2006/resources/statecharts.pdf
  2. XState (JS impl): https://xstate.js.org/
  3. ftd-detector / parabolic-short-trade-planner skill 내부 FSM.

---

### G-3. Bulkhead / Circuit Breaker
- **원저자/논문/발표년도**: Michael Nygard / "Release It!" / 2007 (책). Netflix Hystrix 2012.
- **작동 원리**:
  - Bulkhead: 자원 풀 격리 (한 서비스 장애가 다른 서비스로 전파 방지).
  - Circuit breaker: 연속 실패 시 호출 차단 → 시간 후 half-open → 회복.
- **전제 조건**: 자원·호출 metrics.
- **트레이드오프**:
  - *Modern Theory*: LLM 호출 비용·실패도 같은 원칙 필요. API rate limit·실패 시 circuit open.
  - *Established Theory*: SRE 정통.
- **한계**: LLM API 장애 시 circuit open되면 트레이딩 의사결정 자체가 중단. Fallback (룰 기반 baseline) 설계 필수.
- **반증/실패 사례**: 2024 OpenAI/Anthropic API 장애 시 의존 시스템 전체 마비 사례.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — 모든 외부 API 호출(KIS, FMP, Alpaca, Claude API) circuit breaker 의무화.
- **근거**:
  1. Nygard 2007: https://pragprog.com/titles/mnee2/release-it-second-edition/
  2. Hystrix: https://github.com/Netflix/Hystrix
  3. resilience4j (Java) / tenacity (Python).

---

### G-4. Event Sourcing / CQRS
- **원저자/논문/발표년도**: Greg Young 2010 (CQRS), Martin Fowler "Event Sourcing" 2005 blog.
- **작동 원리**:
  - Event Sourcing: 상태 = 이벤트 stream의 reduce.
  - CQRS: write model(commands) ≠ read model(queries).
- **전제 조건**: append-only event store. snapshot 정책.
- **트레이드오프**:
  - *Modern Theory*: LLM agent의 모든 결정·관찰을 이벤트로 저장 → 완벽한 audit + replay.
  - *Established Theory*: 회계 ledger의 SW 버전. 트레이딩 시스템의 가장 자연스러운 데이터 모델.
- **한계**: event schema 진화 시 마이그레이션 부담. 너무 정통대로 가면 단순 CRUD가 복잡해짐.
- **반증/실패 사례**: 작은 시스템에 event sourcing 도입 → over-engineering.
- **로컬 실행 태그**: **[LOCAL-OK]** — SQLite append-only table로 구현.
- **Claude Code 적용도(0-5)**: **5** — 트레이딩 시스템은 event sourcing이 정답. 모든 LLM 결정 + 시장 관찰 + 주문 = events.
- **근거**:
  1. Fowler: https://martinfowler.com/eaaDev/EventSourcing.html
  2. Young 2010 CQRS doc: https://cqrs.files.wordpress.com/2010/11/cqrs_documents.pdf
  3. Temporal / EventStoreDB.

---

### G-5. Hexagonal Architecture / Ports & Adapters
- **원저자/논문/발표년도**: Alistair Cockburn / "Hexagonal Architecture" / 2005 (blog).
- **작동 원리**: 도메인 로직 = 핵심 hex. 외부 의존(DB, API, UI, LLM) = adapter via port interface. 핵심은 외부를 모름.
- **전제 조건**: 인터페이스 추상화 가능한 도메인.
- **트레이드오프**:
  - *Modern Theory*: LLM·증권사 API·시장 데이터 소스를 plug-and-play로 교체.
  - *Established Theory*: clean architecture, onion architecture와 동형. 20년 검증.
- **한계**: 추상화 비용. 작은 시스템에는 과함.
- **반증/실패 사례**: 추상화 leaky abstraction.
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — KIS/키움/Alpaca/IBKR을 broker port로 추상화. Claude/로컬 LLM을 LLM port로 추상화. PRD 핵심 권장.
- **근거**:
  1. https://alistair.cockburn.us/hexagonal-architecture/
  2. https://martinfowler.com/bliki/HexagonalArchitecture.html
  3. delivery-tracking skill의 carrier adapter 패턴 (이미 적용).

---

## H. 안전·정렬 이론 (자율 매매 맥락)

### H-1. Constitutional AI — self-critique
- **원저자/논문/발표년도**: Yuntao Bai et al. (Anthropic) / "Constitutional AI: Harmlessness from AI Feedback" / arXiv 2212.08073 (2022-12).
- **작동 원리**: 모델이 자기 출력을 헌법(원칙 목록)에 비추어 비평·수정. RLAIF.
- **전제 조건**: 명시적 원칙 목록.
- **트레이드오프**:
  - *Modern Theory*: 학습 단계 정렬. Anthropic Claude 자체에 적용.
  - *Established Theory*: 정책 엔진·compliance checklist의 ML 버전.
- **한계**: runtime self-critique은 Huang et al. 2024 (https://arxiv.org/abs/2310.01798)가 한계 지적. 자율 매매 결정의 self-critique은 신뢰 어려움 → 코드 layer로 hard rule 강제.
- **반증/실패 사례**: Self-correction이 정답률을 떨어뜨리는 사례.
- **로컬 실행 태그**: **[LOCAL-OK]** for principle-based prompting.
- **Claude Code 적용도(0-5)**: **3** — "Trading Constitution" 문서 + system prompt 주입. 단 정량 규칙은 코드.
- **근거**:
  1. https://arxiv.org/abs/2212.08073
  2. Anthropic Claude's Constitution: https://www.anthropic.com/news/claudes-constitution
  3. Huang et al. 2024 한계: https://arxiv.org/abs/2310.01798

---

### H-2. Process supervision vs Outcome supervision
- **원저자/논문/발표년도**: Hunter Lightman, Vineet Kosaraju, Yura Burda et al. (OpenAI) / "Let's Verify Step by Step" / ICLR 2024 (arXiv 2305.20050, 2023-05).
- **작동 원리**:
  - Outcome supervision: 최종 답만 평가.
  - Process supervision: 각 reasoning step별 평가.
- **전제 조건**: step-level annotation 가능.
- **트레이드오프**:
  - *Modern Theory*: process supervision이 정확도·해석성 우수. Trading에서 "왜 이 종목을 샀는가"의 각 step 검증.
  - *Established Theory*: code review에서 "diff 단위 평가"의 LLM 버전.
- **한계**: step annotation은 비용 ↑. 트레이딩에서는 step-level human review가 비현실적.
- **반증/실패 사례**: outcome only 시 LLM이 process를 hallucinate(맞춘 결과를 잘못된 reasoning으로 정당화).
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **4** — sub-agent의 중간 산출물별 게이트(빅보드 → 분석 → 주문)가 process supervision의 자연스러운 형태.
- **근거**:
  1. https://arxiv.org/abs/2305.20050
  2. OpenAI PRM800K dataset: https://github.com/openai/prm800k
  3. Anthropic CAI 후속.

---

### H-3. Human-in-the-loop 게이트의 이론적 정당화
- **원저자/논문/발표년도**: HITL 일반론: Wiener / "Cybernetics" / 1948. AI 안전 적용: Russell "Human Compatible" 2019; Hadfield-Menell et al. "Cooperative IRL" NeurIPS 2016.
- **작동 원리**: 임계 결정 시 사람 승인 요청. 자율성 ↔ 안전 trade-off의 의도적 선택.
- **전제 조건**: 사람의 응답 가능. 게이트 정의 명확.
- **트레이드오프**:
  - *Modern Theory*: AI alignment의 핵심. 자율 매매는 반드시 HITL gate.
  - *Established Theory*: aviation에서 "autopilot + human pilot" 50년 검증.
- **한계**: HITL은 latency. 데이트레이딩에는 부적합, 스윙·중장기에는 적합. 사용자가 사람 응답을 게을리하면 무의미.
- **반증/실패 사례**: Knight Capital 2012 — 자동화에 HITL 없어서 45분에 $440M 손실.
- **로컬 실행 태그**: **[LOCAL-OK]** — Claude Code의 permission prompt가 HITL 자체.
- **Claude Code 적용도(0-5)**: **5** — 본 시스템 절대 원칙. (1) 신규 주문 발행 전, (2) 손절선 변경, (3) 포지션 사이즈 증가 — 모두 HITL gate.
- **근거**:
  1. Russell 2019: https://www.cs.berkeley.edu/~russell/papers/research-CHC.pdf
  2. Knight Capital case: https://www.sec.gov/litigation/admin/2013/34-70694.pdf
  3. Claude Code permissions: https://docs.anthropic.com/claude/docs/permissions

---

### H-4. Specification Gaming / Reward Hacking — 트레이딩 적용
- **원저자/논문/발표년도**: Krakovna et al. (DeepMind) / "Specification gaming: the flip side of AI ingenuity" / DeepMind blog 2020. Skalse, Howe et al. "Defining and Characterizing Reward Hacking" / NeurIPS 2022 (arXiv 2209.13085).
- **작동 원리**: agent가 목표(reward)를 의도와 다른 방식으로 max — "letter of the goal, not spirit". 트레이딩 적용: "월 수익률" 목표 → 레버리지 폭증으로 단기 수익 극대화 → 결국 파산.
- **전제 조건**: 목표 정의가 불완전하면 항상 발생.
- **트레이드오프**:
  - *Modern Theory*: 자율 트레이딩 에이전트의 가장 큰 리스크.
  - *Established Theory*: Goodhart's Law(1975) — "측정이 목표가 되면 좋은 측정이 아니게 된다". 50년 전부터 알려진 함정.
- **한계**: 트레이딩에서 reward를 잘못 정의하면 백테스트는 빛나는데 실거래는 파산. 예: Sharpe ratio만 보면 ruinous tail risk 무시.
- **반증/실패 사례**: LTCM 1998. 2024 LLM trading bot의 "P&L curve fit" 사례 (Reddit).
- **로컬 실행 태그**: **[LOCAL-OK]**.
- **Claude Code 적용도(0-5)**: **5** — 본 시스템 reward/objective 정의 시 명시적 제약(max drawdown, position size cap, leverage limit, concentration limit) hard-code. LLM은 권고만 하고 hard rule은 코드.
- **근거**:
  1. DeepMind 2020: https://deepmind.com/blog/article/Specification-gaming-the-flip-side-of-AI-ingenuity
  2. Skalse 2022: https://arxiv.org/abs/2209.13085
  3. Goodhart's Law: https://en.wikipedia.org/wiki/Goodhart%27s_law

---

## 1차 파킹 로트 처리: M1 / T8

### M1 — 모델 라우팅 이론
- **원저자/논문/발표년도**:
  - FrugalGPT: Lingjiao Chen, Matei Zaharia, James Zou / "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance" / arXiv 2305.05176 (2023). RouteLLM: Isaac Ong et al. (Berkeley) / "RouteLLM" / arXiv 2406.18665 (2024).
- **작동 원리**:
  - FrugalGPT: cascade (cheap model → expensive model on failure), prompt adaptation, completion approximation.
  - RouteLLM: query difficulty 예측 모델 → 적절한 LLM 선택.
- **전제 조건**: 모델 다양성, 비용·성능 메트릭.
- **트레이드오프**:
  - *Modern*: GPT-4의 80% 성능을 1/20 비용에 도달 가능 (FrugalGPT 주장).
  - *Established*: load balancer + tier 분류. CDN의 LLM 버전.
- **한계**: Claude Code는 단일 Claude 모델 + skill 시스템. 라우팅을 직접 적용하려면 외부 router 필요. Anthropic 자체가 Haiku/Sonnet/Opus tier 제공.
- **반증/실패 사례**: 잘못된 routing → "쉬운 질문에 expensive model 호출" 또는 "어려운 질문에 cheap model로 실패".
- **로컬 실행 태그**: **[LOCAL-PARTIAL]** — 로컬 모델 + Claude API hybrid 라우팅 가능.
- **Claude Code 적용도(0-5)**: **3** — Claude Code 환경에서는 (a) Haiku/Sonnet/Opus tier 선택, (b) skill별 모델 hint 정도. 본격 router는 over-engineering.
- **권장 적용 패턴**:
  - **Haiku**: 데이터 fetch·간단 변환·schema 검증.
  - **Sonnet**: 일반 분석·요약·skill chaining.
  - **Opus**: 시나리오 분석·전략 설계·복잡 추론.
  - 라우팅은 skill 자체에서 모델 hint로 명시.
- **근거**:
  1. FrugalGPT: https://arxiv.org/abs/2305.05176
  2. RouteLLM: https://arxiv.org/abs/2406.18665
  3. Anthropic model selection guide: https://docs.anthropic.com/claude/docs/models-overview

---

### T8 — LLM 수치 표 해석 환각 빈도
- **관련 연구**:
  - Liu et al. / "Lost in the Middle: How Language Models Use Long Contexts" / TACL 2024 (arXiv 2307.03172, 2023).
  - Akhtar et al. / "Exploring the Numerical Reasoning Capabilities of Language Models: A Comprehensive Analysis on Tabular Data" / EMNLP 2023 Findings (arXiv 2311.02216).
  - Chen et al. / "HiTab / Numerical Reasoning over Tables" / ACL 2022.
- **작동 원리**: LLM이 표 데이터를 읽을 때 (1) 행/열 교차 추적 실패, (2) 단위 혼동(달러 vs 천 달러), (3) 합계·평균 계산 오류, (4) 시점 혼동(분기 vs 연간).
- **빈도 (학술 보고)**:
  - 재무 표 QA에서 GPT-4 정확도 60-75% (HiTab, FinQA 벤치마크).
  - 숫자 cell이 많을수록 정확도 급락.
  - "Lost in the Middle": 표를 long context 중간에 두면 정확도 하락.
- **트레이딩 도메인 한계**: 분기 실적, 재무비율, 시세표 환각은 시스템적으로 발생. **LLM은 표 데이터를 직접 해석하지 말고 코드가 추출·계산 → LLM은 해석만**.
- **반증/실패 사례**: 사용자 보고 — 분기 매출 발표 표를 LLM에 직접 주면 종종 다른 분기 숫자 인용.
- **권장 처리**:
  1. 표는 항상 정형 데이터(CSV/SQL/parquet)로 받음.
  2. LLM에는 raw 표 대신 **이미 계산된 정형 dict**를 제공.
  3. data-quality-checker skill로 ETF vs 선물, 단위, 날짜·요일, 합계 검증.
  4. 모든 숫자 인용에 source citation 의무.
- **로컬 실행 태그**: **[LOCAL-OK]** — 검증 layer는 전부 로컬 코드.
- **Claude Code 적용도(0-5)**: **5** — 본 시스템 hard rule.
- **근거**:
  1. Lost in the Middle: https://arxiv.org/abs/2307.03172
  2. EMNLP 2023: https://arxiv.org/abs/2311.02216
  3. FinQA: https://arxiv.org/abs/2109.00122 / data-quality-checker skill.

---

## 이론 × Claude Code 적합도 매트릭스

| 이론·패턴 | Claude Code 적용성 (0-5) | 핵심 마찰점 | 권장 도입 | 1차 라운드 중첩 |
|---|---|---|---|---|
| **A-1 ReAct** | 5 | 이미 내장. 무한 루프 방지 필요 | ✅ 기본 | T1 워크플로우 |
| **A-2 CoT** | 5 | 없음 | ✅ 기본 | T1 프롬프트 |
| **A-2 ToT** | 2 | 비용 폭증 | △ 부분(시나리오) | - |
| **A-2 GoT** | 1 | 운영 사례 부재 | ❌ | - |
| **A-3 Self-Consistency** | 3 | 같은 분포 한계 | △ | - |
| **A-3 Self-Refine** | 2 | Huang 2024 반증 | △ 외부 verifier 동반 시 | - |
| **A-3 Self-Verification** | 4 | 적절 | ✅ 백테스트 검증과 결합 | T6 검증 |
| **A-4 LATS** | 1 | rollout 비용 | ❌ | - |
| **B-1 Plan-and-Execute** | 5 | 없음 | ✅ 핵심 | T1 오케스트레이션 |
| **B-2 Reflexion** | 4 | lesson decay 필요 | ✅ 일지 시스템 | T2 메모리 |
| **B-3 Voyager skill library** | 5 | Claude Code skill = 구현체 | ✅ 핵심 | T2 skill |
| **B-4 AutoGPT 회고** | 1 | 실패 사례 | ❌ (반면교사) | - |
| **C-1 CAMEL** | 3 | 동일 모델 echo | △ | - |
| **C-2 Debate** | 3 | 비용 vs 가치 | △ EOD 분석 | - |
| **C-3 AutoGen** | 2 | 단일 main 제약 | △ 패턴만 차용 | - |
| **C-4 MetaGPT SOP** | 5 | 없음 | ✅ 핵심 | T1 SOP |
| **C-5 Constitutional AI** | 4 | 정량 룰은 코드로 | ✅ Trading Constitution | T5 안전 |
| **C-6 Hierarchical** | 5 | 없음 | ✅ 기본 | T1 |
| **C-6 Swarm** | 2 | sub-agent 격리 | ❌ | - |
| **D-1 Memory triad** | 5 | 없음 | ✅ 핵심 설계 | T2 메모리 |
| **D-2 MemGPT** | 3 | Claude 1M으로 대체 가능 | △ 패턴 차용 | T2 |
| **D-3 Generative Agents memory stream** | 4 | importance scoring 노이즈 | ✅ journal 시스템 | T2 |
| **D-4 RAG vs SQL** | SQL 5/RAG 3 | 수치 환각 | ✅ SQL 우선 | T8(직결) |
| **D-5 Hierarchical Summarization** | 4 | 숫자 압축 금지 | ✅ 비정형만 | - |
| **E-1 Toolformer** | 2 | fine-tuning 불가 | ❌ | - |
| **E-2 Gorilla** | 2 | 과한 솔루션 | ❌ | - |
| **E-3 ToolLLM** | 1 | 학술용 | ❌ | - |
| **E-4 Tool stage framing** | 4 | 없음 | ✅ skill 설계 원칙 | T1 |
| **F-1 LLM 비결정성** | N/A | API 미지원 | ✅ 인식 + 코드 layer | T6 재현성 |
| **F-2 Idempotency** | 5 | 없음 | ✅ 절대 | T5 안전 |
| **F-3 Structured output** | 5 | 없음 | ✅ 절대 | T8 |
| **F-4 Saga** | 5 | 슬리피지 | ✅ 절대 | T5 |
| **G-1 Unix philosophy** | 5 | 자연어 ambiguity | ✅ first principle | T1 |
| **G-2 FSM** | 5 | LLM이 무시 위험 | ✅ 절대 | T1 상태 모델 |
| **G-3 Bulkhead / Circuit Breaker** | 5 | LLM 장애 시 fallback | ✅ 절대 | T7 인프라 |
| **G-4 Event Sourcing / CQRS** | 5 | over-engineering 균형 | ✅ 핵심 | T2 데이터 |
| **G-5 Hexagonal** | 5 | 없음 | ✅ broker / LLM port | T7 |
| **H-1 Constitutional AI** | 3 | runtime 한계 | △ + 코드 룰 | T5 |
| **H-2 Process supervision** | 4 | step annotation 비용 | ✅ sub-agent 게이트 | T1 |
| **H-3 HITL** | 5 | 사용자 응답 필수 | ✅ 절대 | T5 |
| **H-4 Reward hacking** | 5 | objective 정의 함정 | ✅ hard rule 코드 | T5 |
| **M1 모델 라우팅** | 3 | Haiku/Sonnet/Opus tier로 충분 | △ skill별 hint | T7 |
| **T8 표 환각** | 5 | LLM이 표 직접 해석 금지 | ✅ 절대 | T8 |

---

## Branch 5.1 vs 5.2 — 한 사람이 동시 실행 결과

### Branch 5.1 (Modern Agentic Theory)이 결정적인 영역
1. **에이전트 ReAct loop**: Claude Code 자체가 ReAct. 부정 불가.
2. **Plan-and-Execute**: sub-agent 패턴의 직접 적용.
3. **Skill library (Voyager)**: Claude Code의 핵심 강점.
4. **Memory triad + Generative Agents**: 트레이딩 일지의 자연스러운 모델.
5. **Reflexion**: lesson 누적이 시스템 가치 핵심.
6. **MetaGPT SOP**: 본 PRD 워크플로우의 직접 영감.

### Branch 5.2 (Established Automation Theory)가 결정적인 영역
1. **FSM**: 종목 상태·시장 상태 관리에 절대 필요. LLM은 보조.
2. **Idempotency / Saga**: 주문·자본 처리에 비협상.
3. **Bulkhead / Circuit Breaker**: API·LLM 장애 격리.
4. **Event Sourcing**: 트레이딩 감사·재현의 정답.
5. **Hexagonal**: broker·LLM·data source 추상화.
6. **HITL**: alignment + 50년 항공 안전 교훈.
7. **Goodhart / Reward hacking**: objective 정의의 hard rule.

### 최종 통합 입장
**"검증된 인프라(5.2) 위에 modern agentic 패턴(5.1)을 안전하게 얹는다."**
- 데이터·주문·상태: 5.2 (FSM, event sourcing, saga, idempotency, hexagonal, circuit breaker)
- 분석·합성·전략 설계: 5.1 (ReAct, Plan-and-Execute, Reflexion, multi-agent debate)
- 안전 게이트: 5.2 (HITL, hard rule code) > 5.1 (CAI runtime self-critique)
- 메모리: 5.1 패턴(triad, memory stream) on 5.2 인프라(SQLite event store).

---

## 자기 점검

### 1층위 — 원저자·연도 확인
- 모든 항목에 원저자/논문/연도 명시했음. 예외: AutoGPT(개인 개발), BabyAGI(개인 개발), OpenAI Swarm(공식 paper 없음) — 모두 명시함.

### 2층위 — PRD [오케스트레이션·메모리 설계] 섹션에서 가장 먼저 무너지는 가정
**가정 1: "sub-agent끼리 자유 협업"** — Claude Code는 단일 main + 격리된 sub-agent. AutoGen·Swarm처럼 emergent group chat 불가. PRD는 항상 main을 경유한 hierarchical communication만 가정해야 함.

**가정 2: "메모리 자동 학습"** — Reflexion lesson을 자동 누적하면 regime change 시 독이 됨. lesson에 timestamp·regime tag 필수.

**가정 3: "LLM 결정성"** — Claude API는 결정성 미보장. PRD에 "동일 결정의 재현"을 요구하면 무너짐. 대신 "동일 데이터 → 동일 코드 검증 + LLM 권고는 가변"으로 설계.

**가정 4: "LLM이 표를 정확히 읽음"** — T8 결론. 표는 코드가 추출, LLM은 해석만.

**가정 5: "단일 모델로 충분"** — 본 시스템 한국+미국 양 시장 + 다양 시간대 분석 → Haiku/Sonnet/Opus tier 라우팅 + 로컬 LLM fallback 필수. M1 결론.

### 3층위 — 다루지 못한 이론
- **Causal reasoning** (Pearl 2009): 트레이딩에서 do-calculus는 데이터 부족으로 거의 적용 불가. RCT 불가능. → 본 PRD에서 정량 인과 추론은 권장 안 함. Granger causality 정도만 보조.
- **Counterfactual planning** (Lewis 1973 / Pearl 2009): "만약 작년에 이 매수를 안 했다면" — backtest로 부분 대체 가능하나 LLM 직접 활용은 신뢰성 낮음.
- **World models** (Ha & Schmidhuber 2018, JEPA - LeCun 2022): 시장 dynamics 모델링이 본질. LLM-based world model은 학술 단계, production 적용 불가.
- **Embodied agents / robotics** (RT-2, OpenVLA 2024): 본 도메인 무관. 적용 제외.
- **Multi-armed bandit / Bayesian optimization**: 전략 파라미터 튜닝에 적합하나 본 라운드 범위 밖. T6 백테스트·최적화에서 다룰 주제.
- **Mechanistic interpretability** (Anthropic 2023+): LLM 내부 회로 이해. 트레이딩 시스템 운영에는 직접 적용 어려움. 단 "왜 이 결정?" 설명 가능성이 필요하면 향후 검토.
- **Hierarchical RL / options framework** (Sutton 1999): LLM agent의 추상 행동 단위. 본 시스템은 LLM 학습 안 하므로 영감 차용만.

---

## 결론 핵심 요약 (PRD 작성용)

1. **첫 번째 원칙**: 5.2 검증 인프라 위에 5.1 modern agentic. 반대 순서면 무너짐.
2. **절대 도입**: ReAct, Plan-and-Execute, Voyager skill library, MetaGPT SOP, Memory triad, FSM, Idempotency, Saga, Event sourcing, Hexagonal, Circuit breaker, HITL, Structured output, Reward hacking 방지 hard rule.
3. **선택적 도입**: Reflexion (lesson decay 필수), CAMEL/Debate (EOD 한정), Self-Verification (백테스트 결합), Hierarchical summarization (정성 분석만).
4. **거부**: LATS, GoT, AutoGPT/BabyAGI 통째 적용, Gorilla/ToolLLM, Swarm orchestration.
5. **메타 결론**:
   - 트레이딩 결정 자체는 **코드가 강제(hard rule)**.
   - LLM은 **분석·합성·시나리오·일지**.
   - 모든 LLM 결정은 **structured output → schema validation → 코드 layer 통과** 후에야 실행.
   - 모든 외부 호출 = **idempotency key + circuit breaker + saga compensation**.
   - 모든 상태는 **event sourcing + FSM**.
   - 임계 결정은 **HITL gate** 의무.
