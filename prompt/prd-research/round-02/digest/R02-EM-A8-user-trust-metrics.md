---
id: R02-EM-A8-user-trust-metrics
round: 2
teammate: EM
axis_id: A8
axis_name: 사용자 신뢰 메트릭 (L0→L3 게이트 / Brier / 개입률 / Anomaly detection / Calibration drift)
canonical_axis: user-trust-metrics
kind: digest
created_at: 2026-05-17
source_question: |
  L 레벨 승급 게이트 정량화 / Paper 90일 임계 / 사용자 개입 빈도 추이 / Brier·Reliability diagram /
  System behavior anomaly (isolation forest, CUSUM). 1차 파킹 로트 M5 직접 답.
sources:
  - Parasuraman & Riley, "Humans and Automation", Human Factors 1997
  - Lee & See, "Trust in Automation", Human Factors 2004
  - Brier 1950 / Murphy & Winkler 1987 / Gneiting & Raftery JASA 2007
  - Liu et al., "Isolation Forest", ICDM 2008 / Page Biometrika 1954 (CUSUM)
  - SAE J3016 (자율주행 레벨, 개념 차용)
  - Google SRE handbook
linked:
  - R02-EM-full
  - R02-EM-A3-llm-judge  # pACS·calibration
  - R02-EM-A4-trading-stat-foundations  # PSR/DSR
  - R02-EM-A6-paper-to-live  # 게이트 정량화
extracted_from: R02-EM-full
extracts_sections: ["§H 사용자 신뢰 형성 메트릭", "§추가 출력 1 L 게이트 표"]
tradeoffs:
  - "AND 결합 (단일 metric 통과 무효) + 롤백 자동 + 2 regime 최소 + 자유도 N 기록"
choices_count: 5  # L 레벨 / Paper 임계 / 개입률 / Brier / Anomaly
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  파킹로트 M5 verified: 4단계 L0→L3 정량 게이트표.
  핵심: AND 결합 / 롤백 자동 / 2 regime 최소 / 자유도 N 자동 ledger / 임계 위반 시 사람 개입 전 강등.
---

# R02-EM-A8: 사용자 신뢰 메트릭

## L0 → L3 승급 게이트 정량 제안표 (M5 답변)

| 단계 | 조건 (AND) | 관측 기간 | 통과 임계 | 롤백 트리거 |
|---|---|---|---|---|
| **L0 → L1** (수동→반자동) | Schema·pytest·Backtest | ≥4주 | Schema ≥99% (4주 rolling), pytest 100%, **CPCV PSR ≥ 0.95**, **DSR p<0.05**, MaxDD < 한도×0.7 | Schema <95% (1주), 결정성 test 실패 |
| **L1 → L2** (반자동→승인 후 자동) | Paper trading / Calibration / 개입 | 페이퍼 90일 ≥**2 regime** | Paper Sharpe ≥1.0, MaxDD < X%, **Brier ≤0.20**, override <10%, **paper-backtest gap ≤0.5** | ECE >0.15 (4주), DD limit 80% 도달, anomaly >3σ |
| **L2 → L3** (완전 자동) | Live small / Paper vs Live / 안정성 | Live small 5-10% capital ≥180일, ≥**2 regime** | Live Sharpe ≥0.7 (PSR ≥0.9), MAR ≥0.3, **\|live − paper\|/paper ≤25%** (90일 rolling), signal alpha share ≥50% | Live-paper divergence >50% (1개월), MaxDD >Y%, calibration drift >2σ |
| **L3 운영 지속** | Anomaly·신뢰 지표 | 영구 | Brier ≤0.20, Schema ≥99%, 개입 <5%/월, attribution other <20% | 임계 위반 즉시 **자동 L2 강등**, pACS 평균 <0.6 (1주) |

## 5 영역

| 영역 | 도구·핵심 | 1인 적합 |
|---|---|---|
| **L 레벨 승급 기준** | 4단계 정량 게이트 (AND 결합) | 5 |
| **Paper 90일 성과 임계** | PSR ≥0.95 + MaxDD<X% + MAR ≥Y | 5 |
| **개입 빈도 추이** | manual override 횟수, 신뢰 형성의 trend 신호 | 5 |
| **Calibration: Brier / Reliability** | Brier = mean((p-outcome)²), regime drift 조기 신호 | 5 |
| **Anomaly Detection** | Isolation Forest (Liu 2008), CUSUM (Page 1954), EWMA on Hook/token/sub-agent metrics | 5 |

## 6-field

**작동 원리**:
- L 레벨: L0(수동) → L1(반자동) → L2(승인 후 자동) → L3(완전 자동), 각 단계 정량 게이트.
- Brier: 시스템 "70% 확률 상승" 예측 시 실제 70%에 가까운가. 0에 가까울수록 양호.
- Anomaly: Hook 실행 시간, LLM 토큰 분포, sub-agent 호출 빈도 시계열 → isolation forest / EWMA / CUSUM.

**전제 조건**: 메트릭 자동 산출 + 모든 개입 로깅 + 확률 형태 예측 + telemetry.

**트레이드오프**:
- 5.A: 승급 자체가 사전 검증.
- 5.B: trend가 핵심 신뢰 지표. Calibration drift = regime change 조기 신호. **Anomaly = 자동 롤백 trigger**.

**한계**:
- 임계 임의적이면 game화.
- 1년 정한 임계 6개월 만에 regime 바뀌어 무의미.
- 90일 단일 regime 위험 → 2 regime 최소 요구.
- 개입 ↓가 무관심일 수도 (개입 0% + alpha 음수 → 방치).
- Bull market only calibration 좋음.
- False alarm anomaly (모델 버전 변경 후 토큰 변화).

**반증/실패**: 통과 후 라이브 즉시 -10%. 사용자 페이저 fatigue.

**로컬 실행 태그**: 모두 [LOCAL-OK].

## PRD 함의 (M5 파킹로트 답변)

- **AND 결합 / 롤백 자동 / 2 regime 최소 / 자유도 N 자동 ledger** = 4대 원칙.
- 임계 위반 시 사람 개입 전 자동 L 강등.
- pACS 평균 < 0.6 (1주) = L3 자동 강등 조건.
- Anomaly detection이 자동 롤백 trigger.
- 사용자 개입 trend = 신뢰 형성 핵심 지표.

## Sources

- Parasuraman & Riley Human Factors 1997
- Lee & See Human Factors 2004
- Brier 1950
- Liu Isolation Forest ICDM 2008
- Page CUSUM Biometrika 1954
