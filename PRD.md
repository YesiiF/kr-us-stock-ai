# PRD — 한국·미국 주식 AI 투자 자동화 시스템

> 로컬 Claude Code 기반 agentic workflow automation system.
> AgenticWorkflow 의 자식 시스템 (DNA 유전).
> 본 문서는 PRD 본문이며, 사전 조사 통합 입력은 `prompt/prd-research/final-research.md`.

---

## 메타

| 항목 | 값 |
|---|---|
| 작성 시점 | 2026-05-19 |
| 통합 입력 | `prompt/prd-research/final-research.md` (Round-01~04 통합) |
| 부모 시스템 | AgenticWorkflow (`CLAUDE.md`, `soul.md`, `AGENTS.md`) |
| 자식 시스템 결과물 | `workflow.md` (별도, PRD 확정 후 작성) |
| 채택 시나리오 default | **Balanced (3.B)** — Full-Defensive 또는 Rapid-Prototype 으로 변경 가능 |
| 적용 LLM 정책 | **옵션 A**: Anthropic Claude Code 본체 + 로컬 LLM + OpenAI Codex 보조. Gemini 차단 |
| Anchor 적용 | ① 품질 절대우선 / ② 로컬 실행 불변 / ③ 승인 후 산출 — `CLAUDE.md` 절대 기준 1/2/3 |
| 적용 LOCAL 카테고리 | LOCAL-OK / LOCAL-PARTIAL / LOCAL-BLOCKED / **LOCAL-BLOCKED-POLICY** (신규) / LOCAL-HARDWARE / LOCAL-MEMORY-ONLY / LOCAL-OS |
| 사용자 자가진단 | 12항 미답 시 default 가정 사용 — §2 명시 |
| 검증 필요 사실 | F1 (Max 한도) + F2 (API 단가) — 공식 page 직접 검증 의무 |

---

## §1. 시스템 개요

### §1.1 목적

사용자(1인 운영자)가 한국(KOSPI / KOSDAQ / KONEX) + 미국(NYSE / NASDAQ) 주식 시장에서 AI agentic workflow 를 통해 매매 의사결정 보조 → 페이퍼 검증 → 부분 자율 주문까지 단계적으로 사용하는 시스템. 사용자의 **로컬 컴퓨터** 단일 PC 에서 동작.

핵심 가치:
1. **자본 보호 절대우선** — HITL 3대 절대(신규 주문 / 손절 변경 / 사이즈 증액) L3 자율 단계에서도 양보 불가.
2. **로컬 실행 불변** — orchestration, SOT, 시크릿, 감사 로그는 사용자 PC에만 거주. 트레이딩 결정 경로의 SaaS 의존 차단.
3. **추적 가능성** — 모든 결정에 source 인용, 4 시나리오 replay 회귀, RPO 5분 / RTO 30분.
4. **점진적 자율성** — L0 Observe → L1 Suggest → L2 Approve → L3 Execute(HITL), 자동 강등 트리거.

### §1.2 비목표 (Out of scope)

본 PRD는 다음을 다루지 않는다 (후속 round 또는 별도 PRD):

| 영역 | 후속 |
|---|---|
| 법·세·규제 (audit trail 5년 / 자동매매 등록 / 양도세·W-8BEN 자동화 / 변호사 자문) | round-05 |
| Gemini Vertex AI 합법 경로 비용 모델 | round-05 (사용자 의지 변경 시) |
| KIS WS / 키움 REST / LS IP / IBKR 일요일 / BOK ECOS rate / KRX OTP / yfinance 대체 / Polygon vs Finnhub 정량 | round-04b |
| Claude Code 미해소 사양 (apiKeyHelper / Effort level / Plugin marketplace / Console API key usage 등 30+) | round-02b |
| causal inference / bandit / adversarial / training cutoff leakage / per-symbol FSM ROI / Guard DSL / Langfuse v4 migration | round-06 |
| 사용자 신뢰의 정성적 면, 시스템 evolution roadmap (1-3년), 하드웨어 evolution | 별도 PRD |

### §1.3 부모-자식 관계 (DNA 유전)

`soul.md §0` 의 DNA 유전 원칙: 본 시스템은 AgenticWorkflow 부모 유기체의 자식 시스템이다.

**유전되는 게놈**:
- 헌법: CLAUDE.md 절대 기준 1/2/3 (품질 / SOT / CCP)
- 구조: 4-Layer hybrid (daemon / orchestrator / subagent / fork)
- 검증: pACS L0-L2 4계층 + V0-V5 + BR-1-5
- 안전: HITL 3대 절대 + kill-switch + circuit breaker
- 기억: PreCompact + Knowledge Archive + `_context_lib.py` 90% 재사용
- 비판: `reviewer.md` / `fact-checker.md` 패턴
- 투명: `query_workflow.py` 단일 진입점 관측

### §1.4 4-Layer Hybrid 아키텍처

`final-research.md §1.2` 인용:

```
L1. Daemon layer       (NSSM/launchd/systemd 24/7) — 시장 모니터, idempotent 주문 트리거, 스케줄
L2. Orchestrator       (Centralized — workflow.md 단일 SOT writer)
L3. Specialist subagents (격리된 context, 결과 summary만 회수)
L4. /fork-session      (시나리오 분기, 결과 파일 회수 모더레이터)
```

**SOT 쓰기 권한 매트릭스**:
- L1 daemon: 트리거 + idempotent broker 주문만. FSM 쓰기 불가.
- L2 Orchestrator: **단독** FSM control plane 쓰기 권한.
- L3 subagents: 결과 summary 만 회수. SOT 직접 쓰기 금지.
- L4 /fork-session: 분기 결과 파일 산출. Orchestrator 가 회수.

근거: `R02-PI-A2` (subagent 격리) + `R02-AR-A2` (process persistence) + `R02-AT-A3` (Swarm 거부 4/5 합의) + `R03-OC-A6` (SOT writer policy).

### §1.5 호스트 환경 가정 (Balanced default)

| 항목 | 값 | 출처·근거 |
|---|---|---|
| OS | Windows 11 default (macOS / Linux 호환 분기) | `R01-X-assumptions` #2 |
| RAM | 16-32GB | `R04-OI-A9` Hybrid 적합 조건 |
| SSD | 256-512GB | `R04-DI-A2` Heavy cache 80-150GB 수용 |
| GPU | 24GB VRAM 1회 투자 (₩3-5M) | `R04-LI-A3` Qwen3-32B local |
| 네트워크 | 일반 가정 (broker 일부 IP 등록 정책 — 개인 계좌 우선 무관) | `R04-BI-A1` |
| PC 가용성 | trading-hours만 (default 가정) | `R01-X-assumptions` #3 |
| UPS / 백업 회선 | 없음 (default) | `R01-X-assumptions` #3 |

미답 자가진단 항목은 §2 default 가정 사용. PRD revise 트리거: 사용자 답변 제공 시.

---

## §2. 사용자 자가진단 + Default 가정

### §2.1 자가진단 12항 (PRD 진입 전 필수)

`prompt/prd-research/round-01/crosscut/R01-X-assumptions-needed.md` 12항. 사용자 답변 1페이지 yaml 권장.

```yaml
user_profile:
  anthropic_plan: <Pro|Max5|Max20|API|혼합>            # 영향: Branch A vs B, 비용 모델
  os_primary: <Windows11|macOS|Linux>                   # 파일 락·OS 키체인·Docker
  os_secondary: <none|Windows11|macOS|Linux>
  wsl2: <true|false>
  pc_uptime: <24h|trading-hours|business-hours>         # 미국장 자동화 범위
  ups_present: <yes|no>
  backup_internet: <yes|no>

trading:
  brokers_intended:
    kr: [<kis|ls|kiwoom|none>]
    us: [<alpaca|ibkr|fidelity|schwab|none>]
  paper_only_period_days: <0|30|90|...>
  frequency: <swing|day|midterm|longterm|mixed>
  symbol_count_target: <under-50|50-100|over-100>
  capital_range: <under-10M|10-100M|over-100M>  # KRW 또는 USD
  markets_intended: [kr, us, hk, jp, eu]

autonomy:
  max_level_allowed: <L0|L1|L2|L3|L4>
  daily_loss_cap_pct: <0.5|1|2|3>
  position_concentration_cap_pct: <number>
  kill_switch_channels: [telegram, email]

user_skills:
  coding_level: <power-user|intermediate|beginner|none>
  python: <expert|moderate|beginner|none>
  cli: <comfortable|sometimes|never>
  yaml_edit: <ok|with-guide|no>
  hook_writing: <ok|with-guide|no>
  mcp_debugging: <ok|with-guide|no>

llm_policy:
  claude_only: <true|false>
  fallback_providers: [openai]                  # 옵션 A: openai만, gemini 차단
  local_llm_allowed: <true|false>

retention:
  audit_log_years: <1|3|5|7>                    # round-05 법·세 의존
  backup_medium: <external-ssd|personal-cloud|nas|none>
  encryption_required: <yes|no>

storage:                                         # 신규 — round-04 추가 항목
  disk_total_gb: <256|512|1024|...>             # Heavy cache 80-150GB 수용 여부
  ram_gb: <16|32|64|...>                        # Langfuse 14GB peak 가능 여부
  gpu_vram_gb: <0|8|16|24|48|...>               # Qwen3-32B local 가능 여부
```

### §2.2 미답 시 Default 가정 (revise 트리거)

`R01-X-assumptions-needed §"미확보 시 사용되는 default 가정"` + round-04 신규 추가:

| # | 항목 | Default | 위험 / Revise 트리거 |
|---|---|---|---|
| 1 | Anthropic 플랜 | Max 20× | 비용 모델 오차 큼. F2 검증 후 정밀화 |
| 2 | OS | Windows 11 단일 | Windows 전용 코드 양산 위험 |
| 3 | PC 가용성 | trading-hours만 | 미국장 자동화 제한 |
| 4 | 거래 빈도 | swing | 데이트레이드 시 v1 재작성 |
| 5 | 종목 수 | <50 | 100+ 시 컨텍스트 설계 재검토 |
| 6 | 자율성 | L1 Suggest | L3+ 원하면 게이트 재설계 |
| 7 | 페르소나 | A 파워 유저 | B 페르소나 가까우면 UI 마법사 추가 |
| 8 | 자본 규모 | ₩10-50M | < ₩5M = Rapid-Prototype, ≥ ₩50M = Full-Defensive |
| 9 | 보관 기간 | 5년 (한국 자본시장법 추정) | round-05 법·세 확정 후 정밀화 |
| 10 | LLM 병행 | **옵션 A** (Anthropic + Codex + 로컬, Gemini 차단) | 사용자 의지 변경 시 round-05 |
| 11 | 디스크 용량 | 256GB+ | <256GB 시 cache 정책 재조정 |
| 12 | RAM | 16-32GB | <16GB 시 Langfuse 본격 사용 불가, 5.2 baseline 만 |

### §2.3 자가진단 자동화

`setup_init.py` 확장 항목:
- (a) 디스크 free space detect → 256GB 미만 시 경고.
- (b) RAM detect → 16GB 미만 시 Hybrid Obs 사용 차단.
- (c) GPU VRAM detect → 24GB 미만 시 Qwen3-32B 차단 + Llama 3.1 8B fallback.
- (d) OS detect → Windows / macOS / Linux 분기 SOP 자동 선택.
- (e) Anthropic plan detect (API key 환경변수 → 경고, Codex 우회 detect → 옵션 A 확인).

---

## §3. 절대 기준 + DNA 유전

### §3.1 ABSOLUTE ANCHOR (3대)

부모 `CLAUDE.md` 절대 기준 1/2/3 의 자식 적용 형태:

#### Anchor ① — 최종 결과물의 품질

**"속도, 토큰 비용, 작업량, 분량 제한은 완전히 무시한다. 유일한 기준은 최종 결과물의 품질이다."**

본 시스템 적용:
- 검증 단계 (V0-V5) 의 강도는 BR(Blast-radius) 에 비례. BR-5/4 = strict, BR-3 = sampling, BR-2/1 = light.
- LLM 비용·토큰 절감을 위해 안전 절차 생략 금지.
- 코드 단순성을 위해 KIS dedup SQLite 생략 금지 (Knight Capital 2012 회피).

#### Anchor ② — 로컬 실행 불변 + OpenAI/Gemini 추가 제약

**"이 시스템은 사용자의 로컬 컴퓨터에서만 작동한다. SaaS·클라우드 호스팅·원격 실행 전제는 어떤 형태로도 허용되지 않는다."**

**추가 제약 (round-04 사용자 명시)**:
- **OpenAI**: Claude Code CLI 내부 호출 (`codex-plugin-cc` 2026-03 공식). API key 직접 금지.
- **Gemini**: Google 2026-04 ToS enforcement 로 CLI oauth-personal 우회 = 계정 정지 위험 → **차단**. Vertex AI API key = 사용자 의지로 금지 (round-05 의지 변경 검토).

LOCAL 태그 7종 (round-04 신규 카테고리 포함):

