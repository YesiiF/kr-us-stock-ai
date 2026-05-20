---
id: R04-OI-A3-prometheus-grafana
round: 4
teammate: OI
axis_id: A3
axis_name: Prometheus + Grafana + node-exporter + Alertmanager self-host
canonical_axis: prometheus-grafana-self-host
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§3.2 Prometheus + Grafana + §3.6 Custom Python exporter + §3.7 Alert rules"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "Prometheus + Grafana 5 컨테이너 + workflow_exporter.py + Alertmanager + 야간 mute 함정."
sources: []
linked: [R04-OI-full, R04-OI-A1-metric-inventory]
saas_flag: false
---

# OI A3 — Prometheus + Grafana

## 5 컨테이너 (Branch 5.1 metric)

| 컨테이너 | 역할 |
|---|---|
| prometheus | TSDB 90d retention, 30GB cap, port 9090 |
| grafana-oss | dashboard, port 3001 (Langfuse 3000 충돌 회피) |
| node-exporter | system metrics, port 9100 |
| cadvisor | container metrics, port 8081 |
| alertmanager | alert routing, port 9093 |

총 RAM peak ~2.6GB, 디스크 ~5GB/월.

## docker-compose hardening

- `GF_ANALYTICS_REPORTING_ENABLED=false` (외부 송신 차단)
- `GF_INSTALL_PLUGINS=""` (마켓 차단)
- `GF_USERS_ALLOW_SIGN_UP=false`
- 모든 포트 `127.0.0.1` 바인딩

## scrape_configs 핵심

```yaml
- job_name: workflow-exporter        # 트레이딩 빠른 sampling
  static_configs: [{targets: ["host.docker.internal:9200"]}]
  scrape_interval: 5s
- job_name: broker-exporter
  static_configs: [{targets: ["host.docker.internal:9201"]}]
  scrape_interval: 5s
```

## workflow_exporter.py (Python prometheus_client)

```python
from prometheus_client import start_http_server, Counter, Gauge, Histogram

workflow_phase = Gauge("workflow_phase", "0=research,1=planning,2=implementation")
workflow_task_duration = Histogram("workflow_task_duration_seconds",
    labelnames=["phase","agent"], buckets=(5,15,30,60,120,300,600,1800,3600,float("inf")))
workflow_retry_total = Counter("workflow_retry_total", labelnames=["task_id","reason"])
workflow_pacs_min = Gauge("workflow_pacs_min_fcl", labelnames=["task_id"])
workflow_hitl_escalation = Counter("workflow_hitl_escalation_total", labelnames=["trigger","blast_radius"])
workflow_schema_pass = Gauge("workflow_schema_validation_pass_rate")
trade_daily_pnl_pct = Gauge("trade_daily_pnl_pct")
trade_drawdown_pct = Gauge("trade_drawdown_pct")
trade_kill_switch = Gauge("trade_kill_switch_engaged")

def scrape_sot():
    sot = yaml.safe_load(SOT_PATH.read_text())
    workflow_phase.set(PHASE_MAP.get(sot.get("phase", "research"), -1))
    # ... + journal tail
```

부팅 시 Windows Task Scheduler 자동 시작 (R02-AR-A2).

## Alert rules (Prometheus)

`trade_safety` group:
- `KillSwitchEngaged` (P0, immediate): `trade_kill_switch_engaged == 1`
- `DailyPnLLimit` (P0): `trade_daily_pnl_pct <= -2.0` for 1m
- `DrawdownWarning` (P1): `trade_drawdown_pct > 5.0` for 5m
- `BrokerCircuitOpen` (P0): `increase(broker_circuit_open_total[5m]) > 0`

`workflow_quality` group:
- `SchemaValidationDegraded` (P1): `workflow_schema_validation_pass_rate < 0.95` for 1h
- `HITLEscalationStorm` (P2): `increase(workflow_hitl_escalation_total[1h]) > 5`
- `RetryStorm` (P2): `increase(workflow_retry_total[10m]) > 10`

`infra` group:
- `DiskFreeLow` (P0): `node_filesystem_avail_bytes{mountpoint="/"} / 1e9 < 10` for 5m
- `ClickhouseStorageGrowth` (P2): `rate(node_filesystem_size_bytes[6h]) > 1e8` for 1h
- `MemoryHigh` (P1): `(1 - MemAvailable/MemTotal) > 0.85` for 5m

## Alertmanager → Telegram + ntfy (P0 multichannel)

**야간 mute 함정**: KST 02-07 mute 가 P0 도 막아버림. **P0 분기를 mute 밖으로 빼야 함**:

```yaml
route:
  routes:
    - matchers: [severity="P0"]
      receiver: p0_multichannel
      # mute 없음 — P0 야간 발화
    - matchers: [severity=~"P1|P2"]
      receiver: telegram_only
      mute_time_intervals: [overnight_kst]
```
