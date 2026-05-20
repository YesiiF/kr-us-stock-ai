---
id: R03-SR-A2-3-media-separation
round: 3
teammate: SR
axis_id: A2
axis_name: 3-매체 분리 — file 단일 SOT / SQLite WAL 동시성 / Parquet 시계열
canonical_axis: data-persistence-sot
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§3-매체 분리 (R01-WA-A3 합치)", "§Branch 5.1 LOCAL 매핑"]
tradeoffs:
  - "YAML 사람 가독 (state.yaml) vs SQLite WAL ACID (dedup/journal)"
  - "Parquet 시계열 효율 vs JSON 작성 용이"
choices_count: 3  # file / SQLite / Parquet
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  무거운 데이터는 어떻게 SOT 에서 분리하나. file / SQLite / Parquet 각각 어떤 용도.
sources: []
linked: [R03-SR-full, R03-SR-A1-sot-schema-design, R02-AR-A4-file-locking, R01-WA-A3-sot-persistence]
saas_flag: false
notes: |
  R02-AR-A4: SQLite WAL 가 file lock 문제 자동 해결 (ACID). state.yaml 은
  사람 가독 목적상 YAML 유지, dedup/journal 은 SQLite.
---

# SR A2 — 3-매체 분리

## 분리 원칙

| 매체 | 강점 | 한계 | 사용 |
|---|---|---|---|
| **YAML/JSON file** | 사람 가독, LLM Read 친화, rsync 백업 | 동시성 약함 (filelock advisory) | 의사결정 SOT, 단계 결과 |
| **SQLite WAL** | ACID, 동시 reader 다수 + writer 1, 자동 lock | binary | dedup, journal, task graph |
| **Parquet** | 시계열 효율 (column-oriented), pyarrow 빠른 IO | 사람 read 안됨 | 호가·체결 시계열 |

## state.yaml 의 한계 — heavy data 별도

R02-AR-A4 한계: "큰 파일 매번 rewrite = IO 부하 + lock 경합".

**1초마다 호가 캐싱을 SOT 에 넣음** → 분당 60회 rewrite → fail.

→ **시계열은 Parquet** (`tick-cache/<symbol>-YYYY-MM-DD.parquet`).
→ **주문 dedup 은 SQLite WAL** (`dedup.sqlite`).

## SQLite WAL 권장 용도

| 용도 | 이유 |
|---|---|
| Order dedup (5초 윈도우) | ACID + concurrent reader 다수, R02-AR-A5 KIS idempotency |
| Task graph (Distributed) | claim-based BEGIN IMMEDIATE → race condition 자동 회피 (R02-AR-A4) |
| Journal append-only | WAL append 빠름 |
| Audit log (transition_log replay) | rolling window query 효율 |
| Knowledge index (Knowledge Archive) | 기존 AgenticWorkflow 패턴 그대로 |

```python
# SQLite WAL 활성화 boilerplate
conn = sqlite3.connect("dedup.sqlite")
conn.execute("PRAGMA journal_mode=WAL")
conn.execute("PRAGMA synchronous=NORMAL")  # WAL 와 함께 권장
```

## Parquet 권장 용도

| 용도 | 이유 |
|---|---|
| 1분 봉 OHLCV | column 압축, fast filter |
| Tick data (호가·체결) | high volume, write-once read-many |
| 백테스트 데이터셋 | pyarrow vectorbt 호환 |
| EOD 종가 caching | 단순 + 빠른 query |

```python
import pyarrow as pa, pyarrow.parquet as pq

table = pa.Table.from_pandas(df)
pq.write_table(table, f"tick-cache/{symbol}-{date}.parquet",
               compression="snappy", use_deprecated_int96_timestamps=False)
```

## File / YAML 권장 용도

| 용도 | 이유 |
|---|---|
| state.yaml (단일 SOT) | 사람 가독, LLM Read, schema_version 추적 |
| outputs/*.json (per-task result) | immutable, schema validation 친화 |
| checkpoints/*.yaml | SOT 전체 스냅샷 (rollback 용) |
| transitions.yaml (FSM 정의) | declarative review/audit (R03-SR-A4) |
| handoff-rules.yaml (Distributed SOP) | declarative SOP |

## 매체 간 atomic 보장

```python
def commit_task_result(task_id, result):
    artifact_path = f"outputs/step-{task_id}.json"
    # 1) atomic write artifact (R02-AR-A4)
    atomic_write(artifact_path, json.dumps(result))  # tmp + fsync + os.replace
    sha = sha256_file(artifact_path)
    # 2) SOT update (filelock + atomic write)
    sot_atomic_update(lambda s: _update_task_status(s, task_id, sha, artifact_path))
    # 3) Journal append (append-only, atomic line write)
    with open("journal/events.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"ev": "task.completed", "task_id": task_id, "sha": sha, "ts": now()}) + "\n")
```

순서 중요: artifact → SOT → journal (eventual consistency 회피).

## Cloud sync 폴더 [LOCAL-BLOCKED] 명시

R02-AR-A2 + R02-AR-A4 반증:
- OneDrive / iCloud / Dropbox 폴더 내 SOT = **데이터 손상**:
  - File lock 무시
  - SQLite -wal 미동기화
  - Partial sync → 트랜잭션 손실
- → 본 PRD: 로컬 disk (예: D:/claude/AgenticWorkflow-main/) 강제.
- `setup_init.py` hook 으로 SOT path 가 cloud sync 폴더 안인지 자동 검출 (SR §파킹 8).

## AgenticWorkflow 재사용

| 부모 | 자식 매체 |
|---|---|
| `_context_lib.py:SOT_FILENAMES` | state.yaml 추가 |
| `_context_lib.py:atomic_write` | 모든 매체 그대로 사용 |
| `generate_context_summary.py` | Stop hook → trading phase 변화 기록 |
| Knowledge Archive (`knowledge-index.jsonl`) | cross-session 학습 (실패 패턴) |

## 권장 (PRD §15 입력)

- state.yaml (단일 SOT) + outputs/*.json (immutable) + checkpoints/*.yaml
- journal/*.jsonl (Event Sourcing) + tick-cache/*.parquet
- dedup.sqlite (WAL) + tasks.sqlite (Distributed only)
- 모두 [LOCAL-OK], cloud sync 폴더 BLOCKED
- setup_init 에서 path 자동 검증
