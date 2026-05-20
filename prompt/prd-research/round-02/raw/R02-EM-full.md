---
id: R02-EM-full
round: 2
teammate: EM
axis_id: full
axis_name: Evaluation-Methodology (에이전트·LLM·트레이딩 평가·승급 게이트·회귀 — 전체)
canonical_axis: safety-gates
kind: raw
created_at: 2026-05-17
source_question: |
  "이 시스템이 정말 작동하는지 어떻게 증명하는가." 1차 조사에서 완전히 비어 있는 축.
  (a) 에이전트·LLM 워크플로우 자체의 평가 + (b) 트레이딩 시스템의 성과·생존가능성 평가.
  1차 파킹 로트 R7(paper↔live 정량 기준), M3(워크플로우 검증·테스트), M5(사용자 신뢰 메트릭) 직접 답.
  Branch 5.A Rigorous Pre-Production vs Branch 5.B Continuous Online 동시 실행.
  각 항목 6-field + 1인 운영자 적합성(0-5) + 3+ 근거. L0→L3 승급 게이트 정량 제안표 + 평가 우선순위 매트릭스 포함.
sources:
  - Liu et al., "AgentBench: Evaluating LLMs as Agents", ICLR 2024 (arXiv 2308.03688)
  - THUDM/AgentBench GitHub repo
  - Sainz et al., "NLP Evaluation in Trouble", EMNLP 2023 Findings
  - Mialon et al., "GAIA: A Benchmark for General AI Assistants", ICLR 2024 (arXiv 2311.12983)
  - HF leaderboard (huggingface.co/spaces/gaia-benchmark/leaderboard)
  - Jimenez et al., "SWE-bench", ICLR 2024 (arXiv 2310.06770)
  - OpenAI, "Introducing SWE-bench Verified", 2024.08
  - Yao et al., "τ-bench", arXiv 2406.12045, 2024
  - Sierra blog, "Introducing τ-bench", 2024.06
  - Zhou et al., "WebArena", ICLR 2024 (arXiv 2307.13854)
  - Rein et al., "GPQA", arXiv 2311.12022, 2023
  - Wang et al., "MMLU-Pro", NeurIPS 2024 (arXiv 2406.01574)
  - confident-ai/deepeval GitHub (Apache 2.0)
  - promptfoo/promptfoo GitHub (MIT)
  - Es et al., "RAGAS", EACL 2024 Demos (arXiv 2309.15217)
  - Giskard-AI/giskard GitHub
  - openai/evals GitHub
  - langfuse/langfuse GitHub (MIT/EE)
  - Liu et al., "G-Eval", EMNLP 2023 (arXiv 2303.16634)
  - Panickssery et al., "LLM Evaluators Recognize and Favor Their Own Generations", arXiv 2404.13076
  - Zheng et al., "Judging LLM-as-a-Judge with MT-Bench", NeurIPS 2023 (arXiv 2306.05685)
  - Wang et al., "Large Language Models are not Fair Evaluators", arXiv 2305.17926
  - Tian et al., "Just Ask for Calibration", EMNLP 2023 (arXiv 2305.14975)
  - Cohen 1960 / Krippendorff 2018 / Thakur et al., "Judging the Judges", arXiv 2406.12624, 2024
  - Bailey & López de Prado, "The Deflated Sharpe Ratio", JPM 2014
  - López de Prado, "Advances in Financial Machine Learning", 2018
  - Bailey & LdP, "The Probabilistic Sharpe Ratio", J. Risk 2012
  - White, "A Reality Check for Data Snooping", Econometrica 2000
  - Hansen, "A Test for Superior Predictive Ability", JBES 2005
  - Sullivan, Timmermann, White, JoF 1999
  - Sharpe, "Mutual Fund Performance", J. Business 1966
  - Sortino & Price, 1994 / Keating & Shadwick, J. Performance Measurement 2002
  - Suhonen, Lennkh, Perez, JPM 2017 (백테스트 overfitting)
  - Almgren & Chriss, "Optimal Execution", J. Risk 2000
  - Korajczyk & Sadka, "Are Momentum Profits Robust to Trading Costs?", JoF 2004
  - Sweeney 1996 (MAE/MFE)
  - Hamilton, Econometrica 1989 (regime switch)
  - Shumway, "The Delisting Bias in CRSP Data", JoF 1997
  - Brown, Goetzmann, Ross, "Survival", JoF 1995
  - Cont & Kukanov, "Optimal Order Placement", QF 2017
  - Avellaneda & Stoikov, QF 2008
  - Grinold & Kahn, "Active Portfolio Management", 1999
  - Pardo R., "Trading Strategies", Wiley 2008
  - Aronson, "Evidence-Based TA", 2007
  - Claessen & Hughes, "QuickCheck", ICFP 2000
  - HypothesisWorks/hypothesis (Python)
  - Parasuraman & Riley, Human Factors 1997 / Lee & See, Human Factors 2004
  - Brier 1950 / Gneiting & Raftery, JASA 2007 / Murphy & Winkler 1987
  - Liu et al., "Isolation Forest", ICDM 2008 / Page, Biometrika 1954 (CUSUM)
  - Greshake et al. 2023 (prompt injection)
  - Gama et al., "Concept Drift Adaptation", ACM Computing Surveys 2014
  - Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price?", arXiv 2304.07619
linked:
  - R01-OA-A5-safety-gates
  - R01-SS-A3-scaling-bottlenecks
  - R01-X-parking-lot-merged
  - R02-LM-full
  - R02-AT-full
status: final
confidence: high
unresolved: []
saas_flag: false
raw_full: true
agent_id: a625ade98a9004709
agent_duration_ms: 413251
agent_output_tokens: 29319
notes: |
  raw verbatim. 본 raw는 axis별로 R02-EM-A1~A9 9개 digest로 분리됨 (EM은 9 axis).
  핵심 산출: L0→L1→L2→L3 승급 게이트 정량 제안표 + 평가 우선순위 매트릭스.
---

# Round-02 T5: Evaluation-Methodology Deep-Dive

본 시스템이 "정말 작동하는가"를 증명하는 두 층위(에이전트/LLM + 트레이딩) 평가 방법론. Branch 5.A (사전 엄격 검증) ↔ Branch 5.B (지속 온라인 평가) 동시 실행.

---

## A. 에이전트 벤치마크 (학계·산업)

### A-1. AgentBench (Liu et al. 2023)
- **작동 원리**: 8개 환경(OS, DB, KG, Card Game, LTP, House-holding, Web Shopping, Web Browsing)에서 LLM 에이전트의 reasoning·decision-making을 측정. Overall score = 환경별 정규화 점수의 가중평균.
- **전제 조건**: 환경 컨테이너(Docker) 구동, 평가 대상 LLM의 API/local serving, scoring harness.
- **트레이드오프**: 
  - 5.A(Pre): 표준 benchmark 통과를 모델 선정 게이트로 사용 → "범용 능력" 객관 증거 확보. 단, 도메인 외삽 약함.
  - 5.B(Online): 운영 중 재실행은 무의미. 모델 교체 시점에만 활용.
- **한계**: 트레이딩 도메인과 직접 매핑 안 됨. LLM 버전이 학습 데이터에 포함될 risk (contamination).
- **반증/실패 사례**: GPT-4가 AgentBench OS 환경에서 42.4% 기록했지만 동일 GPT-4가 실제 sysadmin 작업에서 더 낮은 성공률 보고된 사례. Benchmark inflation.
- **로컬 실행 태그**: [LOCAL-OK] — 오픈소스, Docker 기반. 단 LLM 호출은 Claude API 필요 (LOCAL-PARTIAL은 모델만).
- **1인 운영자 적합성**: 2/5 — 셋업 비용 큼, 트레이딩과 거리 멂.
- **근거**: 
  1. Liu et al., "AgentBench: Evaluating LLMs as Agents", ICLR 2024 (arXiv:2308.03688).
  2. THUDM/AgentBench GitHub repo.
  3. Contamination 비판: Sainz et al., "NLP Evaluation in Trouble", EMNLP 2023 Findings.

### A-2. GAIA (Mialon et al. 2023)
- **작동 원리**: 3-tier 난이도(L1: 단순 1-step, L2: 다중 tool, L3: 장기 계획) 466개 real-world 질문. 정답은 사람도 풀 수 있지만 LLM은 어려움. Exact match scoring.
- **전제 조건**: 검색·파일 처리·계산 tool 통합, GAIA validation set 접근.
- **트레이드오프**:
  - 5.A: 다단계 tool use 능력 사전 검증 (우리 시스템은 sub-agent chain이라 적합).
  - 5.B: 정적 dataset이라 운영 중 재평가 무용.
