---
id: R03-WS-A7-hybrid-pattern
round: 3
teammate: WS
axis_id: A7
axis_name: Hybrid 패턴 H-1 / H-2 / H-3 (Procedural backbone + Declarative pocket)
canonical_axis: hybrid-layered-architecture
kind: digest
extracted_from: R03-WS-full
extracts_sections:
  - "Branch 1.1 vs 1.2 §혼합 가능 여부 및 패턴"
  - "Pattern H-1 / H-2 / H-3 details"
  - "Net recommendation"
tradeoffs:
  - "Procedural 안전 (자본 경계) vs Declarative 유연 (탐색 경계)"
  - "단일 style enforcement vs hybrid validator 복잡도"
choices_count: 3  # H-1 / H-2 / H-3
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  두 branch 의 hybrid 가능 패턴 3종 — 어느 패턴이 본 PRD 의 default 인가.
sources: []
linked:
  - R03-WS-full
  - R03-WS-A1-workflow-style
  - R03-OC-A7-hybrid-4layer
  - R03-SH-A7-hybrid-4layer
  - R03-VQ-A8-risk-proportional-hybrid
  - R03-SR-A8-hybrid-control-data
  - R02-AT-A7-classical-principles
saas_flag: false
notes: |
  본 axis는 5 영역 hybrid 추천의 공통 시작점. R02-AT-A7 §5 "검증된 인프라
  위에 modern agentic 얹기" 의 WS 도메인 구현.
---

# WS A7 — Hybrid Patterns (H-1 / H-2 / H-3)

## R02-AT-A7 §5 의 본 도메인 적용

> "검증된 인프라(5.2) 위에 modern agentic(5.1) 얹는다."

WS 의 번역: Procedural backbone + Declarative pocket.

## Pattern H-1: Procedural backbone + Declarative research pocket (권장)

```markdown
# Daily Workflow (Hybrid)

## Research
### 1. (declarative-pocket) Market environment analysis
- **Style**: declarative
- **Pocket spec**: pockets/market-env.declarative.md
- **Pocket exit**: state.yaml.outputs.market_env produced + schema-valid + pACS >= 70
- **Pocket budget**: max_wall_clock_sec: 600, max_retries: 2
- **Orchestrator authority**: full within pocket
- **On pocket failure**: escalate human

## Planning  (procedural)
### 2. (team) EOD fetch ... [procedural as before]
### 3. VCP screening ... [procedural as before]
...

## Implementation (procedural)
### 7. Trade proposal ... [procedural as before]
```

- `(declarative-pocket)` 마커: orchestrator 가 해당 step만 1.1 style 로 처리.
- 출력은 procedural backbone 에 plug back.
- Pocket boundary = SOT write 의 단일 writer rule 유지.

**왜 이게 default 인가**:
- Procedural backbone 이 audit + Saga + determinism 보존 (자본 경계).
- Declarative pocket 이 Plan-and-Execute 강점 활용 (탐색).
- Boundary 가 SOT write point — 절대 기준 2 합치.

## Pattern H-2: Procedural skeleton + Declarative remediation

```yaml
on_failure:
  retry: 3
  remediation_pocket: pockets/eod-fetch-remediation.declarative.md
  remediation_budget: { max_wall_clock_sec: 300 }
  escalate: human   # pocket 도 실패 시
```

- Procedural step 이 retry 후 실패 → 인간 escalation 전에 declarative remediation
  pocket 시도.
- 예: "pykrx 실패 시 cached previous-day data + degraded mode SOT flag".
- Happy path 결정성 유지 + 복원성 ↑.

## Pattern H-3: Declarative outer + sealed procedural cores

```yaml
declarative_workflow:
  goals:
    - intent: produce trade proposals for KR+US
      capabilities_needed: [eod-pipeline-kr, eod-pipeline-us, risk-checker]
      procedural_subworkflows:
        eod-pipeline-kr: subflows/kr-eod.procedural.md
        eod-pipeline-us: subflows/us-eod.procedural.md
        risk-checker: subflows/risk-check.procedural.md
```

- Outer orchestrator 가 *whether* to run KR/US/both/neither 결정 (market closure
  detection).
- 각 sub-flow 는 sealed procedural.
- 외부 scheduling 복잡 시 유용 (multi-market timezone, holiday).
- **현재 PRD scope 에는 over-engineered** — round-04+ 후보.

## Routing rules (5 영역 공통 hybrid 원칙)

1. **Domain skill calls infrastructure skill, never reverse**: kr-order-router (L3) → sot-writer (L2), 반대 X.
2. **Hooks: infrastructure first, then domain**: output_secret_filter.py 우선, parse_kis_order_response.py 다음.
3. **Slash commands** domain 참조 시 specific, 수평 verb 시 general.
4. **`paths:` scoping** = L2 vs L3 discriminator (listing budget 관리).
5. **모든 SOT 쓰기는 FSM transition 경유** (SR A4 합치).

## Net recommendation (Phase 4 통합 직접 입력)

**본 PRD scope (KR + US EOD AI 투자 시스템) 의 default = Pattern H-1**:
- Procedural backbone: 데이터 수집 / 스크리너 / 포지션 사이저 / 주문 / 회계
- Declarative pocket: 시장 환경 분석 / 시나리오 분기 / 포스트모텀
- Forbidden: 자본 경계 step 에 1.1 declarative 단독 사용

**다음 차수 (Full-Defensive 시) 추가 검토**:
- H-2 remediation pocket 도입 (특정 step 의 fallback)
- H-3 outer declarative + inner procedural (multi-market scheduling 복잡화 시)

5 영역의 hybrid 가 어떻게 모이는지: [[R03-X-phase234-synthesis]] §"Phase 4 통합".
