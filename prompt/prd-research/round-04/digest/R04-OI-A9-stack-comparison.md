---
id: R04-OI-A9-stack-comparison
round: 4
teammate: OI
axis_id: A9
axis_name: Branch 5.1 vs 5.2 비교 + 1인 운영자 default Hybrid 권장
canonical_axis: obs-stack-comparison
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§6 Branch 5.1 vs 5.2 비교", "§6.3 하이브리드 권장안"]
choices_count: 3  # Full / Hybrid / Minimal
created_at: 2026-05-19
status: final
confidence: high
source_question: "Full self-host vs Minimal 비교 + 1인 16-32GB PC 적합 Hybrid default."
sources: []
linked: [R04-OI-full, R04-OI-A2-langfuse-self-host, R04-OI-A3-prometheus-grafana, R04-OI-A5-sqlite-html-dashboard, R04-X-phase234-synthesis]
saas_flag: false
notes: |
  1인 운영자 default = Branch 5.2 baseline + Prometheus light + Telegram bot Hybrid.
---

# OI A9 — Stack Comparison + Hybrid

## 비교 매트릭스

| 차원 | 5.1 Full | **Hybrid (권장)** | 5.2 Minimal |
|---|---|---|---|
| RAM | ~5GB idle / ~14GB peak | ~1.2GB | <100MB |
| 디스크/월 | 10-15GB | ~3GB | 50-100MB |
| CPU | 2-3 core | <1 core | <0.1 core |
| 컨테이너 | 14개 | 5개 (Prom only) | 0 |
| 초기 셋업 | 2-4시간 | 1-2시간 | 30분 |
| 월간 유지 | 1-2일 | 4-8시간 | 거의 0 |
| 장애 면적 | 14 단일점 | 5 단일점 | 2개 (SQLite + log) |
| LLM trace 깊이 | 모든 call | 수동 로깅 | 수동 |
| 시각화 | Grafana drill-down | Grafana 기본 | 정적 PNG nightly |
| 검색 | LogQL + PromQL | PromQL + jq | jq + sqlite-utils |
| Alert routing | Alertmanager dedup/group/inhibit/mute | Telegram bot 직접 | Python dedup |
| 모바일 dashboard | Grafana (사설 IP + reverse proxy) | Grafana mobile | HTML OneDrive 동기화 |
| Postmortem | trace_id 5분 | 30분 | 3-30분 |

## 1인 운영자 시나리오

| 상황 | 권장 |
|---|---|
| **16GB RAM, SSD 256GB, 1인 풀타임** | **Hybrid** (5.2 baseline + Prom light) |
| 32GB+ RAM, SSD 1TB+, 헌신적 운영자 | 5.1 |
| 16GB + 별도 NUC/N100 mini-PC obs 서버 | **5.1 on NUC + 5.2 emit on PC** — 이상적 |
| 검증 단계 (paper trading 6개월 미만) | 5.2 baseline |
| paper-live divergence 디버깅 기간 | **5.1 한시 활성화** |
| 외출 빈번 (모바일 알림 의무) | 둘 다 + **Telegram bot 필수** |

## Hybrid 권장 (1인 운영자 default)

```
Branch 5.2 baseline (always-on)
  ├── Python logging → JSONL journal
  ├── sqlite_ingester → metrics.sqlite (daemon)
  ├── win11toast desktop notify
  ├── Telegram bot (standalone, polling)  ← P0/P1 외부 백업
  ├── nightly dashboard.html
  └── send_alert.py (dedup + multi-channel)

+ Selective Branch 5.1 modules (on-demand)
  ├── Prometheus + node-exporter + workflow_exporter (LIGHT, ~600MB)
  ├── Grafana dashboard (LIGHT, ~200MB)
  └── Alertmanager → Telegram (또는 Telegram bot 직접)

- Defer until needed:
  ├── Langfuse (paper-live divergence 디버깅 시)
  ├── Loki (run count >100/week + grep 느릴 때)
  └── ntfy (Telegram 차단 직접 경험 시)
```

**Hybrid footprint**: 메모리 ~1.2GB, 디스크 ~3GB/월, 컨테이너 5개.

## Dashboard 템플릿 4종 (Full 시나리오)

| Dashboard | Panels |
|---|---|
| **A. Trading Operations** | Daily PnL stat / Drawdown / Open positions / Kill-switch stat / PnL trend 30d / Broker error rate / Circuit state-history / Idempotency dedup hits / Saga compensation |
| **B. Workflow Quality** | Active phase / Schema pass rate / pACS min 7d / Task duration heatmap / Retry by reason / HITL escalation / Judge κ / Trust level |
| **C. LLM Cost & Performance** (Langfuse) | Daily cost / Model breakdown pie / Cache hit / Latency p50/p95/p99 / Token trend / Top expensive tasks / Hallucination rate |
| **D. Infrastructure** | CPU / Memory / Disk free / Container memory / Clickhouse growth / Postgres connections |

## 운영 비용 (Balanced 시나리오)

| 항목 | Hybrid |
|---|---|
| HW (로컬 PC, 16-32GB RAM, 256-512GB SSD) | 이미 보유 |
| Anthropic API (Claude Code 구독) | 사용자 구독 |
| Telegram bot | 무료 |
| 기타 OSS (Prom + Grafana + win11toast 등) | 무료 |
| **월간 추가 비용** | **₩0** |

## 1차 구현 권장

1. **Hybrid 권장안 1차 구현** — 5.2 baseline + Prom light + Telegram bot
2. 1개월 운영 후 retrospective — Langfuse ROI 재평가
3. 검증 단계 진입 시 (paper trading 6개월+) Langfuse 한시 활성화
4. round-05 audit trail 보존 의무 명확화 후 retention 재조정