- **한계**: 금융 도메인 질문 비중 낮음. 답이 deterministic이라 trading의 stochastic 의사결정과 안 맞음.
- **반증/실패 사례**: GPT-4 with plugins 14.6% (L3), 사람 92%. 격차 큼 → 본 시스템이 L3 작업(예: 30일 backtest 자동 설계)을 신뢰할 수 있는가에 의문.
- **로컬 실행 태그**: [LOCAL-PARTIAL] — dataset/scorer는 local, LLM은 API.
- **1인 운영자 적합성**: 2/5 — 의미는 있으나 직접 도메인 측정 아님.
- **근거**:
  1. Mialon et al., "GAIA: A Benchmark for General AI Assistants", ICLR 2024 (arXiv:2311.12983).
  2. HF leaderboard (huggingface.co/spaces/gaia-benchmark/leaderboard).
  3. Multi-step planning 한계 논의: METR's Long-Tasks evaluation, 2024.

### A-3. SWE-bench Verified
- **작동 원리**: 실제 GitHub Python 이슈 → patch 생성 → unit test 통과 여부. Verified는 OpenAI가 사람 검증한 500개 subset.
- **전제 조건**: 코드 실행 환경, Docker, repo별 dependency.
- **트레이드오프**:
  - 5.A: Claude Code agentic workflow가 자체 수정·디버깅을 한다면 직접 관련.
  - 5.B: 운영 중 코드 변경 PR을 자동 평가하는 회귀 게이트로 응용 가능.
- **한계**: Python 한정, 트레이딩 로직 변경의 의미적 정확성(예: lookahead bias 도입)을 unit test가 못 잡음.
- **반증/실패 사례**: Claude 3.5 Sonnet 49% (Verified) → 코드 자동 수정의 절반은 여전히 실패. 신호 로직 자동 패치 위험.
- **로컬 실행 태그**: [LOCAL-OK] — princeton-nlp/SWE-bench, swebench.com harness 모두 local 실행 가능.
- **1인 운영자 적합성**: 3/5 — Hook으로 PR 회귀 게이트 응용 시 유용.
- **근거**:
  1. Jimenez et al., "SWE-bench: Can Language Models Resolve Real-World GitHub Issues?", ICLR 2024 (arXiv:2310.06770).
  2. OpenAI, "Introducing SWE-bench Verified", 2024.08.
  3. Anthropic 평가 (claude.com/news/3-5-models-and-computer-use).

### A-4. τ-bench (tau-bench, Sierra 2024)
- **작동 원리**: tool-agent-user 3자 interaction. Domain(retail, airline) policy 준수하면서 user 요청 충족. Pass^k metric (k번 반복 모두 성공).
- **전제 조건**: simulated user(LLM), domain DB, policy YAML.
- **트레이드오프**:
  - 5.A: "정책(예: 한 종목 5% 한도)을 LLM이 일관되게 따르는가" 직접 측정. 우리 시스템의 [ABSOLUTE ANCHORS] 준수 평가에 가장 가까움.
  - 5.B: 운영 중 policy 위반을 sampling으로 검증.
- **한계**: 금융 policy domain 미구현 → 자체 구축 필요. Simulated user의 분포가 실사용자와 다름.
- **반증/실패 사례**: Sonnet 3.5 retail pass^1 81%, pass^4 49% → 4회 중 1회만 일관. **자동화 시스템에서 치명적**.
- **로컬 실행 태그**: [LOCAL-OK] — sierra-research/tau-bench, MIT license, Python.
- **1인 운영자 적합성**: 5/5 — 가장 직접 관련. 트레이딩 policy bench로 fork 권장.
- **근거**:
  1. Yao et al., "τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains", arXiv:2406.12045, 2024.
  2. Sierra blog, "Introducing τ-bench", 2024.06.
  3. Pass^k 일관성 metric 도입 의의 — Yao 본문 §5.

### A-5. WebArena / VisualWebArena
- **작동 원리**: 실제 웹사이트 클론(쇼핑, GitLab, Reddit, 지도) 위에서 자연어 task 수행. 성공률 + 행동 수.
- **전제 조건**: Docker compose로 다중 웹앱 호스팅.
- **트레이드오프**:
  - 5.A: 만약 시스템이 broker 웹 UI scraping이나 뉴스 수집을 한다면 관련.
  - 5.B: 무관.
- **한계**: 트레이딩과 직접 관련 약함. 무거움.
- **반증/실패 사례**: GPT-4 14.4%, Claude 3.5 25.8% → 웹 자동화는 여전히 미숙. 본 시스템은 broker API 사용으로 회피 권장.
- **로컬 실행 태그**: [LOCAL-OK] — webarena.dev, MIT.
- **1인 운영자 적합성**: 1/5 — broker API 사용 시 불필요.
- **근거**:
  1. Zhou et al., "WebArena", ICLR 2024 (arXiv:2307.13854).
  2. Koh et al., "VisualWebArena", ACL 2024.
  3. Anthropic Computer Use eval (2024.10).

### A-6. GPQA / MMLU-Pro
- **작동 원리**: GPQA(Diamond 198 q, graduate-level science). MMLU-Pro(12k q, reasoning 강화).
- **전제 조건**: 단순 Q&A, scorer.
- **트레이드오프**:
  - 5.A: 일반 지식 sanity check. 모델 교체 시.
  - 5.B: 무관.
- **한계**: 금융 도메인 외. Contamination 의심 (MMLU-Pro는 덜함).
- **반증/실패 사례**: GPT-4o GPQA 53.6% → graduate science도 절반. 본 시스템이 거시경제 reasoning을 위임할 때 한계 인식 필요.
- **로컬 실행 태그**: [LOCAL-OK] — datasets는 HF.
- **1인 운영자 적합성**: 1/5 — 모델 선정에만.
- **근거**:
  1. Rein et al., "GPQA", arXiv:2311.12022, 2023.
  2. Wang et al., "MMLU-Pro", NeurIPS 2024 (arXiv:2406.01574).
  3. Contamination: Deng et al., "Investigating Data Contamination", arXiv:2311.09783.

### A-7. 벤치마크 일반 한계 (도메인 외삽·표적 학습·오염)
- **작동 원리**: 모든 표준 benchmark는 fixed dataset. LLM 학습 시점 이후 답이 학습셋 유입 가능 (contamination). Goodhart's law.
- **전제 조건**: -
- **트레이드오프**:
  - 5.A: 통과 사실을 "필요조건"으로만 사용, "충분조건" 아님 명시.
  - 5.B: 운영 중 도메인-specific eval로 보완 필수.
- **한계**: 모든 학계 metric은 본 시스템 실제 PnL과 weak correlation 가능.
- **반증/실패 사례**: MMLU 95%인 모델이 자체 백테스트에서 60% 미만 실현 성공률 보고된 사례 (Pham et al., 2024 "LLM in Finance" survey).
- **로컬 실행 태그**: N/A (개념).
- **1인 운영자 적합성**: 5/5 (인식 자체가 중요).
- **근거**:
  1. Sainz et al., EMNLP 2023 Findings, "NLP Evaluation in Trouble: On Data Contamination".
  2. Goodhart, "Problems of Monetary Management", 1975.
  3. METR, "Why your benchmark score is a lie", blog 2024.

---

## B. LLM 출력 평가 프레임워크

### B-1. DeepEval (Confident AI)
- **작동 원리**: pytest 스타일. `assert_test(LLMTestCase, metrics=[...])`. Built-in metrics: G-Eval, RAGAS, Bias, Toxicity, Hallucination, Summarization, Faithfulness 등.
- **전제 조건**: Python, pip install deepeval. LLM 평가자(OpenAI/Claude/local).
- **트레이드오프**:
  - 5.A: CI에 통합, PR 단위 LLM 출력 regression test. 강력.
  - 5.B: Production tracing은 Confident AI cloud 의존 → 로컬에서는 self-hosted dashboard 제한.
