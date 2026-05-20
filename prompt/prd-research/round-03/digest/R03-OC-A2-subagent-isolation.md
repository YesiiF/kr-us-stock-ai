---
id: R03-OC-A2-subagent-isolation
round: 3
teammate: OC
axis_id: A2
axis_name: Subagent 디스패치·격리 전략 (isolation: worktree / context: fork)
canonical_axis: subagent-isolation-strategy
kind: digest
extracted_from: R03-OC-full
extracts_sections: ["§Subagent 분류 + Delegation Rule + 반환 포맷 강제"]
tradeoffs:
  - "worktree 격리 (cwd 분리) vs context: fork (memory 분리)"
  - "Subagent 단방향 회신 vs nested 호출 불가"
choices_count: 2
created_at: 2026-05-19
status: final
confidence: medium  # /fork vs EnterWorktree 정확 사양 unresolved (R01-WA-A6 #4)
source_question: |
  Subagent 를 어떻게 분류·디스패치·격리할지. JSON 강제 출력 + 단일 책임 원칙.
sources: []
linked: [R03-OC-full, R02-PI-A2-subagent-fork-worktree, R02-LM-A4-tool-calling-paradigms]
saas_flag: false
unresolved:
  - "R01-WA-A6 #4 /fork-session vs EnterWorktree 정확한 사양 차이"
notes: |
  Parallel tool use 5-15% 실패율 (R02-LM-A4 GitHub #29181) → 항상 retry 의무.
---

# OC A2 — Subagent Dispatch & Isolation

## KR+US 주식 도메인 Subagent 카탈로그 (9개)

```
.claude/agents/
├── kr-screener.md         (KOSPI/KOSDAQ 1차 스크리닝)
├── us-screener.md         (US 1차 스크리닝, FinViz/FMP)
├── fundamental-analyst.md (재무제표 정량 분석)
├── technical-analyst.md   (차트·패턴; 표는 코드 추출, LLM은 해석 — R02-AT-A4)
├── risk-officer.md        (포지션 사이징·VaR)
├── portfolio-synthesizer.md (KR×US 통합 결정)
├── reviewer.md            (부모 DNA — Enhanced L2)
├── fact-checker.md        (부모 DNA — claim-by-claim)
└── translator.md          (부모 DNA — EN→KO + glossary)
```

각 subagent **단일 책임**, **JSON only 출력 강제** (R01-WA-A6).

## Delegation Decision Tree

```python
def should_delegate(task):
    if task.estimated_tool_calls >= 10 or task.estimated_output_tokens >= 5000:
        return "subagent"        # 컨텍스트 오염 방지 (P2)
    if task.requires_deep_domain_expertise:
        return "subagent"        # 전문성 위임
    if task.type == "scenario_branch" and len(task.scenarios) >= 2:
        return "fork"            # /fork-session
    if task.type == "concurrent_specialist_debate":
        return "team"            # Agent Teams (EXPERIMENTAL)
    return "main"                # SOT 직접 갱신
```

## 격리 전략 비교

| 메커니즘 | 격리 차원 | 사용 시점 | LOCAL |
|---|---|---|---|
| `isolation: worktree` | cwd / FS | 도메인 분석 (KR/US 병렬 스크리닝) | [LOCAL-OK] |
| `context: fork` (R02-PI-A5) | memory | 시나리오 대조 가설 | [LOCAL-PARTIAL] |
| `/fork-session` | transcript | session 분기 (parent 불변) | [LOCAL-PARTIAL] |
| Nested subagent | (불가능) | — | **BLOCKED** (R02-PI-A2) |

**Unresolved**: /fork-session vs EnterWorktree 정확한 직교성 (R01-WA-A6 #4) — round-04 결정.

## 반환 포맷 강제 (Subagent system prompt)

```yaml
---
name: kr-screener
description: KOSPI/KOSDAQ daily screener — single-task, JSON-only output
model: opus
tools: Read, Bash, WebFetch
maxTurns: 30
---
## Output Contract (MANDATORY)
JSON only:
{
  "run_id": "01HXYZ...",
  "market": "KR",
  "as_of": "2026-05-19T15:30:00+09:00",
  "candidates": [{"ticker": "005930", "name": "...", "score": 0.87, ...}],
  "pacs": {"F": 88, "C": 92, "L": 85, "min": 85},
  "warnings": [],
  "data_sources": ["KIS REST /v1/...", "..."]
}
```

- Schema violation → Orchestrator 가 max 3회 retry (R02-LM-A4 parallel 실패 대비).
- 정량 데이터 (가격·재무) Bash 도구로 코드 추출, LLM 은 해석만 (R02-AT-A4 T8: "표 LLM 직접 해석 금지").

## Parallel tool use 실패율 대응

R02-LM-A4: Anthropic parallel tool use **5-15% 실패율** (GitHub #29181):
- 3개 parallel Task call 의도 → 1개만 emit, 2개 hallucinate.
- **대응**: 항상 retry 로직 + 결과 회수 후 누락 task 자동 재dispatch.

## LOCAL 매핑

| 도구 | 태그 |
|---|---|
| `.claude/agents/*.md` + Agent tool | [LOCAL-OK] (모델 호출 API) |
| `isolation: worktree` | [LOCAL-OK] |
| `context: fork` | [LOCAL-PARTIAL] |
| `/fork-session` | [LOCAL-PARTIAL] |
| Nested subagent | **BLOCKED** (R02-PI-A2 격리) |
