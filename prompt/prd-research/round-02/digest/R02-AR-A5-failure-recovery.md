---
id: R02-AR-A5-failure-recovery
round: 2
teammate: AR
axis_id: A5
axis_name: 실패 복구·서킷 브레이커 (tenacity·pybreaker·DLQ·idempotency key·Saga·kill-switch·dead-man)
canonical_axis: failure-recovery
kind: digest
created_at: 2026-05-17
source_question: |
  Retry budget + exp backoff + jitter (tenacity) / Circuit breaker (pybreaker) / DLQ / Idempotency key (Stripe·Alpaca·KIS) /
  Saga / Panic-stop kill-switch / Dead-man switch.
sources:
  - tenacity PyPI (jd)
  - AWS Architecture Blog "Exponential Backoff And Jitter"
  - pybreaker PyPI / resilience4j
  - Stripe Idempotency docs
  - KIS Developer Center
  - Garcia-Molina "Sagas" SIGMOD 1987
  - SEC Knight Capital 2012 (34-70694.pdf)
linked:
  - R02-AR-full
  - R02-AT-A6-determinism  # Idempotency·Saga 이론
  - R01-SS-A5-failure-recovery
extracted_from: R02-AR-full
extracts_sections: ["§E 실패 복구·서킷 브레이커"]
tradeoffs:
  - "Retry idempotent 작업 vs 비멱등 주문 (KIS idempotency key 미지원)"
  - "Dead-man switch 외부 fault domain 필요 → 로컬 anchor 부분 위반"
choices_count: 7  # retry / CB / DLQ / idempotency / Saga / panic-stop / dead-man
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  Knight Capital 2012 45분 $440M 손실 — kill-switch 부재 학습.
  KIS API idempotency key 미지원 → 클라이언트 측 SQLite 5초 윈도우 dedup layer 필수.
  Dead-man switch는 외부 fault domain 필요 → 단순 fallback은 broker bracket order.
---

# R02-AR-A5: 실패 복구·서킷 브레이커

## 7 메커니즘

| 메커니즘 | 도구 | 핵심 |
|---|---|---|
| **Retry + backoff + jitter** | `tenacity` (jd), `backoff` | Full jitter (AWS): `sleep = random(0, base*2^attempt)` + budget |
| **Circuit breaker** | `pybreaker`, resilience4j | closed → open → half-open → closed |
| **Dead-letter queue** | SQLite `dead_letters` table or `dlq/` JSONL | retry 한도 초과 → 인간 검토 |
| **Idempotency key** | Stripe 표준. Alpaca: `Client-Order-Id`. **KIS: 미지원** | 서버 키별 응답 캐시 |
| **Saga compensation** | 단계별 보상 동작 정의 | 분산 트랜잭션 대안 |
| **Panic-stop / kill-switch** | 파일 존재 / Telegram 명령 / 키보드 단축키 | 매 iteration 시작 신호 확인 |
| **Dead-man switch** | 주기 heartbeat + 외부 receiver 보호 동작 | broker bracket order로 대체 (외부 fault domain 없으면) |

## 6-field

**작동 원리**: 위 표 참조.

**전제 조건**: Retry는 멱등 작업 or idempotency key. CB는 메트릭. Saga는 각 단계 보상 정의. kill-switch는 신호 확인 로직이 모든 진입점.

**트레이드오프 (양 branch 동일)**:
- 멱등 작업 (read, 분석): retry 안전.
- 비멱등 (주문): 신중. KIS 미지원 → 클라이언트 측 SQLite 5초 윈도우 dedup.
- Dead-man switch: 외부 receiver = anchor ② 부분 위반. 대안 = broker bracket order pre-place.

**한계**:
- Tenacity retry budget 미설정 → thundering herd.
- CB half-open 시범 호출 실패 시 영구 open 위험.
- DLQ 무한 누적 → retention 정책.
- 시크릿 포함 DLQ 메시지 저장 → 보안 사고.
- 멱등키 timestamp 사용 시 millisecond 충돌 → UUID v4.
- Saga compensating action 자체 실패 시 인간 개입 필요.
- 트레이딩 Saga: "주문 체결 후 보상=반대 주문" → 슬리피지로 완전 복구 불가.
- kill-switch 파일 경로 typo로 신호 못 받음 → unit test 필수.
- Dead-man switch는 daemon 죽으면 정지도 안 됨.

**반증/실패**:
- 2020 AWS DynamoDB outage retry로 thundering herd → recovery 지연.
- 시장 데이터 API 5분간 502 → CB open → 가격 변동 대응 실패.
- Knight Capital 2012 — kill-switch 부재 → 45분 $440M 손실.

**로컬 실행 태그**: 모두 [LOCAL-OK]. Dead-man receiver는 [LOCAL-PARTIAL] (외부 fault domain 필요 시 [LOCAL-BLOCKED]).

## PRD 함의

- **모든 외부 API 호출 = CB 의무화** (LLM·시장·브로커 3축).
- **KIS 등 idempotency 미지원 브로커 = 클라이언트 dedup layer** 필수.
- **kill-switch 이중화**: 가격 충격 임계 자동 정지 + heartbeat 끊김 외부 보호.
- 모든 워크플로우 step에 compensating action 정의 (Saga). 슬리피지로 완전 복구 불가 — 보수적 설계.
- 모든 자동화 루프 매 iteration 시작 시 kill-switch 신호 확인.

## Sources

- tenacity PyPI / AWS Exponential Backoff & Jitter
- pybreaker / resilience4j
- Stripe Idempotency docs, KIS Developer Center
- Knight Capital 2012 (SEC 34-70694)
- Garcia-Molina Sagas SIGMOD 1987