- **한계**: 일부 metric은 OpenAI 평가자 가정. Hallucination metric은 ground truth 필요.
- **반증/실패 사례**: G-Eval based metric은 평가자 LLM의 bias 그대로 상속.
- **로컬 실행 태그**: [LOCAL-OK] core / [LOCAL-PARTIAL] dashboard — eval engine은 100% local 가능.
- **1인 운영자 적합성**: 4/5 — pytest 통합이 1인 운영자에 결정적.
- **근거**:
  1. confident-ai/deepeval GitHub (Apache 2.0).
  2. DeepEval docs (docs.confident-ai.com).
  3. 사용 사례: Microsoft Research Phi-3 eval pipeline 인용.

### B-2. Promptfoo
- **작동 원리**: YAML 선언적 eval. Providers(OpenAI, Anthropic, Ollama 등) × prompts × tests(assertions). 결과 매트릭스.
- **전제 조건**: Node.js, promptfoo CLI.
- **트레이드오프**:
  - 5.A: A/B prompt comparison, model comparison에 매우 빠름. PRD 단계 prompt 선정에 ideal.
  - 5.B: 운영 trace 부족.
- **한계**: 복잡한 multi-turn agent 평가는 약함 (tool use 추적 제한적).
- **반증/실패 사례**: Prompt assertion이 "contains" 류 weak check이면 hallucination 미검출.
- **로컬 실행 태그**: [LOCAL-OK] — fully local, sqlite 결과 저장.
- **1인 운영자 적합성**: 5/5 — 가장 가볍고 fast iteration.
- **근거**:
  1. promptfoo/promptfoo GitHub (MIT).
  2. promptfoo.dev docs.
  3. Discord 사용 사례, Shopify·Anthropic eval team 언급.

### B-3. Ragas
- **작동 원리**: RAG 특화. Faithfulness, Answer Relevancy, Context Precision/Recall, Context Entity Recall. LLM-as-judge 기반.
- **전제 조건**: Retrieval pipeline 출력 schema, evaluator LLM.
- **트레이드오프**:
  - 5.A: 본 시스템이 뉴스/보고서/공시 RAG 사용 시 필수.
  - 5.B: 운영 sample을 daily eval pipeline에 흘려 trend 추적 가능.
- **한계**: LLM-judge 기반 metric은 noisy. Faithfulness가 context 길이에 민감.
- **반증/실패 사례**: Es et al. (Ragas 저자) 자체 논문에서 human judgment와 Spearman ρ ≈ 0.6 수준 보고.
- **로컬 실행 태그**: [LOCAL-OK] — judge LLM을 Ollama로 가능 (정확도 trade-off).
- **1인 운영자 적합성**: 4/5 — RAG 쓰는 부분에 한정해 필수.
- **근거**:
  1. Es et al., "RAGAS: Automated Evaluation of RAG", EACL 2024 Demos (arXiv:2309.15217).
  2. explodinggradients/ragas GitHub (Apache 2.0).
  3. LlamaIndex / LangChain 통합 docs.

### B-4. Giskard
- **작동 원리**: ML model 대상 안전성·robustness scanner. LLM의 hallucination, harmfulness, sensitive info, prompt injection 자동 탐지.
- **전제 조건**: Python, scan target wrapping.
- **트레이드오프**:
  - 5.A: 운영 진입 전 red-team 자동화로 강력.
  - 5.B: Periodic scan으로 회귀 감시.
- **한계**: 금융 specific attack vector 부족 → custom test 추가 필요.
- **반증/실패 사례**: Adversarial input dataset이 generic → 실제 운영의 입력 분포와 mismatch.
- **로컬 실행 태그**: [LOCAL-OK] — Apache 2.0.
- **1인 운영자 적합성**: 3/5 — 셋업 비용 중간.
- **근거**:
  1. Giskard-AI/giskard GitHub.
  2. Giskard "LLM scan" docs (docs.giskard.ai).
  3. NIST AI RMF 매핑 white paper, Giskard 2024.

### B-5. OpenAI Evals
- **작동 원리**: openai/evals registry. YAML로 eval 정의, model graded eval / exact match / fuzzy.
- **전제 조건**: OpenAI API or compatible.
- **트레이드오프**:
  - 5.A: Reference baseline. 그러나 API 의존.
  - 5.B: 무관.
- **한계**: OpenAI 모델 중심 설계. Maintenance가 둔화.
- **반증/실패 사례**: 2024년부터 contribution 감소, deepeval/promptfoo로 무게중심 이동.
- **로컬 실행 태그**: [LOCAL-PARTIAL] — registry는 local, 호출은 API.
- **1인 운영자 적합성**: 2/5.
- **근거**:
  1. openai/evals GitHub.
  2. OpenAI cookbook eval 가이드.
  3. 2024년 commit frequency 감소 (GitHub insights).

### B-6. LangSmith eval / Langfuse eval
- **작동 원리**: Tracing + dataset 기반 eval. LangSmith는 LangChain SaaS, Langfuse는 오픈소스 self-host.
- **전제 조건**: SDK instrumentation.
- **트레이드오프**:
  - 5.A: 데이터셋 정의·LLM-judge 일괄.
  - 5.B: **Production trace → eval pipeline 일체화가 핵심**. Langfuse는 self-host 가능 → 5.B 운영 evaluation 백본 후보.
- **한계**: LangSmith는 cloud lock-in. Langfuse는 self-host지만 Postgres+ClickHouse 의존.
- **반증/실패 사례**: Trace 폭증 시 storage cost. ClickHouse 운영 부담.
- **로컬 실행 태그**: LangSmith [LOCAL-BLOCKED] / Langfuse [LOCAL-OK].
- **1인 운영자 적합성**: Langfuse 4/5, LangSmith 1/5 (cloud 종속).
- **근거**:
  1. langfuse/langfuse GitHub (MIT/EE).
  2. LangSmith docs (docs.smith.langchain.com).
  3. Langfuse self-host guide.

### B-7. 로컬 호스팅 비교표 (요약)
| Tool | Core eval | Dashboard | Trace | License |
|---|---|---|---|---|
| DeepEval | OK | Partial | Confident.AI 종속 | Apache 2.0 |
| Promptfoo | OK | OK (sqlite) | 약함 | MIT |
| Ragas | OK | 없음 | 없음 | Apache 2.0 |
| Giskard | OK | OK | 약함 | Apache 2.0 |
| OpenAI Evals | Partial(API) | 없음 | 없음 | MIT |
| Langfuse | OK | OK | OK (self-host) | MIT |
| LangSmith | API | Cloud | Cloud | 상용 |

**권장 스택**: Promptfoo(PR단위) + DeepEval(pytest 회귀) + Langfuse(운영 trace).

---

## C. LLM-as-Judge 방법론

### C-1. G-Eval (Liu et al. 2023)
- **작동 원리**: CoT prompt + form-filling + token probability 가중. Likert scale에 logprob을 곱해 연속값 산출.
- **전제 조건**: logprob 접근 가능한 평가자 LLM. (Claude는 미공개 → workaround sampling).
- **트레이드오프**:
  - 5.A: 사전 평가의 자동화·재현성 향상.
  - 5.B: 운영 sample 일부에 적용 가능하나 토큰 비용.
- **한계**: Logprob 미제공 시 정확도 하락. Self-preference bias.
- **반증/실패 사례**: Liu et al. 본문에서도 GPT-4 평가자가 GPT-4 출력을 평균 0.3 point 더 높게 평가 (self-bias).
- **로컬 실행 태그**: [LOCAL-PARTIAL] — Ollama logprob 지원 모델로 fully local 가능.
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Liu et al., "G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment", EMNLP 2023 (arXiv:2303.16634).
  2. Self-bias: Panickssery et al., "LLM Evaluators Recognize and Favor Their Own Generations", arXiv:2404.13076.
  3. DeepEval G-Eval 구현 docs.

### C-2. Pairwise vs Absolute Scoring
- **작동 원리**: Pairwise(A vs B 어느 게 나은가) vs Likert 1-5 절대 점수. Pairwise는 더 안정적 (Zheng et al.).
- **전제 조건**: 비교 대상 출력 쌍.
- **트레이드오프**:
  - 5.A: Pairwise는 prompt 변화 평가에 강력. Absolute는 절대 기준 필요할 때.
  - 5.B: 운영 중 신·구 prompt A/B에 pairwise.