| 태그 | 의미 |
|---|---|
| `[LOCAL-OK]` | 완전 로컬 또는 trading party 만 |
| `[LOCAL-PARTIAL]` | endpoint cloud + key/lib local |
| `[LOCAL-BLOCKED]` | 기술적 SaaS 또는 anchor ② 위반 |
| `[LOCAL-BLOCKED-POLICY]` (신규) | vendor ToS 위반 — 정책 차단 |
| `[LOCAL-HARDWARE]` | 물리 토큰 (YubiKey 등) |
| `[LOCAL-MEMORY-ONLY]` | 디스크 저장 금지, 메모리 한정 |
| `[LOCAL-OS]` | OS-bound credential store |

#### Anchor ③ — 승인 후 산출

**"코드를 작성·수정·추가·삭제하기 전에 Step 1(의도 파악) → Step 2(영향 범위 분석) → Step 3(변경 설계) 를 내부적으로 수행."**

본 시스템 적용:
- HITL 3대 절대 — 신규 주문 / 손절 변경 / 사이즈 증액은 L3에서도 사용자 명시 승인 의무.
- 자동 강등 발생 시 사용자 알림 + 승인 후 복귀.
- `_round-meta.yaml` 의 escalation 결정 패턴 — 사용자 결정 시점·근거 기록.

### §3.2 Anchor 간 우선순위

**Anchor ① (품질) > Anchor ② (LOCAL) ≈ Anchor ③ (승인)**.

상충 시:
- ② 가 흔들리면 ①③ 실행 중단 후 보고 (= Gemini ToS 시나리오에서 적용된 패턴).
- ③ 의 "결론 단정 금지" 정신은 본 PRD 의 "Balanced default 권장"이 사용자 최종 결정 전까지 단정 아님을 의미.

### §3.3 DNA 유전 — 부모 게놈 상속

| 부모 게놈 | 자식 시스템 적용 |
|---|---|
| `CLAUDE.md` 절대 기준 1/2/3 | 본 PRD §3.1 그대로 적용 |
| `AGENTS.md` 방법론 SOT | 자식의 `AGENTS.md` 신규 작성 (자식 시스템 도메인 — 트레이딩) |
| `soul.md §0` DNA 유전 | 본 PRD §1.3 |
| `docs/protocols/code-change-protocol.md` (CCP 3단계) | `agents/` workflow 의 각 step 에 의무 |
| `docs/protocols/quality-gates.md` (L0-L2 + V0-V5) | §8 Verification 매핑 |
| `docs/protocols/autopilot-execution.md` | §11 Safety gates 매핑 |
| `docs/protocols/ulw-mode.md` (Sisyphus + Decomposition + Bounded Retry) | §11 Retry 예산 정책 |
| `.claude/agents/{translator, reviewer, fact-checker}.md` | 자식의 동일 패턴 재사용 |
| `.claude/hooks/scripts/*` (13 hook + 검증 14항) | 자식의 hook 카탈로그 + 신규 broker/data 검증 추가 |
| `.claude/skills/workflow-generator/` | 자식의 workflow.md 생성에 부모 스킬 사용 |

근거: `soul.md §0`, `CLAUDE.md` "자식 시스템은 부모의 전체 게놈을 내장한다".

---

## §4. 시나리오 선택 + 점진 강화 로드맵

### §4.1 3 시나리오 정량 비교 (4-discussion 매트릭스 4/4 합의)

`final-research.md §1.4` + `R03-X-phase234-synthesis` + `R04-X-phase234-synthesis` 통합:

| 기준 | Full-Defensive (3.A) | **Balanced (3.B) — default** | Rapid-Prototype (3.C) |
|---|---|---|---|
| 코드량 | ~7500줄 | ~4000줄 | ~1400줄 |
| 구현 기간 | 8-12주 | 4-6주 | 1-2주 |
| 토큰 일일 | +150-250% | +30-50% | +0-15% |
| 디버깅 | 매우 높음 | 중-상 | 보통 |
| 6개월 확장 비용 | 낮음 | 중 | 높음 |
| 외부 의존 수 | 14+ | 6-8 | 3-4 |
| 일일 비용 (Anthropic + 데이터) | ~$15-25 | ~$5-10 | ~$3-5 |
| HW 투자 | ₩300K-1M | ₩3-5M 1회 | 0 |
| Brokers | KIS+Alpaca+IBKR+키움+LS 전체 MCP | **KIS + Alpaca MCP P0**, 나머지 Phase 2 | KIS REST + paper trading 만 |
| Data | 모든 source 2.1 + Polygon Advanced + Tiingo Power | **DART + KRX EOD + FRED + SEC EDGAR 2.1 + Finnhub Free WS + KIS WS** | DART + KRX EOD + PyKRX (US 미포함) |
| LLM | Anthropic + Codex + Qwen3 + Llama multi-judge | **Anthropic + Qwen3-32B + Llama 3.1 70B + Codex 옵션 A** | Anthropic only |
| Auth | sops + age + YubiKey 2부 + per-broker IP allowlist + audit log layer | **sops + age + YubiKey 2부 (T1) + Win Credential Manager (T2/T3)** | OS keyring only |
| Obs | Langfuse v3 풀스택 + Prom + Grafana + Loki + Alertmanager + ntfy self-host | **5.2 baseline + Prom light (~600MB) + Telegram bot + nightly HTML** | File JSONL + win11toast |
| HITL 3대 절대 | ✓ | ✓ | ✓ |
| 적합 자본 | ≥ ₩50M | ₩10-50M | < ₩10M |

### §4.2 Balanced default 선택 근거 (4관점 4/4 합의)

`R03-X-phase234-synthesis §"Phase 2 — 4관점 토론 매트릭스"` + `R04-X-phase234-synthesis §"Phase 2"`:

| 패턴 | 2.A 표현 | 2.B 안정 | 2.C 속도 | 2.D 유지 | 합의 |
|---|---|---|---|---|---|
| Procedural backbone (WS 1.2) | ✓ | ✓ | △ (template) | ✓ | **4/4** |
| Declarative pockets (WS 1.1) for research | ✓ | △ | ✓ | ✓ | **4/4** 보조 |
| Centralized orchestration (OC 2.1) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| Distributed daemons (24/7) | ✓ | ✓ | △ | ✓ | **4/4** 보조 |
| L2 general (SH 3.1) | ✓ | ✓ | △ | ✓ | **4/4** |
| L3 domain (SH 3.2) | ✓ | ✓ | △ | ✓ | **4/4** |
| Risk-proportional verify (VQ hybrid) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| FSM control plane (SR 5.2) | ✓ | ✓ | △ | ✓ | **4/4** |
| File-based data plane (SR 5.1) | ✓ | ✓ | ✓ | ✓ | **4/4** |
| **BI Centralized stdio MCP** | ✓ | ✓ | △ (6 process) | ✓ | **4/4** |
| **DI Heavy cache (2.1)** | ✓ | ✓ | △ (디스크 80-150GB) | ✓ | **4/4** |
| **LI Anthropic + 로컬** | △ | ✓ | △ | ✓ | **4/4** |
| **AI Hybrid (sops T1 / keyring T2-3)** | ✓ | ✓ | △ | ✓ | **4/4** |
| **OI Hybrid (5.2 + Prom light)** | △ | ✓ | ✓ | ✓ | **4/4** |
| HITL 3대 절대 | — | ✓ | ✓ | ✓ | **4/4** (불변) |
| KIS dedup SQLite | — | ✓ | ✓ | ✓ | **4/4** (Knight 회피) |

→ 5/5 영역 default 가 Balanced 와 정합. 사용자 최종 결정은 §2 자가진단 후 가능.

### §4.3 점진 강화 로드맵 (`final-research.md §5.1 §18`)

```
Phase 1 (1-2주, Rapid-Prototype 등급)
  ├── L0 Observe + paper trading 시작
  ├── KIS REST + DART + KRX EOD + PyKRX
  ├── Anthropic Claude Code only
  ├── OS keyring + JSONL + win11toast
  └── HITL 3대 절대 + 일일 PnL kill-switch

Phase 2 (4-6주, Balanced 등급) — 본 PRD default
  ├── L1 Suggest → L2 Approve (paper 90일 통과 시 L3 검토)
  ├── KIS + Alpaca MCP wrapper P0
  ├── + 로컬 LLM (Qwen3-32B local) + Codex 옵션 A
  ├── sops + age + YubiKey 2부 + OS keyring 분리
  ├── 5.2 baseline + Prom light + Telegram bot
  ├── Risk-proportional verification
  └── KIS dedup SQLite + circuit breaker + 4 시나리오 replay

Phase 3 (8-12주, Full-Defensive 등급) — 자본 ≥ ₩50M
  ├── L3 Execute under HITL (3대 절대 유지)
  ├── + IBKR + 키움 + LS MCP wrapper
  ├── + Polygon Advanced + Tiingo Power
  ├── + NUC mini-server obs (Langfuse v3 풀스택)
  ├── per-symbol FSM (round-06 검토 후)
  └── audit log 5년 보존 (round-05 법·세 의존)
```

### §4.4 자동 강등 트리거

`R02-EM-A8`:
- Schema rate < 99% (1주 이동평균) → L3 → L2.
- ECE > 0.15 (4주 이동평균) → L2 → L1.
- κ (multi-judge agreement) < 0.4 → 자동 L1 강등.
- 사용자 3회 연속 거부 → 자동 L1 강등.
- Live-paper divergence > 25% → L3 → L2.
- 일일 PnL ≤ -2% → kill-switch 발동 (모든 자율 단계 정지).

### §4.5 단계 승급 게이트 (Phase 1 → 2 → 3)

| 게이트 | 조건 | 출처 |
|---|---|---|
| Phase 1 → 2 | paper trading 90일 + schema rate ≥99% + paper-backtest gap ≤0.5 | `R02-EM-A6`, `R01-OA-A5` |
| Phase 2 → 3 | live-paper divergence ≤25% (8주 이동평균) + ECE ≤0.10 (4주) + 4 시나리오 replay 통과 | `R02-EM-A6/A7` |
| 어느 단계든 강등 | §4.4 트리거 발동 | `R02-EM-A8` |

---

## §5. Workflow Script — Pattern H-1

`R03-WS-A7` (Procedural backbone + Declarative pocket).

### §5.1 워크플로우 표현 형식

**Procedural backbone (1.2)** — 각 step 명시:

```yaml
# workflow.md (자식 시스템의 결과물)
workflow:
  id: kr-us-eod-2026q2
  kind: trading-eod
  phases:
    research:
      tasks:
        - id: fetch-kr-eod
          agent: data-fetcher-kr
          input: { date: today, market: kospi+kosdaq }
          output: outputs/kr-eod-{date}.parquet
          verification:
            schema: contracts/kr-eod.schema.json
            rules: contracts/kr-eod.rules.yaml
          on_failure:
            retry: 3
            backoff: [5, 15, 60]
            escalate_to: telegram-bot
            saga_compensation: null  # read-only
        - id: fetch-us-eod
          # ... 유사
    planning:
      tasks:
        - id: synth-thesis-kr
          agent: thesis-synthesizer
          input: { source: outputs/kr-eod-{date}.parquet }
          output: outputs/thesis-kr-{date}.yaml
          verification:
            schema: contracts/thesis.schema.json
            rules: contracts/thesis.rules.yaml
            judge: { model: qwen3-32b-local, rubric: contracts/thesis.judge.yaml }
          br: 2   # notify only
    implementation:
      tasks:
        - id: order-router-kr
          agent: kr-order-router
          input: { thesis: outputs/thesis-kr-{date}.yaml }
          output: outputs/orders-kr-{date}.yaml
          verification:
            schema: contracts/order.schema.json
            rules: contracts/order.rules.yaml
            hitl:
              required: true                # HITL 3대 절대
              channels: [cc-permission, telegram, win11toast]
              timeout_seconds: 600
              fallback: cancel               # timeout 시 주문 취소
          br: 5   # large live, irreversible
          on_failure:
            retry: 2                          # BR-5/4 max 2 (R02-AR-A5)
            saga_compensation: cancel-pending
            escalate_to: kill-switch
```

**Declarative pocket (1.1)** — 연구·탐색 단계만:

```yaml
research_pocket:
  question: "2026Q2 KOSPI 반도체 섹터 alpha factor 후보 3개"
  agents: [research-analyst]
  budget: { llm_calls: 10, time_minutes: 30 }
  output: outputs/research-{date}.md
```

### §5.2 Task 정의 필수 필드 (R03-WS-A2)

| 필드 | 의미 | 의무 |
|---|---|---|
| `id` | 고유 식별자 | 필수 |
| `agent` | 담당 subagent | 필수 |
| `input` | 입력 (file path 또는 inline) | 필수 |
| `output` | 산출 file path | 필수 |
| `verification` | V0-V5 매핑 + schema + rules + judge + hitl | 필수 |
| `on_failure` | retry / backoff / saga / escalate | 필수 |
| `br` | Blast-radius 1-5 | 필수 |
| `idempotency_key` | broker order 시 (R03-SR-A7 deterministic) | broker tasks 필수 |

### §5.3 Exit criteria (R03-WS-A3)

각 task 의 contract.yaml:
- `schema`: JSON Schema (V1)
- `rules`: YAML rule expressions (V2)
- `judge`: LLM rubric + sample rate (V4)
- `hitl`: channels + timeout + fallback (V5)

