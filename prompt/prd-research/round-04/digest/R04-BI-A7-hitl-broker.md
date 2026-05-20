---
id: R04-BI-A7-hitl-broker
round: 4
teammate: BI
axis_id: A7
axis_name: HITL 3대 절대 + broker integration 통합
canonical_axis: hitl-broker-integration
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§9 HITL 3대 절대 통합"]
tradeoffs: ["자동매매 자동성 vs 인간 컨펌 의무"]
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "R02-AT-A8 HITL 3대 절대 + R03-SH `disable-model-invocation` + R03-VQ-A5 multi-channel 을 broker layer 에 통합."
sources: []
linked: [R04-BI-full, R02-AT-A8-safety-alignment, R03-SH-A1-skill-catalog-strategy, R03-VQ-A5-hitl-circuit-killswitch]
saas_flag: false
---

# BI A7 — HITL Broker Integration

## R02-AT-A8 HITL 3대 절대 (L 무관)

1. **신규 주문 발행**
2. **손절선 변경**
3. **포지션 사이즈 증액**

= BR-5 IRREVERSIBLE 정의 그대로.

## Skill → MCP/script 호출 흐름

```
사용자: "삼성전자 10주 시장가 매수"
  ↓
Claude Code → kr-order-router skill 자동 trigger
  ↓
Skill description disable-model-invocation: true → 자동 호출 차단
  ↓
사용자 명시적 /place-kr-order 슬래시 호출
  ↓
Slash command 인간 컨펌 prompt (Claude Code permission)
  ↓
컨펌 후 → mcp__kis__submit_order 또는 Bash script
  ↓
broker call
```

## /place-kr-order slash command

```markdown
---
description: KIS KOSPI/KOSDAQ 주문 발행. BR-5 IRREVERSIBLE. HITL required.
allowed-tools: mcp__kis__submit_order, mcp__kis__get_quote, Read
argument-hint: <symbol> <buy|sell> <qty> <price> [tp] [sl]
---
# /place-kr-order

당신은 차례로 수행:
1. `mcp__kis__get_quote(symbol)` 현재가 조회
2. 사용자에게 표 형식 보여주고 명시적 "yes" 컨펌 대기:
   - 종목 / 방향 / 수량 / 지정가 / 현재가 / 예상 체결액
   - kill_switch_active 상태 / 일일 PnL / L 신뢰 level
3. 컨펌 후 `mcp__kis__submit_order(workflow_id, task_id, attempt, ...)` 호출
4. 결과 SOT `outputs.orders[]` 기록 (orchestrator 후처리)

## 절대 규칙
- 컨펌 없이 호출 금지
- kill_switch_active=true 면 즉시 거부
- "yes"/"확인"/"place" 외 응답 시 cancel
```

## Multi-channel HITL escalation (R03-VQ-A5)

R03-VQ-A5 의 InFlightUnknown / partial fill / broker_api CB open / saga 실패 → 자동 escalation. 순위:

1. **Claude Code permission prompt** [LOCAL-OK] — primary
2. **Desktop notification** (win11toast) [LOCAL-OK]
3. **Telegram bot** [LOCAL-PARTIAL + SaaS-FLAG] — secondary fault domain
4. **외부 dead-man receiver** [LOCAL-BLOCKED] — anchor ② 위반 → 제외

## Hybrid 4-Layer 매핑 (R03 패턴 보존)

```
Layer 1 (script direct): 개발, 1 broker, paper trading
    → scripts/playground/*.py
Layer 2 (stdio MCP): production, 6 broker 통합
    → brokers/{kis,alpaca,ibkr,kiwoom-rest,kiwoom-legacy,ls}-mcp.py
Layer 3 (skill): kr-order-router, us-order-router
    → MCP tool 호출 (disable-model-invocation: true)
Layer 4 (slash command): /place-kr-order, /place-us-order
    → 인간 컨펌 후 skill 호출
```

각 layer 가 위 layer 만 호출.

## LOCAL 태그

- HITL channel 1 (Claude permission) / 3 (desktop) = [LOCAL-OK]
- HITL channel 2 (Telegram) = [LOCAL-PARTIAL + SaaS-FLAG]
- HITL channel 4 (외부 dead-man) = [LOCAL-BLOCKED] (anchor ②)

## 구현 우선순위 (R04 BI 전체)

| Phase | 항목 |
|---|---|
| P0 | dedup.sqlite + kill-switch + KIS+Alpaca MCP + paper trading + kr/us-order-router skill + /place-* slash |
| P1 | mcp_supervisor.py hook + KIS WebSocket H0STCNI0 + KIS bracket 시뮬 layer |
| P2 | IBKR MCP + IBC + Watchdog + 일요일 alert + 키움 REST MCP |
| P3 | 키움 OpenAPI+ 32-bit worker + LS REST + Tiger (검토만) |