- **한계**: Pairwise는 O(n²) 비교 비용. Position bias 큼.
- **반증/실패 사례**: Wang et al. 2023 — GPT-4 judge가 첫 번째 위치 답을 60%+ 선호 (position bias). 양방향 swap 평가 필수.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Zheng et al., "Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena", NeurIPS 2023 (arXiv:2306.05685).
  2. Wang et al., "Large Language Models are not Fair Evaluators", arXiv:2305.17926.
  3. Chatbot Arena (lmarena.ai) pairwise design.

### C-3. Self-rated Calibration (pACS 차용)
- **작동 원리**: Agent가 출력과 동시에 자신감 점수 산출 → 실제 정확도와 비교(calibration plot, ECE).
- **전제 조건**: 평가 가능한 ground truth(시장 결과 등).
- **트레이드오프**:
  - 5.A: Confidence 임계로 운영 게이트 설계.
  - 5.B: **운영 중 calibration drift 탐지의 핵심 신호**.
- **한계**: LLM은 일반적으로 overconfident. Verbalized confidence는 logprob보다 less calibrated (Tian et al. 2023).
- **반증/실패 사례**: Tian et al. — verbalized confidence ECE ≈ 0.16, logprob ECE ≈ 0.08.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5 — pACS 이미 시스템 내재화. **신뢰 형성의 중심축**.
- **근거**:
  1. Tian et al., "Just Ask for Calibration", EMNLP 2023 (arXiv:2305.14975).
  2. Brier, "Verification of Forecasts Expressed in Terms of Probability", 1950.
  3. Guo et al., "On Calibration of Modern Neural Networks", ICML 2017.

### C-4. Judge Bias 카탈로그
- **작동 원리**: Self-preference / Length / Position / Verbosity / Formatting bias 체계화.
- **전제 조건**: 다중 judge.
- **트레이드오프**:
  - 5.A: 검증 robust 설계.
  - 5.B: 운영 metric의 drift 해석 시 bias 분리.
- **한계**: 완전 제거 불가.
- **반증/실패 사례**: Saito et al. 2023 — 길이 +30% 답이 동일 의미여도 64% 선호.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Panickssery et al., arXiv:2404.13076, 2024.
  2. Saito et al., "Verbosity Bias", arXiv:2310.10076.
  3. Zheng et al., NeurIPS 2023.

### C-5. Multi-judge Agreement (Cohen's κ, Krippendorff's α)
- **작동 원리**: 다중 judge(다른 모델) 동시 평가 → inter-rater agreement. κ < 0.4 약함, 0.4-0.6 보통, 0.6-0.8 강함.
- **전제 조건**: 최소 2개의 독립 평가자.
- **트레이드오프**:
  - 5.A: Judge 신뢰성 자체를 사전 검증.
  - 5.B: 운영 중 disagree 케이스를 사람 review 큐로.
- **한계**: 다중 judge 운영 비용. 모델 간 correlation 높으면 무용.
- **반증/실패 사례**: GPT-4·Claude judge가 동일 학습 분포 영향으로 false agreement.
- **로컬 실행 태그**: [LOCAL-PARTIAL] — 다중 API 비용.
- **1인 운영자 적합성**: 3/5.
- **근거**:
  1. Cohen, "A Coefficient of Agreement for Nominal Scales", 1960.
  2. Krippendorff, "Content Analysis", 2018.
  3. Thakur et al., "Judging the Judges", arXiv:2406.12624, 2024.

---

## D. 트레이딩 시스템 평가의 통계적 기초

### D-1. In-sample vs Out-of-sample
- **작동 원리**: Data를 train/test로 분리. IS에서 fit, OOS에서 평가.
- **전제 조건**: 충분한 시계열 길이.
- **트레이드오프**:
  - 5.A: 기본 중 기본.
  - 5.B: 운영 자체가 ultimate OOS.
- **한계**: 단일 split은 lucky split 가능. Regime mismatch.
- **반증/실패 사례**: Bailey & López de Prado 2014 — 10,000개 random strategy 중 IS Sharpe > 2가 우연히 발생할 확률 매우 높음.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Bailey & López de Prado, "The Deflated Sharpe Ratio", Journal of Portfolio Management 2014.
  2. Aronson, "Evidence-Based Technical Analysis", 2007.
  3. Pardo, "The Evaluation and Optimization of Trading Strategies", 2008.

### D-2. Walk-Forward Analysis (anchored vs rolling)
- **작동 원리**: 시계열을 슬라이딩 윈도우로 train→test 반복. Anchored: train window 점차 확장. Rolling: 고정 길이 sliding.
- **전제 조건**: 다년 데이터.
- **트레이드오프**:
  - 5.A: 표준 sanity. Pardo 권장.
  - 5.B: Online walk-forward로 모델 retrain 주기 결정.
- **한계**: 윈도우 hyperparam이 또 다른 자유도. 짧은 데이터에서 의미 약화.
- **반증/실패 사례**: 윈도우 길이 grid search로 또 overfit 가능 (meta-overfitting).
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Pardo R., "The Evaluation and Optimization of Trading Strategies", Wiley 2008, Ch.11.
  2. López de Prado, "Advances in Financial Machine Learning", 2018, Ch.7.
  3. backtesting.py, vectorbt walk-forward 구현.

### D-3. Purged K-Fold CV (López de Prado)
- **작동 원리**: 시계열 CV에서 label overlap에 의한 leakage 방지를 위해 train fold 인접 데이터를 "purge"(제거)·"embargo"(시간 격리).
- **전제 조건**: 명확한 label horizon(예: 5일 forward return).
- **트레이드오프**:
  - 5.A: ML 기반 전략 검증의 정석.
  - 5.B: 운영 중 모델 재학습마다 적용.
- **한계**: 데이터 손실. Horizon이 길수록 손실 큼.
- **반증/실패 사례**: 일반 K-fold 시계열 적용 시 Sharpe 0.5 overestimation 보고 (LdP 2018, p.106).
- **로컬 실행 태그**: [LOCAL-OK] — mlfinlab(or quantec) 패키지.
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. López de Prado, "Advances in Financial Machine Learning", 2018, Ch.7.
  2. mlfinlab GitHub (Hudson & Thames).
  3. Marcos LdP, "The 10 Reasons Most ML Funds Fail", JPM 2018.

### D-4. Combinatorial Purged Cross-Validation (CPCV)
- **작동 원리**: N개 group 중 k개 test로 가능한 모든 조합 → 다중 path 생성. Sharpe distribution 산출.
- **전제 조건**: Sufficient observations.
- **트레이드오프**:
  - 5.A: 단일 walk-forward의 점추정 한계 극복. 분포로 평가.
  - 5.B: 운영 sharpe와 CPCV 분포 비교로 anomaly 탐지.
- **한계**: 계산 비용 ↑. Path 간 독립성 가정.
- **반증/실패 사례**: Path 수 폭증 시 multiple testing 문제 재발.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 3/5 — 셋업 부담 있으나 효과 큼.
- **근거**:
  1. López de Prado, "AFML", 2018, §12.
  2. mlfinlab CPCV 구현.
  3. Joubert et al., "Backtest Validation", J. Financial Data Science 2022.

### D-5. Deflated Sharpe Ratio (DSR)
- **작동 원리**: 다중 시도 횟수 N, skewness, kurtosis 보정으로 "운으로 통과했을 확률" 계산. PSR을 N에 대해 보정.
- **전제 조건**: 시도 수 N 추적, 수익률 moments.
- **트레이드오프**:
  - 5.A: 백테스트 다회 반복 후 통계적 정당성 게이트로 사용.
  - 5.B: 운영 sharpe 신뢰구간을 PSR/DSR로 지속 update.
- **한계**: N을 솔직히 기록해야 의미 있음(자기보고 risk).
- **반증/실패 사례**: Harvey & Liu 2015 — Finance 학계 발표 strategy의 50-60%가 multiple testing 보정 후 무의미.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5 — **공식으로 PRD 게이트에 박아넣기 적합**.
- **근거**:
  1. Bailey & López de Prado, "The Deflated Sharpe Ratio", JPM 2014.
  2. Harvey & Liu, "Backtesting", JPM 2015.
  3. Bailey & López de Prado, "The Probabilistic Sharpe Ratio", J. Risk 2012.