### §5.4 Orchestrator vs CLAUDE.md 분할 (R03-WS-A4)

- **`CLAUDE.md` (정책)**: 절대 기준, LOCAL 정책, HITL 3대 절대, kill-switch 조건, retry 예산.
- **`workflow.md` (실행)**: 각 phase / task / agent / input / output / verification.
- 분리 이유: 정책 변경은 모든 workflow 에 즉시 반영, 실행 변경은 workflow 단위.

### §5.5 안티 패턴 (R03-WS-A6)

- Declarative pocket 으로 주문 단계 작성 금지 — LLM 직접 결정 점프 위험.
- Procedural template 폭주 금지 — 같은 step 6개 broker 별로 복붙 대신 broker-agnostic 추상화.

---

## §6. 에이전트 오케스트레이션 (4-Layer)

`R03-OC-A7` 4-Layer hybrid.

### §6.1 L1 Daemon Layer

24/7 백그라운드 프로세스.

| 컴포넌트 | 역할 | 기술 | LOCAL |
|---|---|---|---|
| Market open monitor | 9:00 KST / 9:30 ET 트리거 | Windows Task Scheduler / launchd / systemd timer | [LOCAL-OK] |
| Order router daemon | KIS dedup SQLite 쓰기 + broker idempotent 주문 | NSSM / launchd | [LOCAL-OK] |
| Heartbeat / health check | 5분 주기 ping → Telegram bot | python-telegram-bot v21 standalone | [LOCAL-PARTIAL + SaaS-FLAG] |
| Filing fetcher | DART / SEC EDGAR 폴링 | cron + tenacity | [LOCAL-PARTIAL] |
| MCP supervisor | stdio MCP 자식 재기동 | NSSM | [LOCAL-OK] |

**제약**:
- L1 은 FSM control plane 쓰기 금지. KIS dedup 쓰기와 idempotent broker 호출만.
- L1 daemon = workflow.md SOT writer 아님 (Orchestrator 단독).

### §6.2 L2 Orchestrator (Centralized)

`R03-OC-A1` Centralized 4/5 합의 (Swarm 0/5 reject).

- workflow.md 단일 SOT writer (atomic rename).
- Subagent 호출은 `Agent` tool 통해 격리된 context.
- 결과 summary 만 회수 (R02-PI-A2 격리 제약).

### §6.3 L3 Specialist Subagents

`R03-OC-A2` 격리. `.claude/agents/` 카탈로그:

| Subagent | 도메인 | 도구 | LOCAL |
|---|---|---|---|
| `kr-data-fetcher` | DART / KRX / KIS 시세 | Bash + Python | [LOCAL-OK] |
| `us-data-fetcher` | SEC EDGAR / FMP / Finnhub | 동상 | [LOCAL-OK] |
| `thesis-synthesizer` | thesis 합성 | LLM + Read + Grep | [LOCAL-OK] |
| `risk-sizer` | position sizing | Python 계산 | [LOCAL-OK] |
| `kr-order-router` | KIS / 키움 / LS 주문 | MCP wrapper | [LOCAL-OK] |
| `us-order-router` | Alpaca / IBKR 주문 | MCP wrapper | [LOCAL-OK] |
| `journal-committer` | decision log → SOT | atomic file ops | [LOCAL-OK] |
| `reviewer` (부모 DNA) | adversarial review | LLM + Grep + Read | [LOCAL-OK] |
| `fact-checker` (부모 DNA) | claim-by-claim 검증 | LLM + WebSearch | [LOCAL-PARTIAL] |
| `translator` (부모 DNA) | 최종 산출물 영→한 | glossary | [LOCAL-OK] |

**제약**: subagent 간 direct messaging 금지 (`R02-PI-A2`). 결과는 모두 file 또는 summary 로 Orchestrator 회수.

### §6.4 L4 /fork-session 시나리오 분기

`R03-OC-A4` fork 시나리오:

- 3개 동시 호출 신뢰 금지 (`R02-LM-A4` 5-15% 실패율) → 순차 또는 max 2.
- 각 fork 결과 file 회수 → Orchestrator 합산.
- 용례: 4 시나리오 replay (GFC / COVID / 2022 / 2024 JPY) 병렬 백테스트.

### §6.5 금지 패턴

- `mcp__claude_ai_*` connectors 트레이딩 핵심 경로 호출 [LOCAL-BLOCKED + SaaS-FLAG] — `R02-PI-A6`.
- Agent Teams 24/7 backbone [LOCAL-OK 패턴 자체 / 운영 BLOCKED] — EXPERIMENTAL + lead SPOF (`R02-PI-A2`).
- Worker-to-worker direct messaging — 격리 위반.
- Swarm — 4/5 reject (`R02-AT-A3`).

---

## §7. Skills & Hooks 카탈로그 (4-Layer)

`R03-SH-A7`.

### §7.1 L1 — Hooks (~18 mixed)

`.claude/hooks/scripts/` 부모 13개 + 자식 신규:

| Hook 이벤트 | 스크립트 | 역할 |
|---|---|---|
| `SessionStart` | `restore_context.py` (부모 재사용) | RLM 포인터 + 과거 세션 인덱스 |
| `SessionEnd` | `save_context.py` (부모) | `/clear` 시 전체 스냅샷 |
| `PreCompact` | `save_context.py` (부모) | 압축 전 스냅샷 |
| `Stop` | `generate_context_summary.py` (부모) | 증분 스냅샷 + Knowledge Archive |
| `PostToolUse` (9 도구) | `update_work_log.py` (부모) | 작업 로그 |
| `PostToolUse` (Bash\|Read) | `output_secret_filter.py` (확장 +8 broker 패턴) | 시크릿 탐지 |
| `PostToolUse` (Edit\|Write) | `security_sensitive_file_guard.py` (부모) | 보안 민감 파일 |
| `PreToolUse` (Bash) | `block_destructive_commands.py` (확장 +Gemini detect) | 위험 명령 차단 |
| `PreToolUse` (Edit\|Write) | `predictive_debug_guard.py` (부모) | 위험 파일 경고 |
| `Setup --init` | `setup_init.py` (확장 §2.3) | 디스크 / RAM / GPU detect |
| `Setup --maintenance` | `setup_maintenance.py` (부모) | 주기 건강 검진 |
| 신규 `PreToolUse` (Bash) | `block_gemini_cli.py` | Gemini CLI 호출 패턴 차단 (`R04-X-saas-flag` 권장) |
| 신규 `PreToolUse` (Bash) | `block_api_key_envvars.py` | OPENAI_API_KEY / GEMINI_API_KEY / ANTHROPIC_API_KEY detect 시 경고 |
| 신규 `PreToolUse` (Edit\|Write) | `block_cloud_sync_sot.py` | OneDrive / iCloud / Dropbox 경로 내 SOT / secrets.sops.yaml 평문 차단 |
| 신규 `PostToolUse` (Bash) | `kis_dedup_check.py` | KIS dedup SQLite NULL response 감지 → HITL escalation |
| 신규 `PostToolUse` (Bash) | `broker_circuit_breaker.py` | broker error_rate_5m > 30% → circuit OPEN + Telegram |
| 신규 `PreToolUse` (mcp_tool) | `kr_order_router_hitl.py` | KR 주문 직전 HITL 3대 절대 강제 (V5) |
| 신규 `PreToolUse` (mcp_tool) | `us_order_router_hitl.py` | US 주문 직전 HITL 강제 |

**Hook timeout** (R02-PI-A1):
- command / http / mcp_tool default **600s**, prompt 30s, agent 60s.
- UserPromptSubmit = 30s 강제.
- **exit 0 = JSON 파싱, exit 1 = silent ignore (Unix 반대 함정), exit 2 = blocking + stderr 피드백**.

### §7.2 L2 — General Skills (9)

부모 DNA 재사용 + 도메인 일반:

| Skill | 역할 | LOCAL |
|---|---|---|
| `sot-writer` | atomic file rename + journal append | [LOCAL-OK] |
| `journal-committer` | decision log SQLite append + JSONL emit | [LOCAL-OK] |
| `secret-scanner` (부모 확장) | output_secret_filter.py 확장 패턴 | [LOCAL-OK] |
| `position-sizer` | Kelly / fixed-fractional / vol-target | [LOCAL-OK] |
| `regime-classifier` | volatility regime + macro regime | [LOCAL-OK] |
| `kis-dedup-checker` | SQLite WAL 5초 윈도우 |  [LOCAL-OK] |
| `replay-runner` | 4 시나리오 replay | [LOCAL-OK] |
| `multi-judge` | Anthropic + Qwen3 + Llama family 분리 | [LOCAL-PARTIAL + LOCAL-OK] |
| `cost-tracker` | LLM cost + broker fee + data API cost 누적 | [LOCAL-OK] |

### §7.3 L3 — Domain-Specific Skills (~12 우선)

`R03-SH-A1` 24개 후보 중 Balanced 12 우선:

| Skill | 도메인 | `disable-model-invocation` |
|---|---|---|
| `kr-order-router` | KIS / 키움 / LS 주문 | **true** (HITL 강제) |
| `us-order-router` | Alpaca / IBKR 주문 | **true** (HITL 강제) |
| `kr-bracket-simulator` | KIS / 키움 / LS native bracket 미지원 시뮬 | false |
| `kr-fundamentals-fetcher` | DART filings / XBRL parser | false |
| `us-fundamentals-fetcher` | SEC EDGAR filings | false |
| `kr-macro-fetcher` | BOK ECOS / KRX EOD | false |
| `us-macro-fetcher` | FRED / ALFRED / VIX | false |
| `tax-account-locator-kr` | ISA / 연금계좌 분기 (round-05 의존) | false |
| `tax-account-locator-us` | qualified dividend / W-8BEN (round-05 의존) | false |
| `paper-trader` | broker paper API | false |
| `kill-switch-trigger` | PnL / ECE / κ / rejection 트리거 | false |
| `dr-mock-drill-runner` | 분기 1회 RPO/RTO 검증 | false |

### §7.4 L4 — Slash Commands (~14)

`R03-SH-A6`:

| Command | 역할 |
|---|---|
| `/install` | Setup init (부모 재사용 + §2.3 확장) |
| `/maintenance` | 주기 건강 검진 (부모 재사용) |
| `/01-1-research` | 본 PRD 의 사전 조사 시퀀스 (완료) |
| `/02-prd-finalize` | 사용자 자가진단 수집 + default 충돌 점검 |
| `/03-workflow-generate` | workflow.md 생성 (부모 `workflow-generator` skill 호출) |
| `/04-paper-trade-start` | paper trading 시작 |
| `/05-live-promote` | paper → live 승급 게이트 점검 |
| `/06-replay-quarterly` | 4 시나리오 분기 replay |
| `/07-secret-rotate` | 분기 시크릿 rotation |
| `/08-dr-mock-drill` | DR mock drill (RPO 5m / RTO 30m) |
| `/09-kill-switch-test` | kill-switch 모의 발동 |
| `/10-ultrareview` | (부모) multi-agent 클라우드 리뷰 |
| `/11-cost-report` | 일·주·월 LLM + broker fee + data API 비용 |
| `/12-paper-vs-live-divergence` | live-paper divergence 측정 |

### §7.5 Skill 운영 제약 (R02-PI-A5)

- Listing budget **1%**: skill 20+ 시 `paths:` 스코핑 없으면 누락.
- Body **5K tokens/skill**, **25K total cap**.
- `paths:` 스코핑 강제 (예: `kr-order-router` 는 `prompt/orders/kr/**` 만).
- Cache TTL 운영.

---

## §8. 검증 (Verification) — Risk-proportional V0-V5 + BR-1-5

`R03-VQ-A8` Risk-proportional hybrid + `R03-VQ-A1/A2`.

### §8.1 5계층 V0-V5 (`R03-VQ-A1`)

| 계층 | 의미 | 도구 |
|---|---|---|
| V0 | Lint (syntax / 타입) | ruff / mypy / yamllint / jsonschema-cli |
| V1 | Schema (JSON Schema / yaml) | jsonschema / cuelang |
| V2 | Rule (yaml rule expression) | OPA / 자체 evaluator |
| V3 | Smoke (test cases) | pytest fixtures |
| V4 | LLM Judge (family 분리) | Anthropic main + Qwen3 local + Llama 3.1 |
| V5 | HITL (3대 절대) | CC permission + Telegram + Desktop + SMTP |

### §8.2 BR-1 ~ BR-5 (`R03-VQ-A2`)

| BR | 의미 | 예 |
|---|---|---|
| BR-1 | Read-only | data fetch, log read |
| BR-2 | Notify | Telegram message, win11toast |
| BR-3 | Paper trade | broker paper API |
| BR-4 | Small live | < 일일 PnL 한도의 10% 주문 |
| BR-5 | Large live / irreversible | ≥ 10% 또는 손절 변경 / 사이즈 증액 |

### §8.3 Risk-proportional 매핑 (`R03-VQ-A8` Balanced)

