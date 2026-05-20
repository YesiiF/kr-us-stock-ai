---
id: R02-X-anchor-check
round: 2
teammate: X
axis_id: X
axis_name: Anchor ② 점검 (로컬 실행 불변 위반 여부)
canonical_axis: safety-gates
kind: crosscut
inventory_type: anchor-check
covers_teammates: [PI, LM, AT, AR, EM]
item_count: 9  # round-02에서 새로 식별된 SaaS-FLAG 9건
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  Round-02 5 teammate가 anchor ② (로컬 실행 불변)을 어떻게 점검했는가.
  위반 0건 확인 + 신규 SaaS-FLAG 식별.
sources: []
linked:
  - R02-X-saas-flag-inventory
  - R02-X-local-execution-matrix
  - R01-X-anchor-check
saas_flag: true
notes: |
  Anchor ② violations 0건 — 모든 teammate가 위반 의심 항목을 SaaS-FLAG로 명시 분리.
  신규 식별 9건 (1차 6건과 별도). mcp__claude_ai_* 6 connector + /schedule cloud routine + LangSmith cloud + Datadog cloud.
---

# R02-X-anchor-check: Anchor ② 점검 결과

## 결론

**Anchor ② violations: 0건**.

5 teammate 모두 위반 의심 항목을 식별 + 명시 분리 + 대체 권고. PRD 본문에 SaaS-FLAG 정책 명문화 필요.

## 5 teammate 점검 요약

| Teammate | 점검 내용 | 위반 | 신규 SaaS-FLAG 식별 |
|---|---|---|---|
| **PI** | Claude Code 컴포넌트 LOCAL 매트릭스 작성. `mcp__claude_ai_*` connector 6종 (Figma/Gmail/Calendar/Notion/Drive 등) 식별 + `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 권고 | 0 | 6 (connector군) |
| **LM** | Claude API + Max 구독 = SaaS-FLAG (모델 추론 자체가 Anthropic 인프라). prompt caching = Anthropic 기능. **로컬 LLM 대안 명시**. | 0 | (1차 6건과 중첩) |
| **AT** | 이론 자체는 로컬 적용 가능. Constitutional AI runtime self-critique 한계 + Reflexion lesson 로컬 SQLite 저장. | 0 | 0 |
| **AR** | **`/schedule` skill = remote agents (cloud routine)** 식별 — 거래 의사결정·주문 금지 + read-only 작업 한정 권고. Telegram MCP = [LOCAL-PARTIAL] 인정. 1Password CLI = SaaS-FLAG. LangSmith·Datadog 명시 차단. ntfy self-host 권장. | 0 | 3 (`/schedule` + LangSmith + Datadog) |
| **EM** | LangSmith cloud lock-in 식별 + Langfuse self-host 권장. Confident AI cloud dashboard 제한 인정. | 0 | (중첩, AR 식별과 동일) |

## 1차 라운드와의 cross-check

| 1차 SaaS-FLAG 항목 | 2차 처리 |
|---|---|
| QuantConnect cloud, Bloomberg Terminal SaaS, Datadog, LangSmith, OpenTelemetry SaaS backends, Pushover cloud | LangSmith·Datadog는 2차 EM/AR이 재확인. Pushover [LOCAL-PARTIAL] 인정, ntfy self-host 대체. |

## 2차 라운드 신규 SaaS-FLAG 9건

1. **`mcp__claude_ai_Figma__*`** (Anthropic cloud connector)
2. **`mcp__claude_ai_Gmail__*`** (Anthropic cloud connector)
3. **`mcp__claude_ai_Google_Calendar__*`** (Anthropic cloud connector)
4. **`mcp__claude_ai_Notion__*`** (Anthropic cloud connector)
5. **`mcp__claude_ai_Google_Drive__*`** (Anthropic cloud connector)
6. **`mcp__ide__*`** (IDE 통합 — Claude Code 내장, [LOCAL-PARTIAL])
7. **Claude Code `/schedule` skill** (remote agent / cloud routine)
8. **LangSmith** (cloud lock-in, self-host 라이선스/복잡도)
9. **Datadog** (agent + SaaS)

→ **상세 인벤토리**: `R02-X-saas-flag-inventory.md`

## PRD에 반영 권고 정책

1. 자동매매 세션 시작 시 `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 (Claude Code launch wrapper).
2. `/schedule` skill 사용은 read-only 작업 (보고서·뉴스 수집·전략 review)만 허용. 거래 의사결정·주문 절대 금지.
3. 시크릿은 sops + age + YubiKey (1Password CLI 회피).
4. Observability backbone = Langfuse self-host (LangSmith 회피).
5. Metric stack = Prometheus + Grafana (Datadog 회피).
6. 알림 backbone = Telegram MCP (외부 의존 인정) + ntfy self-host fallback.

## 자기 점검

### 1층위 — 위반 누락 확인
- 모든 teammate가 anchor ② 점검 섹션 명시.
- 신규 SaaS-FLAG는 raw에서 식별, 본 crosscut에 통합.

### 2층위 — 정책 적용 시 무너지는 가정
- `ENABLE_CLAUDEAI_MCP_SERVERS=false` 강제 시 본 환경에서 사용 가능한 Figma/Gmail/Calendar 등 도구를 자동매매 세션이 잃음 — 다른 분석·보조 세션에서만 사용 (세션 분리).
- `/schedule` cloud routine은 read-only로 한정해도 사용자 시장 데이터가 Anthropic 인프라로 전송됨 (메타 정보 노출). PRD에서 노출 범위 명시 + 사용자 동의.

### 3층위 — 다루지 못한 anchor 면적
- Claude API 자체가 SaaS — 모델 추론·prompt caching은 본질적으로 외부 의존. anchor ②와 "사용 가능성"의 본질적 긴장. PRD에 "허용 가능한 외부 의존 목록" 명문화 필요 (Anthropic API, Telegram, NTP, IANA tz 등).
- 로컬 LLM-heavy 전환 시 anchor ② 충족이지만 신뢰도 갭 — 실 자금 단계 위험.
- Dead-man switch가 외부 fault domain 필요 — anchor와 가용성의 본질적 긴장 (AR 점검).
