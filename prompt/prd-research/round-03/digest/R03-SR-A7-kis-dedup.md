---
id: R03-SR-A7-kis-dedup
round: 3
teammate: SR
axis_id: A7
axis_name: KIS 주문 dedup layer (SQLite WAL 5초 윈도우 + deterministic key)
canonical_axis: client-side-idempotency-dedup
kind: digest
extracted_from: R03-SR-full
extracts_sections: ["§KIS 주문 dedup layer (R02-AR-A5 핵심)"]
tradeoffs:
  - "5초 윈도우 짧음 (중복 위험) vs 길음 (legit 재시도 차단)"
  - "Deterministic key 재현성 vs broker-side dedup 불일치"
choices_count: 1  # 단일 KIS dedup 패턴
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  KIS API idempotency key 미지원 → 어떻게 클라이언트 측 dedup 구현?
sources: []
linked: [R03-SR-full, R03-SR-A6-saga-compensation, R02-AR-A5-failure-recovery, R02-AT-A6-determinism]
saas_flag: false
notes: |
  R02-AR-A5 / R02-AT-A6 핵심: "KIS API 표준 idempotency 미지원." Knight Capital
  2012 회피의 직접 메커니즘.
---

# SR A7 — KIS 주문 dedup layer

## 문제 (R02-AR-A5)

> **KIS API 는 표준 idempotency key 미지원.**

→ Replay 또는 같은 주문 중복 제출 시 broker 가 둘 다 받음 → 위험.
→ 클라이언트 측 SQLite 5초 윈도우 dedup layer **필수**.

## submit_order_with_dedup 패턴

```python
import sqlite3, hashlib

def submit_order_with_dedup(order: dict) -> dict:
    """
    1) Generate client_order_id from deterministic hash (replay-safe)
    2) Check SQLite dedup table within 5s window
    3) If duplicate → return cached response
    4) Else → submit to KIS + write dedup row before broker call
    """
    # Deterministic key: same (workflow_id, task_id, attempt) → same key
    key = hashlib.sha256(
        f"{order['workflow_id']}|{order['task_id']}|{order['attempt']}".encode()
    ).hexdigest()[:16]

    conn = sqlite3.connect("dedup.sqlite")
    conn.execute("PRAGMA journal_mode=WAL")  # ACID + concurrency
    conn.execute("""
        CREATE TABLE IF NOT EXISTS order_dedup (
            key TEXT PRIMARY KEY,
            submitted_at TEXT,
            response_json TEXT
        )
    """)

    # Check dedup window (5초)
    cur = conn.execute(
        "SELECT response_json FROM order_dedup WHERE key=? AND "
        "julianday('now') - julianday(submitted_at) < (5.0/86400.0)",
        (key,))
    row = cur.fetchone()
    if row:
        return json.loads(row[0])  # already-sent response

    # Write dedup row FIRST (idempotency invariant: at-least-once safe)
    conn.execute("INSERT INTO order_dedup VALUES (?, ?, NULL)",
                 (key, now_iso()))
    conn.commit()

    # Broker call
    response = kis_submit(order, client_order_id=key)
    conn.execute("UPDATE order_dedup SET response_json=? WHERE key=?",
                 (json.dumps(response), key))
    conn.commit()
    return response
```

## Deterministic key 의 중요성

```
key = sha256(workflow_id | task_id | attempt)
```

- 같은 retry attempt → 같은 key → dedup 차단.
- attempt 증가 시 → 다른 key → 별개 주문 (의도).
- Replay (session resume) 시 같은 (workflow_id, task_id, attempt) → 자동 cached response 반환.

## 반증 — NULL response 처리

**위험 시나리오**:
1. dedup row 작성 (`INSERT INTO order_dedup VALUES (key, now, NULL)`).
2. broker call 직전 프로세스 죽음.
3. 다음 resume → 같은 key 재시도.
4. dedup row 존재 → cached response = **NULL** 반환.
5. 코드가 NULL 을 "빈 성공" 으로 오해 → 누락.

**방어**:
```python
if row and row[0] is None:
    # In-flight, status unknown — 인간 검토
    raise InFlightUnknown(f"order key={key} submitted but no response cached. "
                          f"Check broker side via UI.")
elif row:
    return json.loads(row[0])
```

→ NULL = "in-flight, status unknown" → HITL escalation.

## SQLite WAL 설정 (R02-AR-A4)

```python
conn = sqlite3.connect("dedup.sqlite")
conn.execute("PRAGMA journal_mode=WAL")    # WAL 모드
conn.execute("PRAGMA synchronous=NORMAL")  # WAL 와 함께 권장 (FULL 보다 빠름)
conn.execute("PRAGMA busy_timeout=5000")   # 5초 대기
```

WAL = reader 다수 + writer 1 + ACID 보장.

## 5초 윈도우의 의미

| 윈도우 | 효과 |
|---|---|
| 너무 짧음 (1초) | retry 가 새 주문으로 인식 → 중복 위험 |
| **5초** (권장) | 일반 retry backoff 흡수, 의도된 새 주문 (분 단위 간격) 안 막음 |
| 너무 길음 (60초) | 정당한 별개 주문 차단 (분 단위 전략) |

## Other brokers idempotency 지원 매트릭스 (round-04 우선)

| Broker | Native idempotency | 클라이언트 dedup 필요? |
|---|---|---|
| KIS | ❌ 미지원 | **필수** |
| Alpaca | `client_order_id` 지원 | 옵션 (broker 신뢰 시 생략) |
| IBKR | `originalOrderId` (제한적) | 부분 필요 |
| LS 증권 | 미문서화 | round-04 확인 |
| 키움 OpenAPI+ | COM 의존, 미상세 | round-04 확인 |

→ KIS 외에도 모든 broker 에 클라이언트 dedup layer 적용 권장 (defense in depth).

## Knight Capital 2012 회피

45분 만에 $440M 손실 — kill-switch 부재 + idempotency 부재 = 알고리즘 폭주.

본 dedup layer 가 직접 대책:
1. 같은 attempt 반복 차단 → 의도되지 않은 중복 주문 회피.
2. SOT `kill_switch_active` 체크 매 iteration → 폭주 차단.
3. Circuit breaker (R02-AR-A5 broker_api) → broker error rate 30% 초과 시 block.

## 권장 (PRD §9/§11 입력)

- `dedup.sqlite` (WAL) 모든 broker 적용 (KIS 필수, 나머지 defense in depth).
- Deterministic key = sha256(workflow_id | task_id | attempt).
- 5초 윈도우 default, broker 별 조정.
- NULL response 처리: "in-flight unknown" → HITL.
- Kill-switch 매 iteration 의무 (Knight Capital 회피).
- round-04 broker 별 native idempotency 매트릭스 작성.