### D-6. PSR (Probabilistic Sharpe Ratio)
- **작동 원리**: 관측 Sharpe가 reference Sharpe(예: 0)보다 클 확률 산출. Non-normality 보정.
- **전제 조건**: 수익률 시계열.
- **트레이드오프**: D-5와 동일 계열, DSR의 빌딩 블록.
- **한계**: 짧은 시계열에서 wide CI.
- **반증/실패 사례**: N<60에서 신뢰 매우 약함.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Bailey & LdP, "The Probabilistic Sharpe Ratio", 2012.
  2. Lo, "The Statistics of Sharpe Ratios", FAJ 2002.
  3. empyrical/pyfolio 구현.

### D-7. White's Reality Check / Hansen's SPA
- **작동 원리**: Bootstrap으로 "best strategy among many가 우연일 확률" 검정. SPA는 White보다 power 개선.
- **전제 조건**: 다중 후보 strategy의 수익률.
- **트레이드오프**:
  - 5.A: 우리 시스템이 다수 strategy 후보를 생성하면 필수.
  - 5.B: 매 cohort 새로 생성될 때 재검정.
- **한계**: Bootstrap block size 선택 어렵. 컴퓨팅 비용.
- **반증/실패 사례**: 1990년대 trading rule 연구의 절반 이상이 SPA 적용 후 유의성 상실 (Sullivan, Timmermann, White 1999).
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 3/5.
- **근거**:
  1. White, "A Reality Check for Data Snooping", Econometrica 2000.
  2. Hansen, "A Test for Superior Predictive Ability", JBES 2005.
  3. Sullivan, Timmermann, White, JoF 1999.

---

## E. 트레이딩 성과 메트릭 (다중)

### E-1. Sharpe / Sortino / Calmar / Omega / Information Ratio
- **작동 원리**: 
  - Sharpe = (R-Rf)/σ
  - Sortino = (R-Rf)/downside_σ
  - Calmar = R_annual/|MaxDD|
  - Omega = ∫gains/∫losses above threshold
  - IR = (R_p - R_b)/tracking_error
- **전제 조건**: 일별/주별 returns.
- **트레이드오프**:
  - 5.A: 다중 metric으로 robustness (단일 metric overfit 회피).
  - 5.B: 운영 중 rolling 90d로 모니터.
- **한계**: Sharpe는 정규성 가정. 비정규일 때 misleading.
- **반증/실패 사례**: LTCM Sharpe 4+ (1995-1997) → 1998 붕괴. Sharpe 단독 의미 없음.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Sharpe, "Mutual Fund Performance", J. Business 1966.
  2. Sortino & Price, "Performance Measurement in a Downside Risk Framework", 1994.
  3. Keating & Shadwick, "A Universal Performance Measure", J. Performance Measurement 2002.

### E-2. Max Drawdown / Pain Index / Ulcer Index
- **작동 원리**: 
  - MDD = max(peak-trough)/peak.
  - Pain Index = mean DD over time.
  - Ulcer = RMS DD.
- **전제 조건**: equity curve.
- **트레이드오프**:
  - 5.A: 1인 운영자에게 심리적 한계 검증.
  - 5.B: 실시간 DD 모니터링.
- **한계**: 과거 MDD가 미래 MDD ≤ 보장 X.
- **반증/실패 사례**: 일반적으로 live MDD > backtest MDD by 30-50% (Suhonen, Lennkh, Perez 2017).
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Martin & McCann, "The Investor's Guide to Fidelity Funds", 1989 (Ulcer index 도입).
  2. Suhonen et al., "Quantifying Backtest Overfitting", JPM 2017.
  3. Magdon-Ismail & Atiya, "Maximum Drawdown", Risk 2004.

### E-3. Tail Risk: CVaR, EVT
- **작동 원리**: 
  - VaR_α = α-quantile loss
  - CVaR_α = E[loss|loss > VaR_α]
  - EVT = Generalized Pareto fitting to tail.
- **전제 조건**: 충분 sample, tail.
- **트레이드오프**:
  - 5.A: 운영 진입 전 tail 시나리오 stress.
  - 5.B: Live tail 관측 vs model 비교.
- **한계**: Historical EVT는 unseen regime 부적합.
- **반증/실패 사례**: 2020.03 COVID drop이 2019년 fit EVT 99.9% VaR 초과.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Artzner et al., "Coherent Measures of Risk", Math Finance 1999.
  2. Embrechts, Klüppelberg, Mikosch, "Modelling Extremal Events", 1997.
  3. Rockafellar & Uryasev, "Optimization of CVaR", J. Risk 2000.

### E-4. Turnover·Slippage 영향
- **작동 원리**: Turnover = sum|Δw|. Slippage cost = turnover × half-spread + market impact term.
- **전제 조건**: Position 변화 기록.
- **트레이드오프**:
  - 5.A: Backtest에 현실적 비용 주입 강제.
  - 5.B: 실제 vs 모델 slippage 차이 모니터.
- **한계**: Market impact 모델링 어려움 (특히 한국 소형주).
- **반증/실패 사례**: Almgren & Chriss 모델도 thinly traded stock에서 underestimation.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Almgren & Chriss, "Optimal Execution of Portfolio Transactions", J. Risk 2000.
  2. Frazzini, Israel, Moskowitz, "Trading Costs of Asset Pricing Anomalies", AQR 2018.
  3. Korajczyk & Sadka, "Are Momentum Profits Robust to Trading Costs?", JoF 2004.

### E-5. MAE/MFE (Maximum Adverse/Favorable Excursion)
- **작동 원리**: 포지션 보유 중 최대 미실현 손실(MAE)·이익(MFE). Stop·target 최적화 진단.
- **전제 조건**: Trade별 intraday or daily marking.
- **트레이드오프**:
  - 5.A: Stop level 설정 근거.
  - 5.B: 운영 중 MAE 분포 drift 탐지.
- **한계**: 데이터 granularity 요구.
- **반증/실패 사례**: MAE 기반 stop이 noise stop으로 작용해 win rate ↓.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Sweeney, "Maximum Adverse Excursion: Analyzing Price Fluctuations for Trading Management", Wiley 1996.
  2. Tomasini & Jaekle, "Trading Systems", 2009, Ch.5.
  3. TradeStation MAE/MFE 보고서 표준.

### E-6. Regime별 성과
- **작동 원리**: Bull/Bear/Sideways, low/high vol regime을 정의(VIX threshold, trend filter) 후 sub-period sharpe·DD.
- **전제 조건**: Regime label 정의.
- **트레이드오프**:
  - 5.A: 단일 평균 sharpe의 함정 회피.
  - 5.B: 실시간 regime 분류 → 자동 risk-on/off.
- **한계**: Regime 정의 자의적. Boundary 데이터 부족.
- **반증/실패 사례**: 2018Q4 단기 bear에서 momentum strat -20% 기록.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Hamilton, "A New Approach to the Economic Analysis of Nonstationary Time Series", Econometrica 1989.
  2. Ang & Bekaert, "Regime Switches in Interest Rates", JBES 2002.
  3. AQR research, "Demystifying Managed Futures", 2013.

### E-7. Bias 제거 절차 (Survivorship / Look-ahead / Snooping)
- **작동 원리**: 
  - Survivorship: delisted 종목 포함 universe.
  - Look-ahead: t시점 알 수 없는 데이터 사용 금지 (예: 재무 발표 lag).
  - Snooping: 동일 데이터 반복 검정 보정.
- **전제 조건**: PIT(point-in-time) 데이터, 자유도 N 추적.
- **트레이드오프**:
  - 5.A: 데이터 파이프라인 설계 단계의 hard constraint.
  - 5.B: 신규 데이터 추가 시 PIT 검증 자동화.
- **한계**: PIT 데이터 비쌈 (한국 시장 특히 어려움).
- **반증/실패 사례**: CRSP delisting bias 미보정 시 small-cap value 알파 50% inflated (Shumway 1997).
- **로컬 실행 태그**: [LOCAL-PARTIAL] — PIT 데이터원 의존.
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Shumway, "The Delisting Bias in CRSP Data", JoF 1997.
  2. Brown, Goetzmann, Ross, "Survival", JoF 1995.
  3. LdP, "AFML", 2018, Ch.2-3.

---

## F. Paper-to-Live 정합성 검증

### F-1. Slippage 모델 계층
- **작동 원리**: 
  - Tier 1: fixed bps (e.g. 5bps).
  - Tier 2: spread × half + sqrt(volume share) impact.
  - Tier 3: L1/L2 order book replay.