| BR | V0 | V1 | V2 | V3 | V4 | V5 (HITL) |
|---|---|---|---|---|---|---|
| BR-5 (large / irreversible) | ✓ | ✓ | ✓ | ✓ | ✓ (multi-judge) | **✓ 의무** |
| BR-4 (small live) | ✓ | ✓ | ✓ | ✓ | ✓ (single judge) | **✓ 의무** |
| BR-3 (paper) | ✓ | ✓ | ✓ | sampling 0.20 | sampling 0.20 | escalation only |
| BR-2 (notify) | ✓ | ✓ | — | — | — | — |
| BR-1 (read) | ✓ | — | — | — | — | — |

**토큰 비용 +30-50%** vs Strict (+150-250%) / Selective (+0-15%).

### §8.4 HITL 3대 절대 (`R02-AT-A8` + `R03-VQ-A5`)

- **신규 주문** — 모든 broker / 모든 자율 단계에서 사용자 명시 승인 의무.
- **손절 변경** — 기존 손절 가격 / 비중 / 조건 변경 시.
- **사이즈 증액** — 기존 포지션 크기 증액 시 (감액은 V4 까지 가능).

채널: 4단계 다중화 (`R04-OI-A8`):
1. Claude Code permission prompt (in-session)
2. Telegram bot inline keyboard (/approve /reject)
3. win11toast actionable button
4. SMTP email (P0 백업)

Atomic resolution: `.workflow/hitl/pending/req-001.json` → 첫 응답자 win, `os.rename` 으로 `approved/` 또는 `rejected/` 이동.

### §8.5 LLM Judge family 분리 (`R03-VQ-A6`)

| 단계 | Judge family | 모델 |
|---|---|---|
| BR-5/4 main 결정 | Anthropic | Claude Opus / Sonnet |
| BR-5/4 multi-judge | Anthropic + Local A + Local B | Claude + Qwen3-32B + Llama 3.1 70B |
| BR-3 sampling 0.20 | 단일 local | Qwen3-32B |
| κ (agreement) < 0.4 | 자동 강등 | `R02-EM-A8` |

### §8.6 Kill-switch + Circuit breaker (`R03-VQ-A5` + `R04-BI-A6`)

**Kill-switch 트리거**:
- 일일 PnL ≤ -2% (사용자 설정 가능).
- ECE > 0.15 (4주 이동평균).
- κ < 0.4 (multi-judge).
- 사용자 3회 연속 거부.

**Broker circuit breaker**:
- `consecutive_failures ≥ 3` OR `error_rate_5m > 30%` → OPEN.
- OPEN 상태에서 주문 시도 시 즉시 reject + Telegram alert.
- 30분 후 자동 HALF-OPEN, 단일 ping 성공 시 CLOSED.

**Data API circuit breaker**:
- SEC EDGAR 10 req/sec 초과 detect → 60초 backoff + alert.
- KRX OTP 세션 만료 → 자동 재인증 + retry.

### §8.7 회귀 — 4 시나리오 replay (`R02-EM-A7` + `R04-DI-A5`)

| 시나리오 | 기간 | 데이터 sourcing |
|---|---|---|
| GFC 2008-09 | 2008-09 ~ 2009-03 | Polygon Starter + FRED + KRX 직접 다운로드 (재구성) |
| COVID 2020-02 | 2020-02 ~ 2020-04 | FMP + FRED + DART filings |
| 2022 bear | 2022-01 ~ 2022-12 | FMP + FRED + DART |
| 2024-08-05 JPY carry | 2024-08-01 ~ 2024-08-10 | FMP + Yahoo USD/KRW + DART |

분기 1회 의무 (`/06-replay-quarterly`). 통과 기준:
- Schema rate ≥ 99%
- Paper-backtest gap ≤ 0.5
- 시나리오 별 max drawdown < 사용자 설정 한도

### §8.8 Drift 자동 escalation

- Schema rate < 99% (1주) → V4 sampling 0.20 → 0.50 자동 증가.
- ECE > 0.10 (4주) → V4 + multi-judge 강제.
- 사용자 거부 3회 → BR 한 단계 강등 (BR-3 → BR-4 검증 강도).

---

## §9. 상태·복구 (State & Recovery) — Hybrid 5.1 + 5.2

`R03-SR-A8` Hybrid control + data plane.

### §9.1 SOT 스키마 (`R03-SR-A1`)

```
.workflow/
├── state.yaml                    ← FSM 현재 상태 (control plane, Orchestrator 단독 쓰기)
├── transitions.yaml              ← 허용된 transition + forbidden transitions
├── outputs/                      ← task output file (data plane)
│   ├── kr-eod-2026-05-19.parquet
│   ├── thesis-kr-2026-05-19.yaml
│   └── orders-kr-2026-05-19.yaml
├── checkpoints/                  ← phase 별 checkpoint (snapshot)
│   ├── research-2026-05-19.json
│   ├── planning-2026-05-19.json
│   └── implementation-2026-05-19.json
├── journal/                      ← decision log JSONL append (감사)
│   └── 2026-05-19.jsonl
├── tick-cache/                   ← 시세 Parquet cache
│   ├── kr/2026-05-19.parquet
│   └── us/2026-05-19.parquet
├── dlq/                          ← Dead-letter queue (실패 task)
│   └── failed-task-{uuid}.yaml
├── hitl/                         ← HITL 요청 채널
│   ├── pending/req-{uuid}.json
│   ├── approved/req-{uuid}.json
│   └── rejected/req-{uuid}.json
└── dedup.sqlite                  ← KIS dedup WAL (broker 호출 idempotency)
```

### §9.2 Control vs Data plane (`R03-SR-A2`)

- **Control plane** (FSM, `state.yaml` + `transitions.yaml`):
  - Orchestrator 단독 쓰기.
  - Forbidden transitions 명시 (예: `PENDING → COMPLETED` 직행 금지, `ORDERED / FILLED` 거쳐야).
  - State: `INIT / RESEARCH / PLANNING / ORDERED / COMPENSATING / HALTED / COMPLETED`.

- **Data plane** (File, `outputs/` + `journal/` + `tick-cache/`):
  - Atomic rename (`R03-SR-A3`).
  - JSONL append (journal).
  - Parquet (tick-cache, 시세).

### §9.3 KIS dedup SQLite (`R03-SR-A7` + `R04-BI-A4`)

**5초 윈도우** + deterministic key:

```python
import hashlib, time, sqlite3

def _dedup_key(workflow_id: str, task_id: str, attempt: int, broker: str) -> str:
    return hashlib.sha256(
        f"{broker}|{workflow_id}|{task_id}|{attempt}".encode()
    ).hexdigest()[:16]

def check_and_insert(conn: sqlite3.Connection, key: str, window_seconds: int = 5) -> bool:
    """Return True if new (call broker), False if duplicate (skip)."""
    now = time.time()
    cur = conn.execute(
        "SELECT created_at FROM dedup WHERE key=? AND created_at > ?",
        (key, now - window_seconds)
    )
    if cur.fetchone():
        return False  # duplicate
    conn.execute("INSERT INTO dedup (key, created_at) VALUES (?, ?)", (key, now))
    conn.commit()
    return True

def call_broker_with_dedup(broker, key, *args, **kwargs):
    if not check_and_insert(conn, key):
        # cached row exists — but response NULL?
        cached_response = get_cached_response(key)
        if cached_response is None:
            raise InFlightUnknown(key)  # → HITL escalation
        return cached_response
    response = broker.place_order(*args, **kwargs)
    save_response(key, response)
    return response
```

**핵심**: KIS dedup row 작성 ↔ broker call 사이 process 죽음 → cached NULL → `InFlightUnknown` raise → HITL escalation. **자동 retry 금지** (Knight Capital 2012 회피).

### §9.4 Saga compensation (`R03-SR-A6`)

`R02-AT-A7` 5패턴 적용:

| Step | Forward action | Compensation |
|---|---|---|
| Place order | broker.place_order() | cancel_pending() |
| Update FSM PENDING → ORDERED | state.yaml atomic rename | rollback to PENDING |
| Update position SQLite | INSERT INTO positions | DELETE |
| Emit journal | append JSONL | mark `compensated: true` |

**한계 (R02-AT-A6 + R02-AR-A5)**: 슬리피지 보장 불가. Compensation = "원상복구 시도", 완전 복구 가정 금지.

### §9.5 Resume from disk (`R03-SR-A5`)

`R02-PI-A7` PreCompact hook + AgenticWorkflow `_context_lib.py` Knowledge Archive 패턴 재사용 (90%).

- SessionStart: `restore_context.py` 가 `.claude/context-snapshots/` 최신 스냅샷 + `state.yaml` 로드.
- PreCompact: 워크플로우 mid-run 상태 dump → 다음 세션 복원 가능.
- 결정 로그는 항상 `journal/` JSONL append-only (재시작 영향 없음).

### §9.6 Per-symbol FSM (round-06 보류)

심볼당 FSM (`idle → watching → entered → exit`) — round-06 ROI 검토 후 도입.

---

## §10. 외부 연동

`R04-{BI,DI,LI,AI,OI}` 통합.

### §10.1 Broker Integration

#### §10.1.1 6 broker 매트릭스 (`R04-BI-A1`)

| Broker | 시장 | 인증 | Idempotency | Brackets | LOCAL |
|---|---|---|---|---|---|
| KIS (한투) | KR + US (해외주식) | OAuth (24h access_token) | **client-side dedup 필수** | **시뮬 의무** | [LOCAL-OK] endpoint |
| 키움 OpenAPI+ | KR | OCX (32-bit COM) | 동상 | 동상 | [LOCAL-OK] Win |
| 키움 REST (2025-2026 신설) | KR | 신규 | round-04b 검증 | round-04b | [LOCAL-OK] |
| LS | KR | REST + IP 고정 (round-04b) | 동상 | 동상 | [LOCAL-OK] |
| Alpaca | US | API key (k/s) | **native client_order_id** | **native bracket** | [LOCAL-OK] |
| IBKR | US + KR (2024-07+) | TWS / Gateway (daily restart) | OCA group | **native bracket** | [LOCAL-OK] localhost |

#### §10.1.2 stdio MCP wrapper default (`R04-BI-A2`)

**P0 (Phase 2 Balanced)**: KIS + Alpaca MCP wrapper.
**Phase 3 (Full)**: + IBKR + 키움 + LS.

stdio MCP wrapper 구조:
```
.claude/mcp-servers/
├── kis-mcp/
│   ├── server.py            # stdio MCP server
│   ├── kis_client.py        # KIS REST wrapper
│   └── manifest.json
├── alpaca-mcp/
└── ...
```

MCP supervisor (`R04-BI-A6`): stdio 재연결 없음 (`R02-PI-A6`) → NSSM / launchd 가 자식 process 재기동.

#### §10.1.3 Idempotency 매트릭스 (`R04-BI-A4`)

| Broker | Native idempotency | 본 시스템 dedup |
|---|---|---|
| Alpaca | `client_order_id` (UUID) | broker native 우선, KIS dedup SQLite 보조 |
| KIS | 없음 | **SQLite WAL 5초 윈도우 의무** |
| 키움 | 없음 | 동상 |
| LS | 없음 | 동상 |
| IBKR | OCA group (부분) | client-side dedup 보조 |

#### §10.1.4 Brackets / OCO / Stop-loss (`R04-BI-A5`)

| Broker | Native bracket | 본 시스템 시뮬 |
|---|---|---|
| Alpaca | ✓ | 불필요 |
| IBKR | ✓ (OCA) | 불필요 |
| KIS | ✗ | **`kr-bracket-simulator` skill 의무** |
| 키움 | ✗ | 동상 |
| LS | ✗ | 동상 |

시뮬 구조:
- Place main order → wait fill.
- Filled → place TP + SL.
- TP fill → cancel SL (또는 반대).
- 둘 다 미체결 + EOD → cancel both + alert.

#### §10.1.5 Token rotation 매트릭스 (`R04-AI-A5` + `R04-BI-A6`)

| Token | TTL | 회전 정책 |
|---|---|---|
| KIS access_token | 24h | 만료 1h 전 자동 refresh, 401 응답 시 즉시 refresh (재시도 3회 5/15/60s) |
| Alpaca k/s | 영구 (manual) | 분기 1회 수동 회전 |
| IBKR session | daily 02:00 ET restart | Auto Restart + IBC + 일요일 01:00 ET 보안토큰 reset (수동 — round-04b 자동화 검토) |
| LS | 익일 07:00 자동 | 자동 |
| OAuth refresh (Codex) | 30d sliding | 자동 |
| Telegram bot token | 영구 | 연 1회 수동 |
| Anthropic Claude Code OAuth | 자동 (host) | 자동 |

#### §10.1.6 HITL broker integration (`R04-BI-A7`)

신규 주문 / 손절 변경 / 사이즈 증액 — 모든 broker 동일 정책. `kr-order-router` + `us-order-router` skill 의 `disable-model-invocation: true` 강제. `kr-order-router-hitl.py` + `us-order-router-hitl.py` PreToolUse hook.

### §10.2 Data Integration

#### §10.2.1 30+ Source 매트릭스 (`R04-DI-A1`)

**Korean sources**:

| Source | 콘텐츠 | Rate | 비용 | LOCAL |
|---|---|---|---|---|
| DART OpenAPI | filings / XBRL | 분당 100 | 무료 (key) | [LOCAL-PARTIAL] |
| KRX 직접 다운로드 | EOD CSV | 세션 OTP ~30min | 무료 | [LOCAL-PARTIAL] |
| KRX Open API | EOD / 종목정보 | 10,000/day per key | 무료 (key) | [LOCAL-PARTIAL] |
| PyKRX (lib) | EOD / 시세 | scrape | 무료 (ToS gray) | [LOCAL-OK] lib |
| BOK ECOS | 거시 (금리·환율·물가) | round-04b | 무료 (key) | [LOCAL-PARTIAL] |
| KIS 시세 | 실시간 + EOD | 20 req/s | 무료 (구독) | [LOCAL-PARTIAL] |
| KIS WS H0STCNI0 | 실시간 tick | round-04b protocol | 무료 | [LOCAL-PARTIAL] |

**US sources**:

| Source | 콘텐츠 | Rate | 비용 | LOCAL |
|---|---|---|---|---|
| SEC EDGAR | filings | **10/sec ban risk** | 무료 (UA) | [LOCAL-PARTIAL] |
| FMP Free / Starter / Premium | financials / quote | 분당 변동 | $0 / $22 / $50/mo | [LOCAL-PARTIAL] |
| Polygon Free / Starter / Developer / Advanced | quote / WS / options | unlimited (Starter+) | $0 / $29 / $79 / $199-399/mo | [LOCAL-PARTIAL] |
| Finnhub Free / Premium | quote / WS | 60/min / unlimited | $0 / $11.99-99.99/mo | [LOCAL-PARTIAL] |
| Alpha Vantage Free / Premium | quote / financials | **25/day Free (2.2 incompatible)** | $0 / $50-150/mo | [LOCAL-PARTIAL] |
| yfinance | quote (unofficial) | **2026-05 rate clamp, ToS gray** | 무료 (fragile) | [LOCAL-PARTIAL + fragility] |
| Tiingo Free / Starter | EOD / 뉴스 | 1000/day Free | $0 / $10-50/mo | [LOCAL-PARTIAL] |
| Stooq CSV | EOD | unofficial | 무료 | [LOCAL-PARTIAL] |

**Cross / Macro**:

| Source | 콘텐츠 | Rate | 비용 | LOCAL |
|---|---|---|---|---|
| FRED / ALFRED | 거시·매크로 | 120 req/min | 무료 (key) | [LOCAL-PARTIAL] |
| USD/KRW BOK | 공식 일중 fix | round-04b | 무료 | [LOCAL-PARTIAL] |
| USD/KRW Yahoo | 일중 / EOD | yfinance fragility | 무료 | [LOCAL-PARTIAL + fragility] |
| Oil / Gold / UST10y / DXY (FRED) | 거시 | 120 req/min | 무료 | [LOCAL-PARTIAL] |
| VIX (FRED EOD / FMP intraday) | 변동성 | — | 무료 / API | [LOCAL-PARTIAL] |

#### §10.2.2 Heavy cache default (`R04-DI-A2`)

**Balanced default**: Parquet + SQLite WAL + filings raw blob.

```
.workflow/tick-cache/
├── kr/
│   ├── eod/2024.parquet, 2025.parquet, 2026.parquet  ← 일자별 partitioned
│   └── intraday/2026-05-19.parquet (선택, EOD 위주이므로 비활성)
└── us/
    ├── eod/...
    └── intraday/...

.workflow/fundamentals.sqlite
.workflow/filings/
├── dart/2024.../
└── sec-edgar/2024.../
```

**초기 bulk job**:
- 80-150GB 디스크 (10년치 KR+US EOD + filings).
- 24-72h wallclock (rate limit 준수, parallel 1-2개).
- 단계: (1) Polygon Starter 또는 FMP Premium 1개월 한시 구독 → bulk EOD download → 구독 해지 + 이후 무료 incremental update.

#### §10.2.3 On-demand whitelist (`R04-DI-A3`)

Live 단계 한정 (Balanced Phase 2):
- KIS 실시간 시세 (포지션 보유 종목만, 1초 polling).
- Finnhub Free WS (US 포지션 종목, free tier 60 req/min).
- 절대 cache 우회 SEC EDGAR 호출 금지 (10/sec ban).

#### §10.2.4 Rate / cost budget (`R04-DI-A4`)

월간 운영 cost (Balanced default):

| 항목 | 비용 |
|---|---|
| DART | $0 |
| KRX | $0 |
| PyKRX | $0 |
| BOK ECOS | $0 |
| KIS | $0 (broker 구독) |
| SEC EDGAR | $0 (UA 의무) |
| FMP Starter (선택) | $22/mo |
| Finnhub Free | $0 |
| Polygon Free / Starter (선택) | $0 / $29/mo |
| FRED / ALFRED | $0 |
| Yahoo / Stooq | $0 (fragility) |
| **합계** | **$0 (full free)** ~ **$22-51/mo (FMP/Polygon 옵션)** |

#### §10.2.5 4 시나리오 replay sourcing (`R04-DI-A5`)

§8.7 참조. 각 시나리오 데이터 sourcing 의무 명시.

#### §10.2.6 yfinance 마이그레이션 (`R04-DI-A1` + round-04b)

2026-05 rate clamp + ToS gray. 마이그레이션 삼각:
- US EOD → Tiingo Free (1000/day) 또는 FMP Starter ($22/mo).
- USD/KRW → BOK ECOS (공식) 또는 FRED (DEXKOUS).
- Stooq CSV → Free fallback.

### §10.3 LLM Integration

#### §10.3.1 LLM 카탈로그 (`R04-LI-A1`)

| LLM | 인증 | LOCAL | 옵션 A 채택 |
|---|---|---|---|
| Anthropic Claude Code (호스트) | OAuth (Max 5/20× 구독) | [LOCAL-PARTIAL + SaaS-FLAG] 불가피 | ✓ main |
| Claude API (Opus / Sonnet / Haiku) | API key (subscription 내부) | [LOCAL-BLOCKED + SaaS-FLAG] | host 가 위임 |
| **OpenAI Codex CLI `codex-plugin-cc`** (2026-03 공식) | ChatGPT 구독 OAuth | [LOCAL-PARTIAL] | ✓ review 보조 |
| OpenAI API key 직접 | API key | [LOCAL-BLOCKED] 사용자 의지 | ✗ |
| **Gemini CLI oauth-personal 우회** | Google OAuth | **[LOCAL-BLOCKED-POLICY]** Google 2026-04 ToS | ✗ |
| Gemini Vertex AI API key | API key | [LOCAL-BLOCKED] 사용자 의지 | ✗ (round-05 검토) |
| Qwen3-32B local (Ollama / vLLM) | local | [LOCAL-OK] | ✓ judge |
| Llama 3.1 70B local (Q4) | local | [LOCAL-OK] | ✓ multi-judge |
| Mixtral 8x22B local | local | [LOCAL-OK] | 보조 |
| vLLM + XGrammar | local | [LOCAL-OK] | structured output |
| llama.cpp + GBNF | local | [LOCAL-OK] | 동상 |
| BGE-M3 / Qwen3-embedding local | local | [LOCAL-OK] | RAG |
| Voyage embedding | API | [LOCAL-BLOCKED] | ✗ |

#### §10.3.2 LLM 역할 매핑 (`R04-LI-A5`)

| 역할 | 모델 | 근거 |
|---|---|---|
| Main thesis synthesis | Anthropic Claude Sonnet | host 호환성 + 한국어 품질 |
| BR-5 / BR-4 main 결정 | Anthropic Claude Opus / Sonnet | family 분리 main |
| BR-5 / BR-4 multi-judge | Anthropic + Qwen3-32B + Llama 3.1 70B | family 분리 의무 (`R03-VQ-A6`) |
| BR-3 sampling 판단 | Qwen3-32B local | family 분리 + 비용 |
| BR-2 / BR-1 검증 | Qwen3-32B 또는 Llama 3.1 8B | 비용 |
| Adversarial review | OpenAI Codex (옵션 A) | `reviewer.md` 부모 DNA + family 분리 |
| Fact-checker | Qwen3-32B + WebSearch | local 우선 |
| Translator (영→한 최종 산출물만) | Anthropic Claude Sonnet | 부모 `translator.md` 패턴 |

#### §10.3.3 Gemini ToS 차단 hook (`R04-LI-A4`)

`.claude/hooks/scripts/block_gemini_cli.py`:

```python
# 차단 패턴 (PreToolUse Bash)
BLOCKED_PATTERNS = [
    r"gemini\s+",          # gemini CLI
    r"gemini-cli\b",
    r"@google/gemini-cli",
    r"~/.config/gemini/",  # OAuth 디렉토리
]
# 매칭 시 exit 2 + stderr "Anchor ②: Gemini CLI oauth-personal 우회는 [LOCAL-BLOCKED-POLICY]. 옵션 C 변경은 round-05 검토 후."
```

#### §10.3.4 API key 환경변수 감시

`.claude/hooks/scripts/block_api_key_envvars.py` (PreToolUse Bash):

```python
BLOCKED_ENVVARS = [
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "ANTHROPIC_API_KEY",   # Claude Code 본체는 OAuth만, API key 환경변수 우회 시 경고
]
# detect 시 exit 2 + stderr "Anchor ② 추가 제약: API key 직접 호출 금지. CLI 우회만 허용."
```

### §10.4 Auth & Secret

#### §10.4.1 8 시크릿 inventory (`R04-AI-A1`)

| Tier | 시크릿 | 저장소 | LOCAL |
|---|---|---|---|
| **T1 정적·고가치** | KIS appkey / secret | secrets.sops.yaml + age + YubiKey | [LOCAL-OK + LOCAL-HARDWARE] |
| T1 | Alpaca k / s | 동상 | 동상 |
| T1 | IBKR username / password | 동상 | 동상 |
| T1 | 키움 OpenAPI 키 | 동상 | 동상 |
| T1 | LS 인증 | 동상 | 동상 |
| T1 | Anthropic Claude Code OAuth | host 자동 (Max 구독) | [LOCAL-PARTIAL] |
| **T2 동적·중가치** | KIS access_token (24h) | OS keyring (Win Credential Manager / macOS Keychain / libsecret) | [LOCAL-OS] |
| T2 | OAuth refresh (Codex, 30d) | OS keyring | [LOCAL-OS] |
| **T3 저가치** | Telegram bot token (연 회전) | OS keyring | [LOCAL-OS] |

#### §10.4.2 Hybrid storage (`R04-AI-A2/A3/A4`)

```yaml
# secrets.sops.yaml (T1 정적·고가치)
kis:
  appkey: ENC[AES256_GCM,...]
  secret: ENC[AES256_GCM,...]
alpaca:
  k: ENC[...]
  s: ENC[...]
ibkr:
  username: ENC[...]
  password: ENC[...]
# 키 매니지먼트
sops:
  age:
    - recipients:
        - age1...key1   # YubiKey #1
        - age1...key2   # YubiKey #2
        - age1...soft   # software fallback (offline USB 별도 보관)
```

**암호문 [LOCAL-OK + remote OK 암호문]**: git/cloud 백업 가능.
**평문 디코딩 결과 [LOCAL-MEMORY-ONLY]**: 디스크 저장 금지. Python 호출 시 메모리 한정.

```python
# 디코딩 패턴 (sops 평문 → 메모리)
import subprocess, yaml
def load_secret(path: str, key: str) -> str:
    """Decode sops in-memory only."""
    result = subprocess.run(
        ["sops", "-d", path],
        capture_output=True, text=True, check=True
    )
    data = yaml.safe_load(result.stdout)
    return data[key]  # 메모리 한정, 디스크 쓰기 금지
```

#### §10.4.3 OS keyring 분기 (`R04-AI-A3`)

| OS | API | Python lib |
|---|---|---|
| Windows | Credential Manager | `keyring` (cross-platform 추상) |
| macOS | Keychain (단, LaunchDaemon ↔ user keychain 분리 — **LaunchAgent 의무**) | `keyring` |
| Linux | libsecret (gnome-keyring / kwallet) | `keyring` |

#### §10.4.4 Token rotation runbook (`R04-AI-A5`)

§10.1.5 참조. `/07-secret-rotate` slash command 분기 자동화.

#### §10.4.5 5분 응급 revoke runbook (`R04-AI-A6`)

| 시간 | 조치 |
|---|---|
| 0-30s | leak detect alert (output_secret_filter / 외부 monitoring) → 사용자 Telegram + win11toast P0 |
| 30s-2min | broker portal 또는 vendor console 에서 revoke (수동) |
| 2-3min | kill-switch 발동 (자동 — 모든 broker 호출 차단) |
| 3-4min | secrets.sops.yaml 또는 OS keyring 새 키 갱신 |
| 4-5min | smoke test (paper trading account 로 ping) |
| 5min~ | 정상 복귀 또는 사용자 결정 |

`/07-secret-rotate --emergency` 자동화.

#### §10.4.6 output_secret_filter.py 확장 (`R04-AI-A7`)

부모 25+ 패턴 → 자식 33+ 패턴 (8 broker 패턴 추가):

