---
id: R02-AT-A7-classical-principles
round: 2
teammate: AT
axis_id: A7
axis_name: 자동화 고전 원칙 (Unix·FSM·Bulkhead·Event Sourcing·Hexagonal)
canonical_axis: classical-automation-principles
kind: digest
created_at: 2026-05-17
source_question: |
  Unix philosophy (McIlroy 1978) / FSM (Mealy 1955, Harel 1987) / Bulkhead·Circuit Breaker (Nygard 2007) /
  Event Sourcing (Fowler 2005) · CQRS (Young 2010) / Hexagonal (Cockburn 2005).
sources:
  - https://en.wikipedia.org/wiki/Unix_philosophy
  - https://www.inf.ed.ac.uk/teaching/courses/seoc/2005_2006/resources/statecharts.pdf (Harel)
  - https://pragprog.com/titles/mnee2/release-it-second-edition/ (Nygard 2007)
  - https://martinfowler.com/eaaDev/EventSourcing.html
  - https://alistair.cockburn.us/hexagonal-architecture/
linked:
  - R02-AT-full
  - R02-AT-A6-determinism
  - R02-AR-A5-failure-recovery
extracted_from: R02-AT-full
extracts_sections: ["§G 자동화 설계 고전 원칙"]
tradeoffs:
  - "모든 5 패턴 Claude Code 적용도 5/5 (검증된 인프라 layer)"
choices_count: 5  # Unix / FSM / Bulkhead-CB / Event Sourcing / Hexagonal
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Branch 5.2 (Established) 핵심. 데이터·주문·상태 layer는 이 5 패턴이 절대 우선.
  Modern agentic (5.1)은 분석·합성 layer에 얹는다.
---

# R02-AT-A7: 자동화 고전 원칙

## 5 패턴

| 패턴 | 원저자/연도 | 적용도 | 핵심 |
|---|---|---|---|
| **Unix philosophy** | McIlroy (Bell Labs) 1978; ESR 2003 | **5** | "Do one thing well. Compose via text streams." → JSON 강제 |
| **FSM / Statecharts** | Mealy 1955 / Moore 1956 / Harel 1987 | **5** | 종목 상태 idle→watching→entered→exit FSM |
| **Bulkhead / Circuit Breaker** | Nygard 2007 / Netflix Hystrix 2012 | **5** | LLM/시장/브로커 3축 격리 + 차단 |
| **Event Sourcing / CQRS** | Fowler 2005 / Young 2010 | **5** | 모든 결정·관찰 events, SQLite append-only |
| **Hexagonal / Ports & Adapters** | Cockburn 2005 | **5** | broker port (KIS/Alpaca/IBKR) + LLM port |

## 6-field 요약 (5 패턴 통합)

**작동 원리**:
- Unix: 작은 도구 + 텍스트 stream + composition.
- FSM: 상태 enumerable + 명시적 전이 함수. Statecharts (Harel) = 계층 + 병행 + history.
- Bulkhead: 자원 풀 격리. Circuit breaker: closed → open → half-open → closed 사이클.
- Event Sourcing: 상태 = event stream의 reduce. CQRS: write ≠ read 모델.
- Hexagonal: 도메인 hex 핵심 + 외부 의존 adapter via port interface.

**전제 조건**: 모두 명확한 인터페이스/계약. FSM은 상태 결정성. Event Sourcing은 append-only store + snapshot 정책. Hexagonal은 추상화 가능 도메인.

**트레이드오프**:
- Modern: LLM agent도 동일 원칙 적용 — 작은 skill 다수, 명시적 상태 layer, API/모델/broker plug-and-play.
- Established: 50년 검증. 일관성·예측성 우월.

**한계**:
- Unix: skill 자연어 입출력이면 composition ambiguity → JSON 강제 권장.
- FSM: LLM이 FSM 상태 무시·"창의적" 행동하면 시스템 무너짐. 코드 layer 강제 필수.
- Circuit breaker: LLM API 장애 시 트레이딩 의사결정 중단 → fallback (룰 기반) 필수.
- Event Sourcing: schema 진화 마이그레이션 부담. 작은 시스템에 over-engineering.
- Hexagonal: 추상화 비용, leaky abstraction.

**반증/실패**:
- ReAct agent 종료 상태 미인식·무한 루프 (FSM 결여 시).
- 2024 OpenAI/Anthropic API 장애 → 의존 시스템 마비 (circuit breaker 결여 시).

**로컬 실행 태그**: 모두 [LOCAL-OK]. SQLite append-only로 Event Store 구현 가능.

## PRD 함의

- **트레이딩 시스템의 데이터·주문·상태 layer는 이 5 패턴이 절대 우선**.
- 종목 상태 FSM, 모든 외부 API circuit breaker, SOT는 event sourcing, broker/LLM은 port 추상화.
- Unix 철학: skill 입출력은 JSON schema 강제 (data-quality-checker 패턴).
- "검증된 인프라(5.2) 위에 modern agentic(5.1) 얹는다" — 반대 순서면 시스템 무너짐.

## Sources

- McIlroy 1978; ESR "The Art of Unix Programming" 2003
- Harel 1987 Statecharts
- Nygard "Release It!" 2007
- Fowler "Event Sourcing" 2005 / Young "CQRS" 2010
- Cockburn "Hexagonal Architecture" 2005