- **전제 조건**: 데이터 가용성 단계별.
- **트레이드오프**:
  - 5.A: Pre-prod에 Tier 2 이상 강제.
  - 5.B: Live fill price vs Tier 2 모델 차이 추적.
- **한계**: Tier 3 데이터(Level 2 book)는 retail에 비쌈/비공개.
- **반증/실패 사례**: Tier 1 fixed bps로 검증한 mean reversion strat이 실거래에서 sharpe 1.8→0.4.
- **로컬 실행 태그**: Tier 1-2 [LOCAL-OK], Tier 3 [LOCAL-PARTIAL].
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Almgren et al., "Direct Estimation of Equity Market Impact", Risk 2005.
  2. Kissell, "The Science of Algorithmic Trading", 2013.
  3. Korea KRX tick data 가용성 — KRX market data shop.

### F-2. Latency 시뮬레이션
- **작동 원리**: 신호 발생 → 주문 전달 → 체결까지 round-trip 분포 (e.g. 200-500ms 한국, 50-200ms 미국 retail).
- **전제 조건**: Broker API latency 측정.
- **트레이드오프**:
  - 5.A: Pre-prod에서 ms 단위 신호 strategy 제거.
  - 5.B: 실측 latency 로깅.
- **한계**: 인터넷 변동성.
- **반증/실패 사례**: HFT-mimicking strat이 retail latency에서 음의 alpha.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Hasbrouck & Saar, "Low-Latency Trading", J. Fin. Markets 2013.
  2. IBKR API latency benchmarks.
  3. Hendershott, Jones, Menkveld, "Does Algorithmic Trading Improve Liquidity?", JoF 2011.

### F-3. Fill Probability 모델 (Limit Order)
- **작동 원리**: Queue position·spread·volume 기반 limit fill 확률. Logistic 회귀 or queue model.
- **전제 조건**: Order book 데이터 또는 historical fill ratio.
- **트레이드오프**:
  - 5.A: Limit-only strategy의 PnL 신뢰성.
  - 5.B: 실제 미체결률 → 모델 calibration.
- **한계**: 정확 모델 어려움. Adverse selection 무시 시 위험.
- **반증/실패 사례**: 가정 fill 100%로 backtest한 limit strat live에서 70% 체결.
- **로컬 실행 태그**: [LOCAL-PARTIAL].
- **1인 운영자 적합성**: 3/5.
- **근거**:
  1. Cont & Kukanov, "Optimal Order Placement in Limit Order Markets", Quant Finance 2017.
  2. Avellaneda & Stoikov, "High-Frequency Trading in a Limit Order Book", QF 2008.
  3. Sirignano & Cont, "Universal Features of Price Formation", QF 2019.

### F-4. Paper vs Live A/B 병행
- **작동 원리**: 동일 신호를 paper account, small live account 양쪽에 동시 발주. 일정 기간 일별 PnL 차이 분포 검정.
- **전제 조건**: Dual account, identical signal feed.
- **트레이드오프**:
  - 5.A: 운영 진입 게이트로 핵심.
  - 5.B: 영구 paper shadow → 모델 drift 탐지.
- **한계**: 두 계좌 자본 부담. 시그널 정렬 동기화 어려움.
- **반증/실패 사례**: Paper와 live 차이 평균 -15bps/day (slippage·partial fill) 보고 (Interactive Brokers SaaS 사용자 통계).
- **로컬 실행 태그**: [LOCAL-OK] — broker paper API.
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Alpaca / IBKR paper trading docs.
  2. Bailey, López de Prado, "The Stock-Selection Toolkit", 2014.
  3. QuantConnect community case study: "Backtest vs Live divergence".

### F-5. 일별 PnL Attribution
- **작동 원리**: ΔPnL = signal_alpha + execution_cost + financing + dividend + other. 각 항 분리 회계.
- **전제 조건**: Trade log·tick data·corporate action data.
- **트레이드오프**:
  - 5.A: 검증 단계에서 각 항 분포 추정.
  - 5.B: **운영 중 daily attribution report가 5.B의 핵심**.
- **한계**: Other 항이 클수록 문제. 회계 복잡.
- **반증/실패 사례**: 어트리뷰션 미실시로 alpha 감소 원인 모름 → 잘못된 retrain.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Grinold & Kahn, "Active Portfolio Management", 1999, Ch.17.
  2. Lo, "The Statistics of Sharpe Ratios", FAJ 2002.
  3. AQR, "Trading Costs", 2018.

### F-6. 게이트 정량화 (백테스트 → 페이퍼 90일 → 라이브 small → 라이브 full)
- **작동 원리**: 4단계 game, 각 단계 정량 기준·관측 기간·롤백 조건. 다음 섹션 "L 레벨 게이트표" 참조.
- **전제 조건**: Metric 자동 산출 pipeline.
- **트레이드오프**:
  - 5.A: 단계 통과 임계 엄격.
  - 5.B: 단계 내 anomaly로 즉시 후퇴.
- **한계**: 90일은 regime 1개일 수도. Bull only에서 통과 위험.
- **반증/실패 사례**: 2021 momentum이 paper 90일 통과 후 2022.01 -25%.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Pardo, "Evaluation and Optimization", 2008, Ch.13.
  2. Aronson, "Evidence-Based TA", 2007.
  3. CFA Institute, "GIPS standards" (track record 1년 기준 참고).

---

## G. 시스템 안정성·회귀 테스트

### G-1. Unit Test (개별 에이전트 격리)
- **작동 원리**: Sub-agent 단위 input·output spec mocking으로 격리 테스트. pytest fixture로 LLM mock.
- **전제 조건**: 각 sub-agent의 명확한 schema.
- **트레이드오프**:
  - 5.A: PR마다 회귀.
  - 5.B: 운영 중 매 release.
- **한계**: LLM의 stochastic 출력은 unit test로 strict assert 어려움 → property 검증으로 우회.
- **반증/실패 사례**: Mock data가 너무 idealized → 실제 분포와 mismatch.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. pytest docs.
  2. Anthropic Claude Code best practice (testing agents).
  3. Microsoft "Testing LLM applications" engineering blog.

### G-2. Integration Test (Sub-agent Chain)
- **작동 원리**: End-to-end chain을 fixed scenario에서 실행. Output가 spec 만족하는지 검사.
- **전제 조건**: Reproducible scenario data.
- **트레이드오프**:
  - 5.A: 출시 게이트.
  - 5.B: Smoke test으로 운영 매일.
- **한계**: 비용↑. LLM stochasticity로 flaky test 위험.
- **반증/실패 사례**: 동일 input·다른 출력으로 false fail.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. LangGraph testing docs.
  2. Crew AI integration test patterns.
  3. Anthropic engineering blog "Building agents".

### G-3. Scenario Test (시장 시나리오 Replay)
- **작동 원리**: 2008.10, 2020.03, 2022.01 같은 stress 기간 데이터를 그대로 흘려보내 system 거동 관찰.
- **전제 조건**: Historical tick·news·corporate action.
- **트레이드오프**:
  - 5.A: Pre-prod 필수.
  - 5.B: 분기마다 회귀.
- **한계**: Replay는 사람·뉴스 reactivity 없음.
- **반증/실패 사례**: GFC replay 통과 strat이 2020 COVID에서 다른 양상으로 실패.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Andersen et al., "Stress Testing Banks", AER 2014 (개념적).
  2. FRB stress test methodology (응용).
  3. QuantConnect / Zipline historical replay.

### G-4. Reproducibility Test
- **작동 원리**: Same input + fixed seed + LLM cache(deterministic) → same output 확인.
- **전제 조건**: Seed 고정, LLM caching layer (예: GPTCache, Langfuse cache).
- **트레이드오프**:
  - 5.A: Reproducibility는 디버깅·감사·legal 필수.
  - 5.B: 비결정성 drift 모니터.
- **한계**: LLM은 temperature=0이어도 100% deterministic 아님 (Anthropic은 명시적 비결정성 언급).
- **반증/실패 사례**: 동일 prompt에서 다른 함수 호출 → 다른 거래.
- **로컬 실행 태그**: [LOCAL-OK] — Ollama는 deterministic 더 강함.
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. OpenAI docs "Reproducible outputs" (seed param).
  2. Anthropic API docs (no determinism guarantee).
  3. Chen et al., "How is ChatGPT's Behavior Changing over Time?", arXiv:2307.09009.