```python
NEW_PATTERNS = [
    r"PSc[0-9a-zA-Z]{32,}",      # KIS appkey 패턴
    r"appsecret_[0-9a-f]{60,}",  # KIS secret 패턴
    r"PK[A-Z0-9]{18}",            # Alpaca k 패턴
    r"[a-zA-Z0-9]{40}",           # Alpaca s 패턴 (entropy gate)
    # 키움 OpenAPI / LS / IBKR / OAuth refresh / Telegram bot token / Anthropic OAuth
]
# 2-패스 스캔: (1) 정규식 매치 (2) entropy gate (Shannon entropy > 4.5)
# outgoing Telegram message 사전 적용 의무 (R04-OI-A6)
```

#### §10.4.7 DR RPO 5m / RTO 30m (`R04-AI-A8`)

**RPO 5분**: 분당 SOT snapshot + journal append-only.
**RTO 30분**: 6 단계 × 5분 = 30분.

| 단계 | 시간 | 조치 |
|---|---|---|
| 1 | 0-5m | OS 부팅 + sops 디코드 |
| 2 | 5-10m | YubiKey #2 활성화 (또는 software fallback) |
| 3 | 10-15m | git clone (자식 시스템 코드 — secrets.sops.yaml 암호문 포함) |
| 4 | 15-20m | OS keyring 재구축 (T2/T3 — Codex refresh / Telegram bot token) |
| 5 | 20-25m | smoke test (paper trading account ping) |
| 6 | 25-30m | kill switch 해제 + 정상 복귀 |

**분기 1회 mock drill 의무**: `/08-dr-mock-drill` slash command.

### §10.5 Observability & Notification (Hybrid 5.2 + Prom light)

#### §10.5.1 36 metric inventory (`R04-OI-A1`)

**LLM**:
- Daily cost (Anthropic + Codex + 로컬 LLM HW 상각)
- Cache hit rate (Anthropic 5분 TTL)
- Latency p50/p95/p99
- Token trend
- Hallucination rate (judge κ < 0.4 detect)

**Workflow**:
- Schema pass rate (V1)
- pACS min (1-7d)
- Task duration heatmap
- Retry by reason
- HITL escalation count
- Judge κ (multi-judge agreement)
- Trust level (현재 L0-L3)

**Trading**:
- Daily PnL
- Drawdown (max + current)
- Open positions
- Kill-switch state
- PnL trend 30d
- Broker error rate (5m)
- Circuit breaker state history
- Idempotency dedup hits
- Saga compensation count

**Infra**:
- CPU / Memory / Disk free
- Container memory (if Prom light)
- Clickhouse growth (if Langfuse 한시 활성화)
- Postgres connections

#### §10.5.2 Hybrid stack (`R04-OI-A9`) — Balanced default

```
Branch 5.2 baseline (always-on)
  ├── Python logging → JSONL journal
  ├── sqlite_ingester → metrics.sqlite (daemon)
  ├── win11toast desktop notify
  ├── Telegram bot (standalone, polling)  ← P0/P1 외부 백업
  ├── nightly dashboard.html
  └── send_alert.py (dedup + multi-channel)

+ Selective Branch 5.1 modules (on-demand)
  ├── Prometheus + node-exporter + workflow_exporter.py (LIGHT, ~600MB)
  ├── Grafana dashboard (LIGHT, ~200MB)
  └── Alertmanager → Telegram (또는 Telegram bot 직접)

- Defer until needed:
  ├── Langfuse (paper-live divergence 디버깅 시 한시 활성화)
  ├── Loki (run count >100/week + grep 느릴 때)
  └── ntfy (Telegram 차단 직접 경험 시)
```

**Hybrid footprint**: 메모리 ~1.2GB, 디스크 ~3GB/월, 컨테이너 5개.

#### §10.5.3 HITL 4단계 다중화 (`R04-OI-A8`)

| Priority | 채널 | fault domain | LOCAL | 시나리오 |
|---|---|---|---|---|
| 1차 | **Claude Code permission prompt** | in-session | [LOCAL-OK] | 세션 active |
| 2차 | **Telegram bot** inline keyboard | mobile push (Telegram cloud) | [LOCAL-PARTIAL + SaaS-FLAG] | 외출 / 백그라운드 |
| 3차 | **win11toast actionable** | desktop OS | [LOCAL-OK] | 세션 떨어졌지만 PC 앞 |
| 4차 | SMTP email (P0 백업) | email | [LOCAL-PARTIAL] | 모든 위 fail 시 |
| **금지** | 외부 dead-man receiver (Pushover / Pagerduty) | external cloud | [LOCAL-BLOCKED] | anchor ② |

Atomic resolution: `.workflow/hitl/pending/{uuid}.json` → 첫 응답자 win, `os.rename` 으로 `approved/` 또는 `rejected/`.

#### §10.5.4 Desktop notification (`R04-OI-A7`)

| OS | Library | LOCAL |
|---|---|---|
| Windows | `win11toast` (Win11 active) | [LOCAL-OK] |
| macOS | `osascript` 또는 `pync` | [LOCAL-OK] |
| Linux | `notify-send` (libnotify) | [LOCAL-OK] |

P0 severity = looping alarm (Windows 만). Win11 Focus Assist 활성 시 silently suppressed → Telegram backup 사실상 의무.

#### §10.5.5 Telegram bot standalone (`R04-OI-A6`)

`python-telegram-bot v21` standalone daemon (MCP 우회 — `mcp__claude_ai_*` 비호환):

```python
# .claude/agents/telegram_bot/main.py
from telegram.ext import Application, CommandHandler, CallbackQueryHandler

ALLOWED_USERS = {123456789}  # TELEGRAM_ALLOWED_USERS env

async def hitl_pending(update, context):
    user_id = update.effective_user.id
    if user_id not in ALLOWED_USERS:
        return
    # outgoing message 사전 output_secret_filter 적용
    # ... inline keyboard /approve /reject
```

**제약**:
- `TELEGRAM_ALLOWED_USERS` whitelist 의무.
- 2FA (Telegram 본체).
- Outgoing message 사전 `output_secret_filter.py` 적용 (raw response/prompt 포함 금지).
- 한국 ISP 차단 시 → win11toast + SMTP fallback.

### §10.6 LOCAL 정책 통합

`final-research.md §3.12` + `R04-X-local-execution-matrix §G`:

#### §10.6.1 LOCAL 카테고리 7종 (§3.1.2 Anchor ② 참조)

#### §10.6.2 누적 16 SaaS-FLAG 차단 (`R04-X-saas-flag-inventory`)

| 출처 | 차단 항목 |
|---|---|
| Round-01 (6) | QuantConnect cloud / Bloomberg Terminal / Datadog / LangSmith / Pushover (PARTIAL) / OpenTelemetry SaaS backends |
| Round-02 (9) | `mcp__claude_ai_{Figma, Gmail, Calendar, Notion, Drive}__*` / `mcp__ide__*` (PARTIAL) / `/schedule` cloud routine (PARTIAL) / LangSmith / Datadog |
| Round-03 (0) | (재확인) |
| Round-04 (1 신규) | **Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY]** |

#### §10.6.3 BLOCKED 17건 명시 목록 (`R04-X-local-execution-matrix §F`)

1. Single Claude Code session 24h+
2. Cloud sync 폴더 (OneDrive/iCloud/Dropbox) 내 SOT / 시크릿
3. Agent Teams 24/7 production backbone
4. Worker-to-worker direct messaging
5. LLM seed 기반 결정성 가정
6. `mcp__claude_ai_*` connectors 트레이딩 핵심 경로
7. **Gemini CLI oauth-personal 우회 [LOCAL-BLOCKED-POLICY]** (신규)
8. OpenAI / Gemini / Anthropic API key 직접 호출 (사용자 의지)
9. WebFetch / WebSearch 시세 fetch
10. LLM 직접 표·CSV/JSON raw dump 해석
11. Self-Refine 매매 판단
12. LATS / GoT 트레이딩 적용
13. 자동 live order without HITL
14. Cloud secret manager (AWS / GCP / Azure)
15. 외부 dead-man receiver / Pagerduty
16. LangSmith / Datadog cloud
17. QuantConnect cloud backtest

#### §10.6.4 Hook 차단 매트릭스

`block_destructive_commands.py` (부모 확장) + 신규 hook 5종 (§7.1).

### §10.7 실패 모드 + 복구

#### §10.7.1 Broker failure matrix (`R04-BI-A6`)

| 실패 | detect | 1차 조치 | escalate |
|---|---|---|---|
| HTTP 4xx (auth) | 응답 코드 | token refresh + retry 1회 | failed → HITL |
| HTTP 5xx | 응답 코드 | retry 3회 (5/15/60s) | circuit breaker OPEN |
| Timeout | 30s no response | kill connection + retry | 동상 |
| NULL response + dedup row | `InFlightUnknown` raise | **자동 retry 금지** | 즉시 HITL |
| Daily restart (IBKR) | 02:00 ET (또는 일요일 01:00 ET) | 자동 reconnect (Auto Restart + IBC) | 일요일은 수동 — round-04b |
| Session expire (LS 익일 07:00) | 응답 코드 | 자동 재인증 | retry 1회 |

#### §10.7.2 Data failure matrix (`R04-DI-A4`)

| 실패 | 조치 |
|---|---|
| SEC EDGAR ban (10 req/s 초과) | 60s backoff + alert |
| KRX OTP 만료 (~30min) | 자동 재인증 |
| yfinance rate clamp | Tiingo+Stooq+FMP 삼각 fallback |
| Polygon Starter unlimited 초과 | upgrade alert (예산 외) |
| Finnhub Free 60/min 초과 | 1분 backoff |

#### §10.7.3 LLM failure matrix

| 실패 | 조치 |
|---|---|
| Anthropic API 5xx | retry 3회 (5/15/60s) → Codex (옵션 A) fallback |
| Anthropic rate limit (Max 한도 초과) | sliding window 대기 또는 Codex fallback |
| Codex 미응답 | Qwen3-32B local fallback (BR-3 이하만) |
| Local LLM OOM | swap → Qwen3-8B fallback |

### §10.8 운영 SOP

| 주기 | SOP |
|---|---|
| 일 | KIS access_token 만료 1h 전 자동 refresh / Telegram heartbeat / nightly HTML dashboard |
| 일 (IBKR) | 02:00 ET Auto Restart 확인 |
| 주 | live-paper divergence 측정 (`/12-paper-vs-live-divergence`) |
| 주 (일요일) | IBKR 01:00 ET 보안토큰 수동 (round-04b 자동화 검토) |
| 분기 | 4 시나리오 replay (`/06-replay-quarterly`) |
| 분기 | 시크릿 rotation (`/07-secret-rotate`) |
| 분기 | DR mock drill (`/08-dr-mock-drill`) |
| 분기 | Alpaca k/s 수동 회전 |
| 연 | YubiKey firmware update 점검 |
| 연 | Telegram bot token 수동 회전 |
| 한시 | Langfuse 활성화 (paper-live divergence 디버깅 시) |

---

## §11. 안전 게이트 + HITL + Kill-switch + Circuit breaker

### §11.1 HITL 3대 절대 (`R02-AT-A8` + `R03-VQ-A5`)

- **신규 주문** — V5 의무
- **손절 변경** — V5 의무
- **사이즈 증액** — V5 의무 (감액은 V4 까지 가능)

**L3 자율 단계에서도 양보 불가**.

### §11.2 Kill-switch 트리거 (§8.6 + §4.4)

§4.4 자동 강등 트리거와 별도로 **즉시 정지** 트리거:
- 일일 PnL ≤ -2% (사용자 설정 가능)
- 미실현 손실 ≥ position size 의 5% (단일 종목)
- broker circuit breaker 모든 broker OPEN (다중 broker 동시 장애)
- 사용자 명시 kill (Telegram `/killswitch` 또는 win11toast P0 button)

**조치**:
1. 모든 pending order cancel.
2. 모든 자율 단계 정지 (L3 → L0 즉시).
3. Telegram + win11toast + SMTP P0 alert.
4. 사용자 명시 승인 후 복귀.

### §11.3 Circuit breaker (§8.6 + §10.7.1)

Broker / Data API 별.

### §11.4 Retry 예산 (`R02-AR-A5` + ULW I-3)

- 글로벌 50회/run.
- Task 당 max 3.
- BR-5/4 max 2.
- Bounded Retry Escalation: 동일 실패 3회 → HITL.

### §11.5 ULW Mode (`docs/protocols/ulw-mode.md`)

부모 ULW 3개 규칙 자식 적용:
- I-1 Sisyphus Persistence — 트레이딩 도메인에서는 비활성 (가역성 한계).
- I-2 Mandatory Task Decomposition — research → planning → implementation 의무.
- I-3 Bounded Retry Escalation — 위 §11.4 동일.

---

## §12. 자율성 ramp (L0 ~ L3)

### §12.1 단계 정의

| Level | 의미 | 권한 |
|---|---|---|
| L0 Observe | 시장 관찰, alert 없음 | read-only |
| L1 Suggest | thesis 제안, 사용자 명시 동의 시 paper | paper trading 사용자 click |
| L2 Approve | thesis 제안 + 사용자 batch 승인 (1일 1회) | paper auto, live 사용자 click |
| L3 Execute under HITL | 사용자 미응답 시 timeout cancel | live auto **with HITL 3대 절대** |

