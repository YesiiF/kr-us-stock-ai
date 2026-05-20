---
id: R03-SH-A6-slash-commands
round: 3
teammate: SH
axis_id: A6
axis_name: Custom slash command 디자인 (general lifecycle + specific domain)
canonical_axis: slash-command-design
kind: digest
extracted_from: R03-SH-full
extracts_sections: ["§Custom commands 설계 양 branch", "§Concrete command markdown — /risk-status, /place-kr-order"]
tradeoffs:
  - "General lifecycle verbs (재사용) vs Specific domain verbs (정밀)"
  - "Argument-hint 명확 vs allowed-tools 좁히기"
choices_count: 14  # 14 commands 권장
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  Slash command 14개 (general 4 + specific 10) 가 어떤 workflow phase 와 매핑되나.
sources: []
linked: [R03-SH-full, R03-SH-A2-skill-frontmatter, R02-PI-A5-skill-system]
saas_flag: false
notes: |
  `/place-kr-order` 가 `disable-model-invocation: true` skill 의 우회 호출
  진입점 — 사용자 확인 의무 + HITL gate.
---

# SH A6 — Slash Command Design

## 14 권장 command (general 4 + specific 10)

### General lifecycle (4개)

| Command | Phase | 비고 |
|---|---|---|
| `/journal [today\|<date>]` | cross-cutting | Markdown journal append/open |
| `/cost-report [today\|week]` | observability | cost-meter (G17) snapshot |
| `/sot show <section>` | observability | sot-reader (G02) wrapper, read-only |
| `/safe-mode on\|off` | safety | AUTOPILOT env toggle + hook reload |

### Specific domain (10개)

| Command | Phase | 핵심 |
|---|---|---|
| `/morning-brief-kr` | Research | 9 AM KST 장전 브리프 |
| `/morning-brief-us` | Research | 9 AM ET premarket brief |
| `/screen-kr-pad` | Research | KR post-disclosure drift screener |
| `/screen-us-vcp` | Research | US Minervini VCP screener |
| **`/place-kr-order`** | Implementation | KIS order — explicit 사용자 확인 의무 |
| **`/place-us-order`** | Implementation | Alpaca/IBKR order — 동일 |
| `/eod-kr` | Implementation post-step | 16:30 KST 한국 EOD journal |
| `/eod-us` | Implementation post-step | 16:05 ET US EOD journal |
| `/check-vi <ticker>` | observability | VI 상태 quick check |
| `/cross-pair <kr> <us>` | Research | ADR pair spread + hedge 제안 |

## `/place-kr-order` 절차 (HITL 게이트)

```markdown
---
description: KIS 증권 OpenAPI 주문 발행. 반드시 사용자 직접 호출.
              kr-risk-gate 통과 후, kr-order-router 우회 호출. 호출 직전
              주문 내역 표 형식 사용자 확인 의무.
argument-hint: "<ticker:6자리> <side:buy|sell> <qty:int> <order_type> [price]"
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/kr-order-router/scripts/place_order.py *)
---

# /place-kr-order

1. 인자 파싱 (ticker, side, qty, type, [price]).
2. kr-risk-gate skill → actionable=true 확인.
3. kr-market-state skill → 현재 시간대 확인.
4. 사용자에게 표 출력 후 명시적 "확인" 응답 대기:

   | 종목  | 사이드 | 수량 | 주문구분 | 가격  | 예상 슬리피지 | budget |
   | 005930| buy   | 10  | limit   | 78000| 0.05%       | 0.32% / 0.5% |

5. 사용자 "확인" → kr-order-router skill 호출.
6. PostToolUse hook `parse_kis_order_response.py` 자동 처리.
7. `journal/kr/YYYYMMDD-trades.md` append.

## 자동 차단 (kr_order_gate.py + kr-risk-gate 이중)
- 휴장일 / KRX 거래시간 외 / VI 발동 / 외국인 한도 / 매매대금 한도 / 신용 한도
```

## `/risk-status` 절차 (read-only)

```markdown
---
description: Print 현재 portfolio heat / 포지션 / drawdown / 일일 risk-budget remaining. Read-only.
allowed-tools:
  - Read
  - Bash(python3 .claude/skills/sot-reader/scripts/extract.py *)
argument-hint: "[verbose|brief] (default: brief)"
---

# /risk-status
1. sot-reader skill (section=risk, positions).
2. 계산: portfolio_heat_pct, drawdown_today_pct, budget_remaining_pct.
3. Markdown 표 렌더.

| Metric                 | Value     | Threshold | Status |
| Portfolio heat         | 1.7%      | 3.0%      | OK     |
| Drawdown today         | -0.4%     | -2.0%     | OK     |
| Budget remaining (day) | 0.30%     | -         | -      |
| Open positions         | 4 / 10    | 10        | OK     |
```

## 디자인 원칙

1. **allowed-tools 좁힘** — `Bash` 전체 X, 특정 스크립트만.
2. **argument-hint 명확** — `"<ticker:6자리> <side:buy|sell> <qty:int>"`.
3. **HITL gate** — order command 는 사용자 확인 무조건 의무.
4. **Read-only command** 는 명시적 (`/risk-status`, `/sot show`).
5. **Workflow phase 매핑** description 1순위.

## LOCAL 매핑

| Command 카테고리 | 태그 |
|---|---|
| All slash command (markdown) | [LOCAL-OK] |
| Bash 호출 스크립트 | [LOCAL-OK] |
| Order command (KIS/Alpaca 호출) | [LOCAL-PARTIAL] (네트워크 endpoint) |
