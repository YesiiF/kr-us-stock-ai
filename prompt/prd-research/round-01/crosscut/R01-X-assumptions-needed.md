---
id: R01-X-assumptions-needed
round: 1
teammate: X
axis_id: X
axis_name: 사용자에게 받아야 할 정보 12항목
canonical_axis: persona
kind: crosscut
inventory_type: user-input-needed
covers_teammates: [WA, SE, OA, SS]
item_count: 12
created_at: 2026-05-17
status: final
confidence: high
source_question: |
  4 teammate 파킹 로트의 합집합 중 "사용자 본인이 답해야 하는 항목" 추출.
  PRD 1장 진입 전 자가진단으로 확보 필요. 미확보 항목은 추측이 PRD 결정에 끼게 됨.
sources: []
linked:
  - R01-X-parking-lot-merged
  - R01-WA-full
  - R01-SE-full
  - R01-OA-full
  - R01-SS-full
saas_flag: false
notes: |
  본 표는 사용자가 직접 답할 항목만 포함. "기술적 사실 확인 필요"는 별도 unverified-facts에.
---

# 사용자에게 받아야 할 정보 12항목 (자가진단)

PRD 1장 진입 전 사용자 본인이 명시 답변할 항목. 미확보 시 추측이 PRD 결정에 침투.

| # | 항목 | 영향 받는 결정 | 출처 보고서 |
|---|---|---|---|
| 1 | **현재 Anthropic 플랜** (Pro / Max 5× / Max 20× / API 직접) | Branch A vs B 선택, 토큰 절약 전략 강도 | SS §1.8 |
| 2 | **OS** (Windows 11 단일? Mac 병행? WSL2 활용?) | 파일 락 라이브러리·OS 키체인·Docker 가용성 | WA §A-P3, OA §0.3, SS §2.8 |
| 3 | **PC 24/7 가용성** (항상 켜져있는지? UPS·예비 회선?) | 미국장 시간대 자동화 범위, 데이트레이드 가능성 | OA §0.3, SS §2.8 |
| 4 | **사용 의도 브로커** (한투 KIS / LS / 키움 / Alpaca / IBKR / 페이퍼 한정) | 브로커 어댑터 구현 우선순위, MCP 자체 구축 범위 | SE §2-B, OA §1.3 |
| 5 | **거래 빈도 의도** (스윙 / 데이트레이드 / 중장기) | Branch A 가능 여부, 실시간성 인프라 필요성 | SS §5, WA §4 |
| 6 | **종목 수 의도** (<50 / 50~100 / 100+) | 컨텍스트 윈도우 관리, lazy loader 필요성, Branch 분기 | SS §1.3, §5 |
| 7 | **자본 규모 대략** (계정 자본 범위) | 자동 주문 자율 단계 임계점, 일일 손실 한도 기준 | OA §4.1 |
| 8 | **자동 주문 자율성 허용 범위** (L0 Observe ~ L4 Full Auto 중 어디까지) | 주문 게이트 설계, 안전 룰 강도, paper 90일 통과 후 정책 | OA §4.1 |
| 9 | **코딩·자동화 능력 자가진단** (페르소나 A 파워 유저 ~ B 일반 사용자 스펙트럼) | UI/마법사 필요성, "개발자 모드" 디폴트, 노출 복잡도 | OA §5.2, §5.4 |
| 10 | **한국 외 시장 진입 의도** (미국만? 홍콩·일본·유럽?) | 다시장 지원 우선순위, 시간대·휴장일 캘린더 범위 | WA §A6, SS §1.8 |
| 11 | **Anthropic 외 LLM 병행 허용** (로컬 Ollama / GPT / Gemini fallback) | SPOF 완화, 모델 라우팅 정책, Claude API 다운 시 백업 경로 | SS §1.7, OA §1.6 N3 |
| 12 | **데이터 보관 기간·세무 증빙 요건** (몇 년? 외부 백업 매체?) | 감사 로그 보관 정책, 백업 빈도, 암호화 요건 | OA §4.3, SS §2.8 |

## 자가진단 작성 형식 제안

다음과 같이 1페이지 문서로 답하면 PRD 작성 입력 자료로 활용 가능:

```yaml
user_profile:
  anthropic_plan: <Pro|Max5|Max20|API|혼합>
  os_primary: <Windows11|macOS|Linux>
  os_secondary: <none|Windows11|macOS|Linux>
  wsl2: <true|false>
  pc_uptime: <24h|trading-hours|business-hours|unknown>
  ups_present: <yes|no>
  backup_internet: <yes|no>

trading:
  brokers_intended:
    kr: [<kis|ls|kiwoom|none>]
    us: [<alpaca|ibkr|fidelity|schwab|none>]
  paper_only_period_days: <0|30|90|...>
  frequency: <swing|day|midterm|longterm|mixed>
  symbol_count_target: <under-50|50-100|over-100>
  capital_range: <under-10M|10-100M|over-100M>  # KRW 기준 또는 USD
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
  fallback_providers: [openai, gemini, ollama]
  local_llm_allowed: <true|false>

retention:
  audit_log_years: <1|3|5|7>
  backup_medium: <external-ssd|personal-cloud|nas|none>
  encryption_required: <yes|no>
```

## 미확보 시 사용되는 default 가정 (PRD 작성 시 표시 필수)

자가진단이 안 채워진 상태로 PRD에 진입할 경우 사용되는 잠정 default. 각 default 사용 시 PRD §1에 명시.

| # | 항목 | 잠정 default | 위험 |
|---|---|---|---|
| 1 | Anthropic 플랜 | Max 20× | 비용 모델 오차 큼 |
| 2 | OS | Windows 11 단일 | Windows 전용 코드 양산 가능 |
| 3 | PC 가용성 | trading-hours만 | 미국장 자동화 제한 |
| 4 | 거래 빈도 | swing | Branch A 가능 가정 — 데이트레이드 시 v1 재작성 |
| 5 | 종목 수 | <50 | 100+ 시 컨텍스트 설계 부족 |
| 6 | 자율성 | L1 Suggest | 사용자가 L3+ 원하면 게이트 재설계 |
| 7 | 페르소나 | A 파워 유저 | B에 가깝다면 시스템 자체 모순 발생 |

## 변경 이력

- 2026-05-17: 초기 작성 (12항목).