L4 Full Auto 는 본 PRD scope 외 (사용자 의지 + round-05 법·규제 의존).

### §12.2 승급 게이트 (§4.5 + §8.7)

### §12.3 자동 강등 (§4.4 + `R02-EM-A8`)

### §12.4 사용자 명시 변경

`/02-prd-finalize` slash command 로 사용자가 max_level_allowed 변경. 변경 시 즉시 적용 + journal 기록.

---

## §13. 토큰·컨텍스트 예산

### §13.1 LLM cost 시나리오 (`R02-LM-A1/A6/A7`)

**Balanced default** (3-tier mix):
- Daily ~$5-10 (Anthropic Claude Code Max 구독 가정).
- Codex 옵션 A 추가 시 burn rate 실측 후 정밀화 (round-05 후속).
- 로컬 LLM HW 1회 ₩3-5M (24GB VRAM) 상각.

**Claude API 단가 (partial verified — F2)**:
- Opus $5 / $25 per MTok (input / output)
- Sonnet $3 / $15
- Haiku $1 / $5
- Cache write 1.25× input, cache read 0.10× (90% 할인, 5분 TTL ephemeral, 1시간 옵션 2.0× write)

### §13.2 Context budget (`R02-PI-A5/A7`)

- Skill body **5K tokens/skill**, **25K total cap**.
- CLAUDE.md 메인 **200 lines 미만**, 정책 `@import`.
- Listing budget **1%** — `paths:` 스코핑 강제.
- Task 당 fresh session, **24h+ 금지**.
- PreCompact hook + Knowledge Archive 의무.

### §13.3 Cache 전략 (`R02-LM-A7`)

- 5분 TTL 만 사용 (1시간 옵션은 2.0× write cost → 회피).
- Cache hit rate 메트릭 추적 (§10.5.1).
- thesis-synthesizer 의 system prompt + base instructions 캐시.

### §13.4 모델 라우팅 (`R02-LM-A6`)

`LiteLLM` self-host 또는 직접 코드 routing:

| 단계 | 모델 | 근거 |
|---|---|---|
| BR-5/4 main | Claude Opus | 품질 |
| BR-5/4 multi-judge | Opus + Qwen3 + Llama | family 분리 |
| BR-3 main | Claude Sonnet | 비용 |
| BR-3 sampling | Qwen3-32B local | 비용 |
| BR-2/1 | Qwen3-32B 또는 Llama 3.1 8B | 비용 |
| Adversarial review (옵션 A) | OpenAI Codex | family 분리 |

---

## §14. 데이터 모델 (SOT 스키마 정의)

### §14.1 `state.yaml` (FSM control plane)

```yaml
workflow_id: kr-us-eod-2026q2
current_phase: implementation
current_task: order-router-kr
current_state: PENDING
allowed_transitions:
  - PENDING -> ORDERED
  - PENDING -> CANCELLED
  - ORDERED -> FILLED
  - ORDERED -> COMPENSATING
  - COMPENSATING -> CANCELLED
forbidden_transitions:
  - PENDING -> FILLED      # 반드시 ORDERED 거쳐야
  - PENDING -> COMPLETED   # 동상
last_transition_at: 2026-05-19T15:30:00+09:00
trust_level: L2
br_current: 5
hitl_pending: req-{uuid}
kill_switch_state: ARMED
```

### §14.2 `transitions.yaml`

```yaml
trading_eod:
  states: [INIT, RESEARCH, PLANNING, ORDERED, COMPENSATING, HALTED, COMPLETED]
  initial: INIT
  transitions:
    - from: INIT
      to: RESEARCH
      requires: [V0, V1]
    - from: RESEARCH
      to: PLANNING
      requires: [V0, V1, V2, V3]
    - from: PLANNING
      to: ORDERED
      requires: [V0, V1, V2, V3, V4, V5]   # HITL 3대 절대
      br: 5
    - from: ORDERED
      to: COMPENSATING
      requires: [V0, V1]
    - from: COMPENSATING
      to: HALTED
      requires: [V5]                        # HITL 의무
    - from: '*'
      to: HALTED
      trigger: kill_switch
```

### §14.3 `journal/{date}.jsonl` (append-only decision log)

```jsonl
{"ts":"2026-05-19T09:00:00+09:00","event":"phase_start","phase":"research","trust_level":"L2"}
{"ts":"2026-05-19T09:15:00+09:00","event":"data_fetch","source":"DART","output":"outputs/dart-2026-05-19.json","schema_pass":true}
{"ts":"2026-05-19T15:00:00+09:00","event":"thesis_generated","thesis_id":"th-{uuid}","judge_consensus":0.85}
{"ts":"2026-05-19T15:30:00+09:00","event":"order_placed","broker":"KIS","client_order_id":"co-{uuid}","dedup_key":"{16chars}","amount":1000000}
{"ts":"2026-05-19T15:30:05+09:00","event":"order_filled","broker":"KIS","fill_price":50000,"slippage":0.001}
```

### §14.4 `dedup.sqlite` (KIS 대 broker idempotency)

```sql
CREATE TABLE dedup (
    key TEXT PRIMARY KEY,           -- sha256(broker|workflow_id|task_id|attempt)[:16]
    created_at REAL NOT NULL,       -- Unix timestamp
    response TEXT,                  -- broker response JSON or NULL
    broker TEXT,
    workflow_id TEXT,
    task_id TEXT,
    attempt INTEGER
);
CREATE INDEX idx_created_at ON dedup(created_at);

PRAGMA journal_mode = WAL;
PRAGMA synchronous = FULL;          -- 트레이딩 SOT, 성능보다 안전
```

### §14.5 `contracts/` (schema + rules + judge + hitl)

```
contracts/
├── kr-eod.schema.json          # V1 schema
├── kr-eod.rules.yaml           # V2 rules
├── thesis.schema.json
├── thesis.rules.yaml
├── thesis.judge.yaml           # V4 judge rubric
├── order.schema.json
├── order.rules.yaml
└── order.hitl.yaml             # V5 HITL config
```

### §14.6 `outputs/` (data plane, Parquet / yaml)

대용량 시세 = Parquet (pyarrow).
구조화 결과 = yaml (사용자 가시성).
filings raw = blob.

---

## §15. 디렉토리 구조

### §15.1 자식 시스템 루트

```
kr-us-stock-ai/                            ← 자식 시스템 루트 (별도 디렉토리)
├── CLAUDE.md                              ← 자식 절대 기준 1/2/3 (부모 패턴 상속)
├── AGENTS.md                              ← 자식 AI 공통 지시서
├── soul.md                                ← DNA 유전 (부모 §0 인용 + 자식 추가)
├── PRD.md                                 ← 본 문서 (이 위치 또는 부모 root)
├── workflow.md                            ← 차후 PRD 확정 후 작성
├── README.md                              ← 사용자 onboarding
│
├── docs/
│   ├── protocols/                         (부모 패턴 재사용)
│   │   ├── autopilot-execution.md
│   │   ├── quality-gates.md
│   │   ├── ulw-mode.md
│   │   ├── context-preservation-detail.md
│   │   └── code-change-protocol.md
│   └── runbooks/                          ← 신규
│       ├── secret-rotation.md
│       ├── dr-mock-drill.md
│       ├── kill-switch-handling.md
│       └── broker-failure-recovery.md
│
├── .claude/
│   ├── settings.json                      ← Hook 설정
│   ├── agents/
│   │   ├── translator.md                  (부모 DNA)
│   │   ├── reviewer.md                    (부모 DNA)
│   │   ├── fact-checker.md                (부모 DNA)
│   │   ├── kr-data-fetcher.md
│   │   ├── us-data-fetcher.md
│   │   ├── thesis-synthesizer.md
│   │   ├── risk-sizer.md
│   │   ├── kr-order-router.md
│   │   ├── us-order-router.md
│   │   └── journal-committer.md
│   ├── commands/
│   │   ├── install.md                     (부모 + §2.3 확장)
│   │   ├── maintenance.md                 (부모)
│   │   ├── 02-prd-finalize.md
│   │   ├── 03-workflow-generate.md
│   │   ├── 04-paper-trade-start.md
│   │   ├── 05-live-promote.md
│   │   ├── 06-replay-quarterly.md
│   │   ├── 07-secret-rotate.md
│   │   ├── 08-dr-mock-drill.md
│   │   ├── 09-kill-switch-test.md
│   │   ├── 11-cost-report.md
│   │   └── 12-paper-vs-live-divergence.md
│   ├── hooks/scripts/                     (§7.1)
│   │   ├── (부모 13개 재사용)
│   │   ├── block_gemini_cli.py            (신규)
│   │   ├── block_api_key_envvars.py
│   │   ├── block_cloud_sync_sot.py
│   │   ├── kis_dedup_check.py
│   │   ├── broker_circuit_breaker.py
│   │   ├── kr_order_router_hitl.py
│   │   ├── us_order_router_hitl.py
│   │   └── _test_*.py                     (테스트)
│   ├── mcp-servers/
│   │   ├── kis-mcp/
│   │   ├── alpaca-mcp/
│   │   ├── kiwoom-mcp/                    (Phase 3)
│   │   ├── ls-mcp/                        (Phase 3)
│   │   └── ibkr-mcp/                      (Phase 3)
│   └── skills/
│       ├── workflow-generator/            (부모)
│       ├── doctoral-writing/              (부모)
│       ├── (L2 general 9개)
│       └── (L3 domain-specific 12개)
│
├── secrets.sops.yaml                      ← T1 암호문 (git 포함 OK 암호문)
├── .sops.yaml                             ← sops 설정 (age recipients)
│
├── prompt/                                ← 부모 prd-research/ 와 별도, 자식 prompt 구조
│   └── (자식 prompt 자료, 차후)
│
├── .workflow/                             ← 런타임 SOT (gitignored)
│   ├── state.yaml
│   ├── transitions.yaml
│   ├── outputs/
│   ├── checkpoints/
│   ├── journal/
│   ├── tick-cache/
│   ├── dlq/
│   ├── hitl/
│   ├── dedup.sqlite
│   └── snapshots/                         (PreCompact + SessionEnd dump)
│
├── contracts/                             (§14.5)
│
├── tests/
│   ├── replay/                            (4 시나리오 데이터 + 기대 결과)
│   ├── property/                          (Hypothesis)
│   └── mutation/                          (mutmut)
│
└── pyproject.toml                         (uv / poetry)
```

### §15.2 부모 시스템과의 경계

- 부모 AgenticWorkflow root 와 별도 디렉토리 권장.
- 부모 hook / agent / skill 일부는 자식이 path import 또는 복사.
- 자식 PRD.md = 현재 위치 (부모 root) 또는 자식 root 로 이동 가능.

---

## §16. LOCAL 정책 (4 layer)

`R04-X-local-execution-matrix §G`:

### §16.1 외부 연동 layer

§10.1-§10.5 + §3.6-§3.10 매트릭스.

### §16.2 모델 layer

§10.3.1 catalog. **옵션 A 채택**: Anthropic + 로컬 + Codex. Gemini 차단.

### §16.3 시크릿 layer

§10.4. Hybrid (sops T1 + keyring T2/T3).

### §16.4 관측 layer

§10.5. Hybrid 5.2 baseline + Prom light. LangSmith / Datadog 차단.

### §16.5 차단 카탈로그 (재정리)

§10.6.3 BLOCKED 17건 + §10.6.2 누적 16 SaaS-FLAG.

### §16.6 검증 의무

- `setup_init.py` 가 BLOCKED 패턴 detect (디스크 / RAM / GPU / OS / API key 환경변수 / Gemini CLI / Cloud sync 경로).
- `block_destructive_commands.py` 부모 확장 + 자식 신규 5 hook.
- `output_secret_filter.py` 부모 25+ → 자식 33+ 패턴.

---

## §17. 회귀·승급 게이트

### §17.1 회귀 (분기 의무, `/06-replay-quarterly`)

§8.7 4 시나리오 replay:

| 통과 기준 | 조건 |
|---|---|
| Schema rate | ≥ 99% |
| Paper-backtest gap | ≤ 0.5 |
| Sharpe (시나리오 별) | > 사용자 설정 baseline |
| Max drawdown (시나리오 별) | < 사용자 설정 한도 |
| Kill-switch 발동 빈도 | 정상 (시나리오 별 예상치 ± 1 표준편차) |

실패 시: Phase 2 → Phase 1 강등 또는 사용자 검토.

### §17.2 승급 게이트

§4.5:
- Phase 1 → 2: paper 90일 + schema rate ≥99% + paper-backtest gap ≤0.5.
- Phase 2 → 3: live-paper divergence ≤25% (8주) + ECE ≤0.10 (4주) + 4 시나리오 replay 통과.

### §17.3 자동 강등

§4.4 + §8.8.

### §17.4 사용자 명시 변경

`/02-prd-finalize` + `/12-paper-vs-live-divergence` 결과 검토 → 사용자 결정.

---

## §18. 점진적 강화 로드맵

§4.3 참조.

### §18.1 Phase 1 (Rapid-Prototype, 1-2주)

목표: 작동하는 paper trading + journal.

