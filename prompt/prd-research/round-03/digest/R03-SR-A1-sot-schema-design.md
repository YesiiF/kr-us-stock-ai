---
id: R03-SR-A1-sot-schema-design
round: 3
teammate: SR
axis_id: A1
axis_name: SOT 스키마 디자인 (state.yaml + outputs/ + checkpoints/ + journal)
canonical_axis: state-file-schema
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§3-매체 분리", "§state.yaml 예시 / Per-task result / Checkpoint / Journal"]
tradeoffs:
  - "state.yaml 단일 인덱스 (포인터만) vs 무거운 데이터 외부화"
  - "YAML 사람 가독 (디버그) vs SQLite WAL 동시성"
choices_count: 5  # 5 media
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  본 PRD 트레이딩 SOT 어떻게 5 매체로 분리하나. AgenticWorkflow MAX_SNAPSHOT_CHARS=100_000 정신 계승.
sources: []
linked: [R03-SR-full, R03-SR-A2-3-media-separation, R03-SR-A3-file-based-state, R01-WA-A3-sot-persistence, R02-AR-A4-file-locking]
saas_flag: false
notes: |
  본 axis = "SOT 인덱스 / 무거운 데이터 외부 파일 / append-only event / 시계열" 분리 기본.
---

# SR A1 — SOT Schema Design

## 5 매체 분리 (R01-WA-A3 합치)

| 매체 | 용도 | 갱신 빈도 | 형식 |
|---|---|---|---|
| `state.yaml` (단일 SOT) | 의사결정 상태, phase pointer, portfolio summary, risk budget | 단계 전환 (분~시간) | YAML |
| `outputs/step-<N>-<name>.json` | 각 단계 결과 (universe, screened, signals, orders) | 단계 완료 시 1회 | JSON (immutable) |
| `checkpoints/<ts>-<phase>.yaml` | 단계 전환 직후 SOT 전체 스냅샷 (롤백) | 단계 전환 직후 | YAML (inline copy) |
| `journal/orders-YYYY-MM-DD.jsonl` | append-only 주문/체결 이벤트 | 주문/체결마다 | JSONL (Event Sourcing) |
| `tick-cache/<symbol>-YYYY-MM-DD.parquet` | 호가/체결 시계열 (heavy) | 분/초 단위 | Parquet |
| `dedup.sqlite` (WAL) | 클라이언트 측 idempotency dedup (KIS) | 주문마다 | SQLite WAL |

## 원칙 (절대 기준 2 합치)

SOT (`state.yaml`) = **인덱스/포인터만**. 무거운 데이터는 외부 파일로 분리.
- SOT 파일 크기 100KB 미만 (AgenticWorkflow `MAX_SNAPSHOT_CHARS=100_000` 정신 계승).
- LLM 컨텍스트에 SOT 전체 inject 안 함 — 필요한 section 만 로드 (R02-AT-A4).

## state.yaml 예시 (요약)

```yaml
schema_version: "1.0.0"
workflow_id: "daily-2026-05-19-kor-us"
run_id: "01HZ8Q3J5X9W7K4N2M1V8Y6T5R"  # ULID (sortable, monotonic)
created_at: "2026-05-19T08:30:00+09:00"
updated_at: "2026-05-19T09:42:18+09:00"

current_phase: "signal_generated"
phase_history: [...]                  # append-only audit

tasks:
  - id: "T01-universe-kor"
    phase: "universe_loaded"
    market: "KOR"
    status: "succeeded"
    retries: 0
    max_retries: 3
    idempotency_key: "univ:kor:2026-05-19"
    output_ref: "outputs/step-1-universe-kor.json"
    output_sha256: "9a3b...c41f"      # integrity check
  # ... (more tasks)

portfolio:
  cash_krw: 12_450_000
  cash_usd: 8_200.00
  positions: [...]
  risk_budget:
    daily_loss_limit_krw: -500_000
    daily_loss_used_krw: -85_000
    max_position_pct: 0.10
    kill_switch_active: false

control:
  kill_switch_path: ".control/KILL"   # file existence = stop
  pause_until: null
  manual_review_required: false

checkpoint:
  latest: "checkpoints/2026-05-19T09-01-30-screened.yaml"
  rpo_target_minutes: 5               # R02-AR-A8
  rto_target_minutes: 30

auxiliary:
  glossary: "translations/glossary.yaml"
  order_journal: "journal/orders-2026-05-19.jsonl"
  decision_log: "autopilot-logs/decisions-2026-05-19.jsonl"
```

## Per-task result 예시

```json
{
  "schema": "screener-result/v1",
  "task_id": "T03-screener-kor",
  "idempotency_key": "screen:kor:2026-05-19",
  "produced_at": "2026-05-19T09:01:30+09:00",
  "input_ref": "outputs/step-1-universe-kor.json",
  "input_sha256": "9a3b...c41f",
  "tool_versions": {"screener_skill": "vcp-screener@1.4.2", "data_source": "FDR@0.9.97"},
  "criteria": {...},
  "results": [...],
  "row_count": 3,
  "duration_seconds": 1745
}
```

**불변량**: per-task result 파일은 **immutable** (append-only 디렉토리).
같은 idempotency_key 재실행 시 결과 동일 (R02-AT-A6).

## Checkpoint 파일

```yaml
snapshot_of: "state.yaml"
captured_at: "2026-05-19T09:01:30+09:00"
phase_at_capture: "screened"
state_sha256: "5e4d...77a1"
state_size_bytes: 4823
rationale: "phase transition: screened → signal_generated"
inline_state:
  schema_version: "1.0.0"
  # ... (full state.yaml content)
```

## Journal JSONL (Event Sourcing, R02-AT-A7)

```
{"ts":"2026-05-19T13:01:05+09:00","ev":"order.submit","oid":"O-01HZ8...","sym":"005930.KS","side":"BUY","qty":10,"px":71500,"key":"ord:01HZ8...","src":"orchestrator","attempt":1}
{"ts":"2026-05-19T13:01:06+09:00","ev":"order.ack","oid":"O-01HZ8...","broker_id":"KIS-99812","key":"ord:01HZ8..."}
{"ts":"2026-05-19T13:01:14+09:00","ev":"order.fill","oid":"O-01HZ8...","qty":10,"px":71500,"slippage":0.0}
{"ts":"2026-05-19T13:01:14+09:00","ev":"portfolio.update","sym":"005930.KS","delta_qty":+10,"delta_cash_krw":-715000}
```

CQRS read model = `state.yaml.portfolio` (event stream 의 reduce).

## LOCAL 매핑

| 매체 | 도구 | LOCAL |
|---|---|---|
| state.yaml | pyyaml + filelock + os.replace | [LOCAL-OK] |
| outputs/ JSON | json + atomic_write | [LOCAL-OK] |
| checkpoints/ YAML | pyyaml | [LOCAL-OK] |
| journal/ JSONL | append-only | [LOCAL-OK] |
| tick-cache/ Parquet | pyarrow | [LOCAL-OK] |
| dedup.sqlite WAL | sqlite3 (stdlib) | [LOCAL-OK] |
| Cloud sync 폴더 내 SOT | OneDrive/iCloud | **[LOCAL-BLOCKED]** (R02-AR-A2/A4) |
