---
id: R02-EM-A6-paper-to-live
round: 2
teammate: EM
axis_id: A6
axis_name: Paper-to-Live 정합성 (Slippage tier / Latency / Fill prob / A/B 병행 / Attribution / 게이트)
canonical_axis: paper-to-live-validation
kind: digest
created_at: 2026-05-17
source_question: |
  Slippage Tier 1/2/3 (Almgren 2005, Kissell 2013) / Latency 시뮬레이션 (Hasbrouck-Saar 2013) /
  Fill prob (Cont-Kukanov QF 2017) / Paper vs Live A/B 병행 / 일별 PnL Attribution / 게이트 정량화.
  1차 파킹 로트 R7 직접 답.
sources:
  - Almgren et al. "Direct Estimation of Equity Market Impact", Risk 2005
  - Kissell 2013 "The Science of Algorithmic Trading"
  - Hasbrouck & Saar J. Fin. Markets 2013
  - Cont & Kukanov QF 2017 / Avellaneda & Stoikov QF 2008
  - Alpaca / IBKR paper trading docs
  - Grinold & Kahn "Active Portfolio Management" 1999 Ch.17
  - CFA GIPS standards
linked:
  - R02-EM-full
  - R02-EM-A8-user-trust-metrics  # L1→L2, L2→L3 게이트
extracted_from: R02-EM-full
extracts_sections: ["§F Paper-to-Live 정합성 검증"]
tradeoffs:
  - "Slippage Tier 1 fixed bps → live sharpe 1.8→0.4 사례"
  - "한국 소형주 = Tier 2 underestimation → +50% conservatism floor"
choices_count: 6  # 6 영역
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  파킹로트 R7 verified: paper↔live 정량 기준 = |live − paper|/paper ≤ 25% (90일 rolling).
  Paper와 live 차이 평균 -15bps/day (slippage·partial fill, IBKR 사용자 통계).
---

# R02-EM-A6: Paper-to-Live 정합성

## 6 영역

| 영역 | 도구·핵심 | 1인 적합 |
|---|---|---|
| **Slippage 모델 계층** | Tier 1 fixed bps / Tier 2 spread+sqrt(vol share) / Tier 3 L2 book replay | 4 |
| **Latency 시뮬레이션** | 한국 200-500ms, 미국 50-200ms retail | 5 |
| **Fill probability (limit)** | Queue position·spread·volume logistic, Cont-Kukanov QF 2017 | 3 |
| **Paper vs Live A/B 병행** | dual account identical signal, 일별 PnL 차이 분포 | 5 |
| **일별 PnL Attribution** | ΔPnL = signal_alpha + execution_cost + financing + dividend + other | 5 |
| **게이트 정량화** | 4단계 (backtest → paper 90일 → live small → live full) | 5 |

## 6-field

**작동 원리**:
- Tier 1: 5bps fixed. Tier 2: spread × half + sqrt(volume share) impact. Tier 3: L1/L2 order book replay.
- Latency: 신호→주문→체결 round-trip 분포.
- Fill prob: queue position·spread·volume 기반 logistic 또는 queue model.
- A/B 병행: 동일 신호 paper + small live 양쪽 발주, 일별 PnL 차이 분포 검정.
- Attribution: 각 항 분리 회계.
- 게이트: 단계별 정량 임계 + 관측 기간 + 롤백 조건.

**전제 조건**: 데이터 가용성 (Tier 3 L2 book retail 비쌈/비공개). Broker API latency 측정. dual account.

**트레이드오프**:
- 5.A: Tier 2 이상 강제 (pre-prod). Tier 1 +50% conservatism floor (한국 소형주).
- 5.B: Live fill price vs Tier 2 모델 차이 추적. **paper shadow 영구 (모델 drift 탐지)**.

**한계**:
- Tier 3 데이터 retail 비쌈.
- HFT-mimicking strat이 retail latency에서 음의 alpha.
- Fill 100% 가정 backtest → live 70% 체결.
- Paper와 live 차이 평균 -15bps/day (slippage·partial fill, IBKR 통계).
- Attribution "other" 항이 클수록 문제.
- 90일이 단일 regime일 위험 (bull only 통과 후 라이브 즉시 -10%).

**반증/실패**:
- Tier 1 fixed bps로 검증한 mean reversion strat이 실거래에서 **sharpe 1.8 → 0.4**.
- 어트리뷰션 미실시로 alpha 감소 원인 모름 → 잘못된 retrain.
- 2021 momentum이 paper 90일 통과 후 2022.01 -25%.

**로컬 실행 태그**: Tier 1-2 [LOCAL-OK], Tier 3 [LOCAL-PARTIAL]. Latency·A/B·Attribution 모두 [LOCAL-OK].

## PRD 함의 (R7 파킹로트 답변)

- **L1→L2 게이트**: paper 90일 sharpe ≥1.0, MaxDD < X%, Brier ≤0.20, override <10%, **paper-backtest sharpe gap ≤0.5**.
- **L2→L3 게이트**: live 180일 sharpe ≥0.7 (PSR ≥0.9), **|live − paper|/paper ≤25% (90일 rolling)**, signal alpha share ≥50%.
- 한국 소형주 slippage Tier 1 +50% conservatism floor.
- Paper shadow 영구 (라이브 진입 후에도) — 모델 drift 탐지.
- Daily attribution report = 5.B 핵심.

## Sources

- Almgren et al. Risk 2005
- Hasbrouck & Saar J. Fin. Markets 2013
- Cont & Kukanov QF 2017
- Grinold & Kahn 1999