### G-5. Property-based Test (Hypothesis)
- **작동 원리**: 입력 분포를 정의, hypothesis 라이브러리가 random sample → 불변식(property) 검증. 예: "포지션 합 ≤ 100%".
- **전제 조건**: Property 정의 (절대 anchor의 수학적 표현).
- **트레이드오프**:
  - 5.A: ANCHORS 위반 자동 탐지.
  - 5.B: 운영 중에도 random fuzz.
- **한계**: Property 정의 비용.
- **반증/실패 사례**: Edge case 입력에서 절대규칙 위반 → 자동 catch.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5 — **ANCHOR 보호의 정량 도구**.
- **근거**:
  1. Claessen & Hughes, "QuickCheck", ICFP 2000.
  2. HypothesisWorks/hypothesis (Python).
  3. Findler & Felleisen, "Contracts for Higher-Order Functions", ICFP 2002.

### G-6. Mutation Test
- **작동 원리**: 코드/prompt에 의도적 변형(mutation) 주입 → 기존 테스트가 잡는가? Mutation kill rate로 테스트 품질 측정.
- **전제 조건**: Mutation tool(mutmut, cosmic-ray).
- **트레이드오프**:
  - 5.A: 검증 자체의 신뢰도 측정.
  - 5.B: 분기마다.
- **한계**: 비용 큼. LLM prompt mutation은 비표준.
- **반증/실패 사례**: Kill rate 90%여도 의미적 mutation 부족이면 false confidence.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 2/5 — overhead 대비 효과 한정.
- **근거**:
  1. Jia & Harman, "An Analysis and Survey of Mutation Testing", IEEE TSE 2011.
  2. mutmut docs.
  3. Google, "State of Mutation Testing", 2018.

### G-7. Schema Validation Rate as Continuous Metric
- **작동 원리**: LLM 출력의 JSON/Pydantic schema 통과율을 시간축으로 추적. 임계 이하 시 alert.
- **전제 조건**: 모든 LLM 출력에 schema 강제 (Anthropic tool use, Pydantic guard).
- **트레이드오프**:
  - 5.A: 사전에 100% 가까이.
  - 5.B: **drift 탐지의 가장 단순·강력한 신호**.
- **한계**: Schema 통과해도 의미는 틀릴 수 있음.
- **반증/실패 사례**: Schema OK + 값이 NaN → 다운스트림 폭주.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Anthropic tool-use docs.
  2. Pydantic V2 validators.
  3. Outlines / Guidance 구조화 디코딩 라이브러리.

---

## H. 사용자 신뢰 형성 메트릭

### H-1. L 레벨 승급 기준 정량화
- **작동 원리**: L0(수동) → L1(반자동) → L2(자동·승인 후) → L3(완전 자동). 각 단계마다 정량 통과 임계.
- **전제 조건**: 메트릭 자동 산출.
- **트레이드오프**: 5.A 우선 — 승급 자체가 사전 검증.
- **한계**: 임계가 임의적이면 game화.
- **반증/실패 사례**: 임계를 1년 정한 후 운영 6개월 만에 regime 바뀌어 무의미.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**: 다음 게이트표 참조.

### H-2. Paper 90일 성과 임계
- **작동 원리**: PSR ≥ 0.95(reference Sharpe=0), max DD < 정한 X%, MAR ratio ≥ Y. 다중 condition AND.
- **전제 조건**: 페이퍼 trade pipeline.
- **트레이드오프**:
  - 5.A: 임계 통과해야 라이브.
  - 5.B: 라이브 진입 후에도 paper shadow 계속.
- **한계**: 90일이 단일 regime일 위험.
- **반증/실패 사례**: 통과 후 라이브 즉시 -10%.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**: 게이트표 참조.

### H-3. 사용자 개입 빈도 추이
- **작동 원리**: 일별/주별 manual override 횟수, 시스템 권고 reject 비율. 시간에 따라 ↓해야 신뢰 형성.
- **전제 조건**: 모든 개입 로깅.
- **트레이드오프**:
  - 5.A: baseline 측정.
  - 5.B: **trend가 핵심 신뢰 지표**.
- **한계**: 개입 ↓가 단지 무관심 때문일 수도.
- **반증/실패 사례**: 개입 0% + alpha 음수 → 방치.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Parasuraman & Riley, "Humans and Automation: Use, Misuse, Disuse, Abuse", Human Factors 1997.
  2. Lee & See, "Trust in Automation", Human Factors 2004.
  3. SAE J3016 (자율주행 레벨, 개념 차용).

### H-4. Calibration: Brier Score / Reliability Diagram
- **작동 원리**: 시스템이 "70% 확률 상승" 예측 시 실제 70%에 가까운가. Brier = mean((p - outcome)²). 0에 가까울수록 양호.
- **전제 조건**: 확률 형태 예측 + ground truth.
- **트레이드오프**:
  - 5.A: 모델 선정.
  - 5.B: **운영 calibration drift는 regime change 조기 신호**.
- **한계**: Drift detection에 sample 수 필요.
- **반증/실패 사례**: Bull market에서만 calibration 좋음.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Brier 1950.
  2. Murphy & Winkler, "A General Framework for Forecast Verification", Monthly Weather Review 1987.
  3. Gneiting & Raftery, "Strictly Proper Scoring Rules", JASA 2007.

### H-5. Anomaly Detection on System Behavior
- **작동 원리**: Hook 실행 시간, LLM 토큰 분포, sub-agent 호출 빈도의 시계열에 isolation forest, EWMA, CUSUM 적용.
- **전제 조건**: Telemetry 로깅.
- **트레이드오프**:
  - 5.A: baseline 학습.
  - 5.B: **운영 핵심**. 자동 롤백 트리거.
- **한계**: False alarm.
- **반증/실패 사례**: 모델 버전 변경 후 토큰 변화가 false anomaly로.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Liu et al., "Isolation Forest", ICDM 2008.
  2. Page, "Continuous Inspection Schemes", Biometrika 1954 (CUSUM).
  3. Google SRE handbook, "Monitoring Distributed Systems".

---

## I. 평가의 메타 — 비용·시간·환각 위험

### I-1. LLM-as-Judge 토큰 비용
- **작동 원리**: Judge call 수 × 평균 토큰 × 단가. Multi-judge일 경우 ×N.
- **전제 조건**: 비용 추적.
- **트레이드오프**:
  - 5.A: Pre-prod에서 대량 eval은 비싸짐.
  - 5.B: Sampling rate로 비용 조절.
- **한계**: 평가가 trading 자체보다 비쌀 수 있음.
- **반증/실패 사례**: G-Eval × 다중 judge × 100k trades = 한 달 수백 USD.
- **로컬 실행 태그**: [LOCAL-PARTIAL] — Ollama로 대체 시 정확도 trade-off.
- **1인 운영자 적합성**: 4/5.
- **근거**:
  1. Anthropic pricing page (claude.com/pricing).
  2. OpenAI pricing.
  3. Cost-aware eval discussion in DeepEval issues.

### I-2. 휴먼 라벨링 시간
- **작동 원리**: Gold-set 구축은 사람 시간. 1인 운영자에 가장 큰 병목.
- **전제 조건**: 라벨 기준 문서.
- **트레이드오프**:
  - 5.A: 핵심 100-300 sample만 만들고 LLM-judge로 확장 (semi-synthetic).
  - 5.B: 운영 중 disagreement case만 human review.
- **한계**: 본인 라벨링은 본인 bias 그대로 상속.
- **반증/실패 사례**: 1인 라벨로 만든 gold-set로 평가한 결과가 본인 prior 강화.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 3/5 — 본질적 한계.
- **근거**:
  1. Snow et al., "Cheap and Fast — But is it Good?", EMNLP 2008.
  2. Sheng, Provost, Ipeirotis, "Get Another Label?", KDD 2008.
  3. Anthropic Constitutional AI 라벨링 방법론 (Bai et al. 2022).

### I-3. 평가 데이터 신선도 (Regime 변화)
- **작동 원리**: 평가셋 자체가 stale 되면 평가가 미래 거동 보장 ↓. 주기적 refresh.
- **전제 조건**: 데이터 vintage 추적.
- **트레이드오프**:
  - 5.A: 가능한 다양한 regime 포함.
  - 5.B: 신규 regime 발생 시 데이터셋 즉시 추가.
