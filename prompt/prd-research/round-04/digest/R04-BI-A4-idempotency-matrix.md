---
id: R04-BI-A4-idempotency-matrix
round: 4
teammate: BI
axis_id: A4
axis_name: Broker Idempotency 매트릭스 + 단일 dedup.sqlite 통합
canonical_axis: broker-idempotency-matrix
kind: digest
extracted_from: R04-BI-full
extracts_sections: ["§Idempotency 매트릭스 (broker × support)", "§2.4 Idempotency dedup integration"]
tradeoffs:
  - "Native idempotency 신뢰 (Alpaca) vs defense in depth client dedup"
  - "5초 윈도우 vs 정당한 분 단위 신규 주문 차단 위험"
choices_count: 0  # 매트릭스
created_at: 2026-05-19
status: final
confidence: high
source_question: "6 broker × native idempotency 지원 매트릭스 + 클라이언트 dedup 통합 패턴."
sources: []
linked: [R04-BI-full, R03-SR-A7-kis-dedup, R02-AR-A5-failure-recovery]
saas_flag: false
notes: |
  R03-SR-A7 의 KIS dedup 패턴을 6 broker 모두에 균질 적용 (defense in depth).
---

# BI A4 — Idempotency Matrix + 통합 dedup

## Broker × Native Idempotency 매트릭스

| Broker | Native | Field | TTL | 클라이언트 dedup |
|---|---|---|---|---|
| KIS | ❌ 없음 | — | — | **필수** (R03-SR-A7) |
| Alpaca | ✅ 있음 | `client_order_id` | 영구 (lookup 가능) | 옵션 (defense in depth 권장) |
| IBKR | ⚠️ 부분 | `Order.orderId` (client side) | session lifetime | **필수** |
| 키움 REST | ❌ 미문서화 | — | — | **필수** (KIS 동등 가정) |
| 키움 OpenAPI+ | ❌ 없음 | RQName (alias 만) | — | **필수** |
| LS REST | ❌ 미문서화 | — | — | **필수** (round-04 추가 확인) |
| Tiger | ✅ 있음 | `client_order_id` (Alpaca 패턴 유사) | — | 권장 |

## 통합 패턴 (단일 dedup.sqlite)

모든 broker 가 **단일 `dedup.sqlite`** (절대 기준 2). `broker` column 으로 namespace.

```python
def _dedup_key(workflow_id, task_id, attempt, broker):
    """Deterministic — same (workflow_id, task_id, attempt, broker) → same key."""
    return hashlib.sha256(
        f"{broker}|{workflow_id}|{task_id}|{attempt}".encode()
    ).hexdigest()[:16]
```

### SQLite schema

```sql
CREATE TABLE order_dedup(
    key TEXT PRIMARY KEY,
    broker TEXT,
    submitted_at REAL,
    response_json TEXT
);
CREATE INDEX idx_broker_submitted ON order_dedup(broker, submitted_at);
PRAGMA journal_mode=WAL;
PRAGMA synchronous=NORMAL;
PRAGMA busy_timeout=5000;
```

### 5초 윈도우 (R02-AR-A5)

| 윈도우 | 효과 |
|---|---|
| 너무 짧음 (1초) | retry 가 새 주문으로 인식 → 중복 위험 |
| **5초 권장** | 일반 retry backoff 흡수, 의도된 새 주문 (분 단위) 안 막음 |
| 너무 길음 (60초) | 정당한 별개 주문 차단 |

### Race condition 회피 패턴

```python
# 1. 영구 dedup row 작성 BEFORE broker call (at-least-once invariant)
conn.execute("INSERT INTO order_dedup VALUES (?, 'kis', ?, NULL)", (key, time.time()))
conn.commit()
# 2. Broker call
response = kis_submit(order, client_order_id=key)
# 3. response_json UPDATE
conn.execute("UPDATE order_dedup SET response_json=? WHERE key=?",
             (json.dumps(response), key))
conn.commit()
```

## NULL response → InFlightUnknown

**위험 시나리오**:
1. dedup row 작성 (response_json=NULL)
2. broker call 직전 process 죽음
3. 다음 resume → 같은 key 재시도
4. dedup row 존재 → cached response = **NULL** 반환
5. 코드가 NULL 을 "빈 성공" 으로 오해 → 누락

**방어**:
```python
if row and row[0] is None:
    raise RuntimeError(f"InFlightUnknown: dedup_key={key} submitted but no response cached. "
                       "Check broker side via UI (eFriend/Alpaca dashboard) before retry.")
elif row:
    return json.loads(row[0])
```

→ NULL = "in-flight, status unknown" → **HITL escalation** (R03-VQ-A5).

## Alpaca defense in depth

Alpaca `client_order_id` native 지원 → 신뢰 가능. 그러나 본 시스템 통합 패턴 일관성 위해 동일 SQLite dedup 적용 권장:
- 같은 (workflow_id, task_id, attempt) → 같은 key → SQLite dedup 차단
- Alpaca 측에서도 422 또는 기존 반환 → double-block

## Knight Capital 2012 회피

45분 만에 $440M 손실 — kill-switch 부재 + idempotency 부재 = 알고리즘 폭주.

본 dedup layer 직접 대책:
1. 같은 attempt 반복 차단 → 의도되지 않은 중복 주문 회피
2. SOT `kill_switch_active` 매 iteration 확인 → 폭주 차단
3. Circuit breaker broker_api (R03-VQ-A5) — error rate 30% 초과 시 block

## Round-04 broker 별 추가 확인 (round-04b)

| Broker | 추가 확인 항목 |
|---|---|
| 키움 REST | 개발자 콘솔 인증 후 idempotency/bracket 정확 사양 |
| LS REST | native idempotency 지원 여부 |
| KIS WebSocket H0STCNI0 | 체결 푸시 protocol (bracket 시뮬 polling 회피용) |
| Multi-account | dedup namespace 확장 (개인+ISA+법인) |

## LOCAL 태그

dedup.sqlite (WAL) = [LOCAL-OK]. 모든 broker 적용.
