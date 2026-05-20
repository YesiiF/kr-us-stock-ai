---
id: R02-EM-A5-trading-performance-metrics
round: 2
teammate: EM
axis_id: A5
axis_name: 트레이딩 성과 메트릭 (Sharpe·Sortino·Calmar / MaxDD·Ulcer / CVaR·EVT / Turnover·Slippage / MAE/MFE / Regime / Bias 제거)
canonical_axis: trading-performance-metrics
kind: digest
created_at: 2026-05-17
source_question: |
  성과 메트릭 다중 (Sharpe Sortino Calmar Omega IR) / Tail risk (CVaR EVT) / Turnover·Slippage (Almgren) /
  MAE/MFE (Sweeney 1996) / Regime별 (Hamilton 1989) / Bias 제거 (Survivorship/Look-ahead/Snooping).
sources:
  - Sharpe J. Business 1966 / Sortino & Price 1994 / Keating & Shadwick 2002
  - Martin & McCann 1989 (Ulcer index) / Suhonen JPM 2017 (backtest overfit)
  - Artzner Math Finance 1999 (Coherent risk) / Rockafellar & Uryasev 2000 (CVaR)
  - Almgren & Chriss J. Risk 2000 / Frazzini Israel Moskowitz AQR 2018
  - Sweeney 1996 (MAE/MFE) / Tomasini & Jaekle 2009
  - Hamilton Econometrica 1989 / Ang & Bekaert JBES 2002
  - Shumway JoF 1997 (CRSP delisting bias) / Brown Goetzmann Ross JoF 1995 (Survival)
linked:
  - R02-EM-full
extracted_from: R02-EM-full
extracts_sections: ["§E 트레이딩 성과 메트릭"]
tradeoffs:
  - "Sharpe 단독 의미 없음 (LTCM Sharpe 4+ → 1998 붕괴)"
  - "Live MDD > backtest MDD by 30-50% (Suhonen 2017)"
choices_count: 7  # 7 영역
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  PIT 데이터 한국 시장 비쌈. CRSP delisting bias 미보정 시 small-cap value alpha 50% inflated (Shumway 1997).
  Bias 제거 = 데이터 파이프라인 hard constraint.
---

# R02-EM-A5: 트레이딩 성과 메트릭

## 7 카테고리

| 카테고리 | 메트릭 | 핵심 |
|---|---|---|
| **Risk-adjusted return** | Sharpe / Sortino / Calmar / Omega / IR | Sharpe 단독 의미 없음 (LTCM Sharpe 4+ → 1998 붕괴) |
| **Drawdown** | MaxDD / Pain Index / Ulcer | live MDD > backtest by 30-50% (Suhonen 2017) |
| **Tail risk** | VaR / CVaR / EVT | 2020.03 COVID drop이 2019 fit EVT 99.9% VaR 초과 |
| **Turnover · Slippage** | Almgren-Chriss, sqrt(volume share) impact | 한국 소형주 underestimation |
| **MAE / MFE** | Sweeney 1996 | Stop/target 진단, granularity 요구 |
| **Regime별 성과** | Hamilton 1989 regime switch, VIX threshold, trend filter | 단일 평균 sharpe 함정 회피 |
| **Bias 제거** | Survivorship (Shumway), Look-ahead, Snooping (PIT) | CRSP 미보정 시 small-cap value alpha 50% inflated |

## 메트릭 수식

- Sharpe = (R-Rf)/σ
- Sortino = (R-Rf)/downside_σ
- Calmar = R_annual/|MaxDD|
- Omega = ∫gains/∫losses above threshold
- IR = (R_p - R_b)/tracking_error
- MDD = max(peak-trough)/peak
- Ulcer = RMS DD
- VaR_α = α-quantile loss, CVaR_α = E[loss|loss > VaR_α]
- Slippage cost = turnover × half-spread + market impact term

## 6-field

**작동 원리**: 위 표 + 수식.

**전제 조건**: 일별/주별 returns, equity curve, trade log, PIT 데이터, regime label, 충분 sample.

**트레이드오프**:
- 5.A: 다중 metric robustness (단일 metric overfit 회피), tail stress test, bias 제거 hard constraint.
- 5.B: 실시간 rolling 90d 모니터, live vs model slippage 추적, regime drift 자동 risk-on/off.

**한계**:
- Sharpe 정규성 가정 (비정규 시 misleading).
- 과거 MDD가 미래 MDD ≤ 보장 X.
- Historical EVT는 unseen regime 부적합.
- Market impact 모델링 어려움 (특히 한국 소형주).
- MAE/MFE 데이터 granularity 요구.
- Regime 정의 자의적, boundary 데이터 부족.
- PIT 데이터 비쌈 (한국 시장).

**반증/실패**:
- LTCM 1998 Sharpe 4+ → 붕괴.
- 일반적으로 live MDD > backtest MDD by 30-50%.
- Almgren-Chriss 모델도 thinly traded stock에서 underestimation.
- 2018Q4 단기 bear에서 momentum strat -20%.
- Shumway 1997: CRSP delisting bias 미보정 시 small-cap value alpha 50% inflated.

**로컬 실행 태그**: [LOCAL-OK] / Bias 제거는 [LOCAL-PARTIAL] (PIT 데이터원 의존).

## PRD 함의

- 평가 = **다중 metric AND**: Sharpe + Sortino + Calmar + MaxDD + CVaR.
- 한국 소형주 slippage Tier 1 +50% conservatism floor.
- Regime 분류 (bull/bear/sideways, low/high vol) → per-regime sharpe.
- Bias 제거 = 데이터 파이프라인 단계 hard constraint, 신규 데이터 추가 시 PIT 검증 자동화.

## Sources

- Sharpe J. Business 1966
- Suhonen et al. JPM 2017
- Shumway JoF 1997 (CRSP delisting bias)
- Almgren & Chriss J. Risk 2000