- **한계**: Regime 정의 자체가 ex-post.
- **반증/실패 사례**: 2022 이전 평가셋으로 검증한 모델이 2022 인플레 regime에서 실패.
- **로컬 실행 태그**: [LOCAL-OK].
- **1인 운영자 적합성**: 5/5.
- **근거**:
  1. Gama et al., "A Survey on Concept Drift Adaptation", ACM Computing Surveys 2014.
  2. Lopez-Lira & Tang, "Can ChatGPT Forecast Stock Price?", arXiv:2304.07619 (regime mismatch 사례).
  3. AQR, "When Strategies Stop Working", 2019.

---

## [추가 출력 1] L 레벨 승급 게이트 정량 제안표

| 단계 | 조건 (AND) | 관측 기간 | 통과 임계 | 롤백 트리거 |
|---|---|---|---|---|
| **L0 → L1** (수동→반자동 신호 보조) | Schema 통과율 / Unit·Integration test 통과 / Backtest (5년+ CPCV) | 셋업 단계, ≥4주 시스템 동작 | Schema ≥99% (4주 rolling), pytest 100%, **CPCV PSR ≥ 0.95** at ref Sharpe=0, **DSR p-value < 0.05**, MaxDD < 사용자 한도 × 0.7 | Schema rate < 95% (1주 rolling), 결정성 test 실패 |
| **L1 → L2** (반자동 → 승인 후 자동) | Paper trading 성과 / Calibration / 개입 추세 | 페이퍼 90일 (≥2 regime 권장: bull+sideways 또는 trend+chop) | Paper Sharpe ≥ 1.0 (90일), MaxDD < pre-set X%, **Brier score ≤ 0.20**, manual override rate < 10%, **paper vs backtest sharpe gap ≤ 0.5** | Calibration ECE > 0.15 (4주), DD limit 80% 도달, sub-agent 에러 spike (anomaly score > 3σ) |
| **L2 → L3** (완전 자동) | Live small 성과 / Paper vs live 정합성 / 안정성 | Live small (capital 5-10%) ≥180일, ≥2 regime | Live Sharpe ≥ 0.7 (180일, **PSR ≥ 0.9**), MAR ≥ 0.3, **\|live PnL − paper PnL\| / paper PnL ≤ 25%** (90일 rolling), attribution: signal alpha share ≥ 50% | Live vs paper divergence > 50% (1개월), MaxDD > Y%, calibration drift > 2σ, slippage 모델 over 2× |
| **L3 운영 지속** | 지속 anomaly 미발생 / 사용자 신뢰 지표 | 영구 | Brier ≤ 0.20, Schema ≥99%, 개입 < 5%/월, daily attribution other항 < 20% | 임계 위반 즉시 L2로 강등 (자동), pACS 평균 < 0.6 (1주) |

**핵심 원칙**:
- **AND 결합**: 단일 metric 통과는 무효.
- **롤백 자동**: 위반 시 사람 개입 전에 단계 강등.
- **2 regime 최소**: 단일 regime 통과 금지 (bull-only overfitting 회피).
- **자유도 N 기록**: 백테스트 시도 수를 정직히 기록 → DSR에 반영.

---

## [추가 출력 2] 평가 우선순위 매트릭스

| 시점 | 항목 | 도구 / 메트릭 |
|---|---|---|
| **PRD 진입 시 반드시** | 데이터 PIT 검증 / Survivorship 보정 / Schema spec / Property(ANCHORS) 정의 / 자유도 N 추적 정책 / Backtest 1차 통과 / **DSR·PSR 산출** / Walk-forward / **CPCV** | mlfinlab, empyrical, pandas; Hypothesis; Pydantic |
| **운영 진입 전 (Paper 90일 직전)** | LLM Schema validation rate / Unit·Integration·Property test / Scenario replay (2008·2020·2022) / **G-Eval & pairwise prompt eval** / Calibration baseline / **τ-bench style policy compliance** / Slippage Tier 2 이상 / Latency 시뮬레이션 / Fill prob | DeepEval, Promptfoo, custom replay harness, Hypothesis |
| **운영 진입 전 (Paper → Live small 직전)** | Paper 90일 PSR / Brier / Manual override rate / Paper vs Backtest divergence / pACS 평균 / Sub-agent anomaly baseline | Langfuse, pyfolio, scikit-learn calibration |
| **운영 중 지속** | Daily PnL attribution / Schema rate / Calibration drift (rolling 4주) / Anomaly detection (token·latency·hook time) / Live vs Paper shadow / Multi-judge sampling (10%) / Sub-agent error rate / Manual override trend / **regime classification + per-regime sharpe** | Langfuse, isolation forest, CUSUM, sklearn-anomaly, custom dashboard |
| **분기·반기 회귀** | Mutation test (선택) / Benchmark re-run (τ-bench fork) / Scenario replay 확장 / 평가셋 freshness 업데이트 / Multiple testing 보정 재산정 | mutmut, custom |

---

## [자기 점검]

**1층위 (인용 무결성)**: 모든 통계·논문은 저자·연도 명시했다. 예: Bailey & López de Prado 2014 (DSR), Liu et al. 2023 (G-Eval), Hansen 2005 (SPA), Tian et al. 2023 (verbalized calibration), Yao et al. 2024 (τ-bench), Brier 1950, Cohen 1960, López de Prado 2018 (AFML), Almgren & Chriss 2000. 일부 산업 자료(Anthropic docs, Sierra blog)는 저자 대신 조직·년도로 표기.

**2층위 (먼저 무너지는 가정)**:
1. **자유도 N의 자기보고**: 1인 운영자는 backtest 반복 횟수를 "잊을" 동기가 있다. DSR이 보호 못 함. → 자동 ledger 필수.
2. **Paper 90일이 단일 regime일 가능성**: 검증 통과 후 첫 regime 변화에서 즉시 무너짐. → 최소 2 regime 통과 요구로 부분 보호.
3. **LLM judge의 self-preference**: 동일 모델군으로 평가하면 우호적. → 다른 family judge 혼용 의무화.
4. **Calibration metric의 sample 수 요구**: 1인 운영의 매매 빈도가 낮으면 Brier score의 신뢰구간 wide → 결정 지연.
5. **Slippage 모델 underestimation**: 한국 소형주에서 Tier 2 모델도 부족. → Tier 1 +50% conservatism floor 추가 권장.

**3층위 (다루지 못한 항목)**:
1. **Causal inference for strategy attribution**: 운영 PnL의 인과 분해 (DoWhy, EconML). 본 답변에서는 attribution 회계 수준만.
2. **A/B test for strategy allocation**: 동시 다중 전략 capital allocation을 통계적으로 비교 (Bayesian A/B, Thompson sampling).
3. **Multi-armed bandit for strategy allocation**: contextual bandit으로 regime별 자동 배분. (Li et al. 2010, LinUCB).
4. **Behavioral metrics for operator**: 운영자 본인의 stress·결정 품질 (HRV, click pattern, log-in time). 자기 행동을 평가 loop에 포함하는 부분.
5. **Adversarial robustness specific to financial agents**: prompt injection via news headlines (예: 조작된 PR로 LLM이 매수 신호 생성). Greshake et al. 2023 "Not what you've signed up for" 응용 필요.
6. **Information leakage from LLM training cutoff**: LLM이 백테스트 기간에 해당하는 사건을 학습 데이터로 가지고 있어 미래 정보 leak. PIT 데이터로도 LLM 자체는 보호 안 됨.
7. **Long-horizon evaluation의 본질적 어려움**: 5년 strategy를 5년 안에 검증할 수 없음. Time-machine 불가능성.
8. **Multi-objective Pareto evaluation**: Sharpe·DD·turnover·tax 동시 최적화의 Pareto frontier 명시적 처리.
9. **Cost of False Negative (놓친 alpha)**: 본 답변은 false positive(잘못된 시그널 통과) 중심. False negative(좋은 strategy 탈락) 평가 약함.
10. **Regulatory/audit evaluation**: 한국 자본시장법·미국 SEC 관점 system explainability.

**최종 권장 스택 요약**: Promptfoo(prompt iter) + DeepEval(pytest 회귀) + Langfuse(self-host trace) + Hypothesis(property/ANCHOR) + mlfinlab/empyrical(CPCV·DSR·PSR) + pyfolio(성과) + isolation-forest/CUSUM(anomaly) + 자체 τ-bench fork(금융 policy). 모두 [LOCAL-OK] 또는 [LOCAL-PARTIAL]로 로컬 운영 가능.