| 영역 | 구성 |
|---|---|
| Brokers | KIS REST + paper trading 만 |
| Data | DART + KRX EOD + PyKRX |
| LLM | Anthropic Claude Code only |
| Auth | OS keyring only |
| Obs | File JSONL + win11toast |
| HITL | CC permission only |
| Verification | Selective (BR-4 strict + HITL, 나머지 V0/V1) |
| KIS dedup SQLite | **반드시 도입** |

### §18.2 Phase 2 (Balanced, 4-6주) — 본 PRD default

목표: KR+US EOD + 로컬 LLM family 분리 + sops + Prom light.

| 영역 | 구성 |
|---|---|
| Brokers | KIS + Alpaca MCP wrapper P0 |
| Data | + SEC EDGAR + FMP Starter (옵션) + FRED + Finnhub Free WS + KIS WS |
| LLM | + Qwen3-32B local + Llama 3.1 70B + Codex 옵션 A |
| Auth | sops + age + YubiKey 2부 + OS keyring 분리 |
| Obs | 5.2 baseline + Prom light + Telegram bot + nightly HTML |
| HITL | 4단계 (CC + Telegram + win11toast + SMTP) |
| Verification | Risk-proportional (§8.3) |
| Skills | L2 9개 + L3 12개 우선 |

### §18.3 Phase 3 (Full-Defensive, 8-12주) — 자본 ≥ ₩50M

목표: 5 broker + 풀스택 Obs + audit 5년.

| 영역 | 구성 |
|---|---|
| Brokers | + IBKR + 키움 + LS MCP wrapper |
| Data | + Polygon Advanced + Tiingo Power |
| LLM | + multi-judge 풀세트 |
| Auth | + per-broker IP allowlist + audit log layer |
| Obs | + Langfuse v3 풀스택 (NUC mini-server 별도) + Loki + Alertmanager + ntfy self-host |
| HITL | + 외부 dead-man 회피 + 4단계 + redundancy |
| Verification | Strict (모든 BR) + drift 자동 escalation + 4 시나리오 replay 의무 |
| Audit | 5년 보존 (round-05 법·세 의존) |

---

## §19. 비용 모델

### §19.1 Balanced default 월간 운영 비용

| 항목 | 비용 (KRW 또는 USD) |
|---|---|
| Anthropic Claude Code Max 구독 | 사용자 구독 (Max 5/20×, F1 정량 검증 의무) |
| OpenAI ChatGPT 구독 (옵션 A) | 사용자 구독 (월 $20-200) |
| 로컬 LLM HW (24GB VRAM 1회) | ₩3-5M 상각 (~₩100-200K/월 × 24개월) |
| FMP Starter (선택) | $22/mo (또는 무료 옵션) |
| Polygon Starter (선택) | $29/mo (또는 무료 옵션) |
| Telegram bot | $0 |
| ntfy self-host (선택) | $0 |
| Prometheus + Grafana OSS | $0 |
| sops + age + YubiKey 2개 | YubiKey 2개 ~$50 × 2 = $100 1회 |
| 디스크 SSD 512GB (Heavy cache) | ~₩80K 1회 |
| 전기 (PC 24/7 vs trading-hours) | trading-hours default 가정 |
| **월간 합계 (full free)** | **~₩0** |
| **월간 합계 (FMP + Polygon 옵션)** | **~$51-72/mo** |

### §19.2 Phase 3 (Full-Defensive) 추가 비용

| 항목 | 비용 |
|---|---|
| Polygon Advanced | $199-399/mo |
| Tiingo Power | $50/mo |
| NUC mini-server (obs 별도) | ₩300K-1M 1회 |
| 전기 (NUC 24/7) | ~₩5-10K/월 |
| **월간 합계** | **~$259-459/mo** |

### §19.3 LLM cost 시나리오 (`R02-LM-A6`)

| 시나리오 | 일일 |
|---|---|
| Opus-only | $21.55 |
| 3-tier mix (Opus + Sonnet + Haiku) | $5.50 |
| Local-heavy (BR-5/4 Sonnet + BR-3 Qwen3 + BR-2/1 Llama) | $1.62 |
| Balanced (3-tier + cache 90%) | $2-3 |

### §19.4 검증 필요 (F1 + F2)

- F1 Claude Code Max weekly Opus 한도 (anthropic.com/pricing 공식 page 직접 검증 의무).
- F2 Anthropic API 단가 (동상).

---

## §20. 향후 round 발주 + 미해결

### §20.1 Round-05 (법·세·규제) 10항

`R04-X-axes-introduced §C`:
1. Gemini Vertex AI API key 합법 경로 비용 모델 (사용자 의지 변경 시) — High
2. 자본시장법 audit trail 5년 보존 의무 — High
3. 개인정보 국외이전 (Telegram 자동매매 메타데이터) — Med
4. KR 양도세 + ISA + 연금계좌 분기 자동 적용 — Med
5. US qualified dividend + REIT/BDC + W-8BEN 자동 분류 — Med
6. 자동매매 등록 의무 (개인 vs 법인) — High
7. 변호사 자문 시점 결정 (자본 규모별) — Med
8. OpenAI Codex burn rate 실측 + ChatGPT 구독 한도 운영 — Med
9. Broker IP allowlist + 동적 IP/DDNS 자동화 (KIS 법인) — Low (개인 우선 무관)
10. 다중 PC 동기화 시 시크릿 매니지먼트 — Med

### §20.2 Round-04b (broker / data 보조) 10항

`R04-X-axes-introduced §D`:
KIS WebSocket H0STCNI0 / 키움 REST 정확 사양 / LS REST IP 고정 / IBKR 일요일 01:00 ET 자동화 / IBKR KRX market data fee / Multi-account dedup namespace / BOK ECOS 정확 rate limit / KRX OTP 세션 lifetime / yfinance 대체 마이그레이션 / Polygon vs Finnhub WS 정량.

### §20.3 Round-02b (Claude Code 미해소) 30항

`R02-X-new-research-candidates` + `R04-X-axes-introduced §E`:
apiKeyHelper 보안 / CLAUDE_CODE_REMOTE / Effort level / maxResultSizeChars / batch API / 한국어 금융 fine-tune / MCP local model tool use / speculative decoding / Plugin marketplace SaaS / Claude Code OTel export / codex-plugin-cc Anthropic 차단 가능성 / Console API key usage endpoint / PostToolUseFailure semantics / disableSkillShellExecution 등.

### §20.4 Round-06 (이론 보충) 8항

`R04-X-axes-introduced §F`:
causal inference / multi-armed bandit / adversarial robustness / training cutoff leakage / false negative cost / Langfuse v3→v4 migration / Per-symbol FSM ROI / Guard DSL.

### §20.5 본 PRD 가 명시적으로 다루지 않는 면적

`R04-X-anchor-check §3층위`:

1. 자본시장법 audit trail 보존 (자동주문 5년) — round-05
2. 개인정보 국외이전 — round-05
3. KR 양도세 + W-8BEN + qualified dividend 자동화 — round-05
4. 다중 PC 동기화 환경별 시크릿 매니지먼트 — round-04b
5. NUC/N100 mini-PC obs 서버 비용·전력 ROI — 미정량
6. OpenAI Codex 사용량 ChatGPT 구독 한도 — 실측 미실시
7. broker IP allowlist + 동적 IP/DDNS — 한국 broker 정책 정독 필요
8. 멀티 account (개인 + ISA + 법인) dedup namespace 확장
9. Gemini Vertex AI API key 합법 경로 — 사용자 의지 변경 시
10. 사용자 신뢰 형성 정성적 면 — 별도 PRD
11. 시스템 evolution roadmap (1-3년) — 별도 PRD
12. 하드웨어 evolution (NVIDIA Blackwell / Apple M5) — 별도 PRD

### §20.6 미해결 사실 11건 (`final-research.md §4.3`)

F1 (Max 한도 공식 검증) + F2 (API 단가 공식 검증) — **PRD 진입 직후 검증 의무**.
F3-F10 (broker / data 보조) — round-04b.
F11 (Lean CLI KRX) — round-04b 또는 별도.

---

## 부록 A. 출처 인용 색인

본 PRD 의 모든 결정은 다음 4 라운드 통합 입력에 근거:

| 인용 ID 패턴 | 출처 |
|---|---|
| `R01-{WA,SE,OA,SS}-*` | `prompt/prd-research/round-01/` |
| `R02-{PI,LM,AT,AR,EM}-*` | `prompt/prd-research/round-02/` |
| `R03-{WS,OC,SH,VQ,SR}-*` | `prompt/prd-research/round-03/` |
| `R04-{BI,DI,LI,AI,OI}-*` | `prompt/prd-research/round-04/` |
| `R0X-X-*` crosscut | 각 round `crosscut/` |
| `final-research.md §X` | `prompt/prd-research/final-research.md` |
| 부모 게놈 | `CLAUDE.md`, `soul.md`, `AGENTS.md`, `docs/protocols/*` |

상세 매핑: `prompt/prd-research/_meta/axes-taxonomy.md` 와 `INDEX.md`.

---

## 부록 B. 용어집

| 용어 | 의미 |
|---|---|
| **Anchor ①/②/③** | 절대 기준 — 품질 / LOCAL / 승인 |
| **BR (Blast-radius)** | 1 (read) ~ 5 (large live / irreversible) |
| **V0-V5** | 검증 5계층 — Lint / Schema / Rule / Smoke / LLM Judge / HITL |
| **HITL 3대 절대** | 신규 주문 / 손절 변경 / 사이즈 증액 — L3 양보 불가 |
| **DNA 유전** | 부모 AgenticWorkflow → 자식 시스템 게놈 상속 (`soul.md §0`) |
| **L0-L3** | 자율성 ramp — Observe / Suggest / Approve / Execute under HITL |
| **SOT** | Single Source of Truth (file + FSM hybrid, control + data plane) |
| **FSM** | Finite State Machine — Orchestrator 단독 쓰기 (control plane) |
| **KIS dedup** | SQLite WAL 5초 윈도우 + sha256 deterministic key (broker idempotency) |
| **Pattern H-1** | Procedural backbone + Declarative pocket (workflow.md 스타일) |
| **4-Layer hybrid** | daemon (L1) + orchestrator (L2) + subagents (L3) + /fork (L4) |
| **Risk-proportional** | BR-5/4 strict + BR-3 sampling 0.20 + BR-2/1 light + drift escalation |
| **Knight Capital 회피** | 2012 사고 회피 패턴 — kill-switch + idempotency + circuit breaker |
| **InFlightUnknown** | KIS dedup row 작성 ↔ broker call 사이 process 죽음 → cached NULL → HITL escalation |
| **F1 / F2** | partial verified 사실 — Max 한도 / API 단가 (공식 page 검증 의무) |
| **옵션 A** | Anthropic + 로컬 + Codex add-on, Gemini 차단 |
| **`[LOCAL-BLOCKED-POLICY]`** | round-04 신규 카테고리 — vendor ToS 위반 (Gemini CLI 우회) |
| **4 시나리오 replay** | GFC 2008-09 / COVID 2020-02 / 2022 bear / 2024-08-05 JPY carry |
| **RPO 5분 / RTO 30분** | Recovery Point Objective / Recovery Time Objective |
| **pACS** | 부모 검증 7항 (PA1-PA7) + L0 검증 |
| **ULW (Ultrawork)** | 부모 모드 — Sisyphus / Decomposition / Bounded Retry |
| **SaaS-FLAG** | 누적 16건 차단 카탈로그 (round-01: 6 + round-02: 9 + round-04: 1) |

---

## 부록 C. 사용자 결정 의무 항목 요약

| # | 항목 | 결정 위치 | 미답 시 default |
|---|---|---|---|
| 1 | §2 자가진단 12항 | `/02-prd-finalize` | §2.2 default 사용 + revise 트리거 |
| 2 | 시나리오 선택 (3 중) | `/02-prd-finalize` | Balanced |
| 3 | LLM 정책 (옵션 A 유지 / round-05 검토) | round-05 발주 시 | 옵션 A |
| 4 | Phase 1/2/3 단계 | `/05-live-promote` | Phase 2 시작 (paper 90일 후 검토) |
| 5 | 자율성 max_level (L0-L3) | `/02-prd-finalize` | L1 Suggest |
| 6 | 일일 손실 한도 | `/02-prd-finalize` | -2% PnL |
| 7 | 종목 수 target | `/02-prd-finalize` | <50 |
| 8 | 자본 규모 | `/02-prd-finalize` | ₩10-50M (Balanced) |
| 9 | 보관 기간 (audit log) | round-05 발주 시 | 5년 추정 |
| 10 | F1/F2 검증 일정 | PRD 진입 직후 | 즉시 |
| 11 | round-04b 발주 여부 | 사용자 결정 | 사용자 요청 시 |
| 12 | round-02b 발주 여부 | 사용자 결정 | 동상 |
| 13 | round-06 발주 여부 | 사용자 결정 | 동상 |

---

**End of PRD.md**

> 본 문서는 PRD 본문 v1.0 — 2026-05-19 작성. 사용자 자가진단 + F1/F2 검증 + 시나리오 선택 후 revise 권장.
> 다음 단계: `/02-prd-finalize` (자가진단 수집) → `/03-workflow-generate` (workflow.md 생성).
