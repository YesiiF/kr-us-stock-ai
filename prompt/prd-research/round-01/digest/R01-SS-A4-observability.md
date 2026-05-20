---
id: R01-SS-A4-observability
round: 1
teammate: SS
axis_id: A4
axis_name: 관찰가능성·감사 로그 (decision log 스키마)
canonical_axis: observability
kind: digest
extracted_from: R01-SS-full
extracts_sections: ["§1.4", "§2.4"]
created_at: 2026-05-17
status: final
confidence: medium
source_question: |
  로깅 매체(파일 vs SQLite), 일별/주별 자동 리포트, 사고 사후 추적, decision log 스키마,
  Branch B의 Grafana·Prometheus·OpenTelemetry 활용.
sources: []
linked:
  - R01-SS-full
  - R01-OA-A5-safety-gates
  - R01-WA-A5-hooks-mapping
choices_count: 3  # 로깅 매체
tradeoffs:
  - "파일 단순성 vs SQL 집계 능력"
  - "rationale 의무화 vs 토큰 비용 증가"
  - "자체 구축(A) vs 산업 표준 도구(B)"
saas_flag: false
notes: |
  decision log 스키마가 PRD §11의 표준 후보. trace_id를 hook 단계부터 주입해야
  사고 사후 추적 가능 — OA §4.3과 합치.
---

# 관찰가능성·감사 로그 (SS × A4)

## 로깅 매체 비교

| 매체 | 적합 | 한계 |
|---|---|---|
| **파일 기반 JSONL append-only** | 단순·복구 쉬움·grep 가능 | 집계 쿼리·correlation 분석 어려움 |
| **SQLite + WAL** ★ | 단일 파일·트랜잭션·SQL 집계·인덱스 | 사람이 직접 읽기 어려움 |
| 혼합 | 양쪽 장점 | 책임 경계 설계 필요 |

**본 도메인 권장**: SQLite 강력 권장. 추천 구조:
- `events.db` — 모든 의사결정·트리거·실행·실패
- `prices.db` — 시세 캐시
- `thesis.db` — thesis 상태머신

## 일별/주별 자동 리포트

- Branch A: Claude Code가 cron으로 깨어나 `daily-digest.md`, `weekly-review.md` 생성. `loop`·`schedule` skill 활용.
- Branch B: Grafana → PDF export 또는 Metabase 스케줄 발송. Claude는 narrative만.

## 사고 사후 추적 범위

> "잘못된 주문" 시나리오에서 (1) 어떤 신호가 (2) 어떤 skill의 (3) 어떤 sub-agent를 거쳐 (4) 어떤 결정으로 (5) 어떤 API 호출로 → **trace_id를 hook 단계부터 주입해야 가능**

- Claude Code transcript는 자동 보존되나 **장기 검색·정렬·diff 도구 빈약** → 자체 인덱서 필요 (T9 파킹 로트)

## Decision Log 스키마 (권장)

```yaml
{
  trace_id:    <uuid 또는 일자+순번>
  ts:          <ISO 8601>
  layer:       <strategy | risk | exec>
  actor:       <skill_name 또는 agent_name>
  inputs_hash: <input의 해시 — 재현성 검증>
  output:      <결정 결과>
  rationale:   <자연어 한 문단>
  model:       <opus|sonnet|haiku|none>
  tokens_in:   <int>
  tokens_out:  <int>
  cache_hit:   <bool>
}
```

### Rationale 필드 의무화 정책
- Sonnet+ 단계만 자연어 rationale 기록
- Haiku 단계는 룰 ID로만 (토큰 비용 절감)

## Branch B의 관찰가능성 우위

| 도구 | 역할 |
|---|---|
| **Grafana 대시보드** | 일일 PnL, 토큰 소비, sub-agent 호출 빈도, skill 실패율, thesis 상태 분포 |
| **Prometheus** | counter(주문 수), histogram(의사결정 latency), gauge(포지션 수·익스포저) |
| **OpenTelemetry trace** | skill → sub-agent → Claude API → 브로커 API 전 구간 — 사고 사후 1~2분 내 추적 |
| **워크플로우 엔진 task run 메타** | 자동으로 trace 역할 |

→ **Branch A보다 압도적으로 좋음** (단 자체 구축의 산업 표준 도구 학습 곡선 큼)

## 외부 백업 옵션

- 로컬 SQLite 깨지면 모든 기록 손실 (SS §1.7 위험 #3과 결합)
- **사용자 지정 외부 저장소(개인 클라우드·외장 SSD) 일별 압축 백업**
- SaaS 호스팅 가정 금지 — 사용자 본인 소유 매체만

## PRD 작성 시 결정 포인트

- decision log 스키마를 PRD §5(데이터 모델) + §11(관찰가능성)의 표준으로 채택
- trace_id 의무화 — hook 첫 커밋부터
- Branch B의 Grafana·Prometheus·OTel 도입 시점 (M3 Hardening 이후)
- 자동 백업 매체·빈도·암호화 정책 (R01-X-assumptions-needed #12 사용자 답에 의존)
- Claude transcript 자체 인덱서 필요성 (T9 파킹 로트)
