---
id: R02-EM-A4-trading-stat-foundations
round: 2
teammate: EM
axis_id: A4
axis_name: 트레이딩 통계 기초 (IS/OOS · Walk-forward · Purged K-Fold · CPCV · DSR · PSR · SPA)
canonical_axis: trading-stat-foundations
kind: digest
created_at: 2026-05-17
source_question: |
  In-sample vs Out-of-sample / Walk-forward (Pardo 2008) / Purged K-Fold (LdP 2018) / CPCV (LdP 2018) /
  DSR (Bailey & LdP 2014) / PSR / White Reality Check / Hansen SPA.
sources:
  - Bailey & López de Prado, "The Deflated Sharpe Ratio", JPM 2014
  - López de Prado, "Advances in Financial Machine Learning", 2018 (Ch.7, Ch.12)
  - Pardo, "Trading Strategies", Wiley 2008
  - White, "A Reality Check for Data Snooping", Econometrica 2000
  - Hansen, "A Test for Superior Predictive Ability", JBES 2005
  - Sullivan, Timmermann, White, JoF 1999
  - mlfinlab GitHub (Hudson & Thames)
linked:
  - R02-EM-full
  - R02-EM-A8-user-trust-metrics  # L0→L1 게이트 PSR
extracted_from: R02-EM-full
extracts_sections: ["§D 트레이딩 시스템 평가의 통계적 기초"]
tradeoffs:
  - "단일 walk-forward (점추정) vs CPCV (분포, 계산 비용 ↑)"
  - "DSR이 자유도 N 자기보고 의존 — 자동 ledger 필요"
choices_count: 7  # IS/OOS / WF / Purged K-Fold / CPCV / DSR / PSR / SPA
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Harvey & Liu 2015: Finance 발표 strategy의 50-60%가 multiple testing 보정 후 무의미.
  CPCV는 단일 walk-forward 점추정 한계 극복. mlfinlab 패키지 구현.
  DSR을 L0→L1 승급 게이트에 박아넣기 적합 — 적용도 5/5.
---

# R02-EM-A4: 트레이딩 통계 기초

## 7 기법

| 기법 | 핵심 출처 | 1인 적합 | 핵심 |
|---|---|---|---|
| **IS / OOS 분리** | Bailey & LdP JPM 2014 / Pardo 2008 | 5 | 기본 중 기본 |
| **Walk-forward** (anchored vs rolling) | Pardo 2008 Ch.11 | 5 | 표준 sanity, 윈도우 hyperparam = meta-overfitting |
| **Purged K-Fold CV** | LdP AFML 2018 Ch.7 | 4 | label overlap leakage 방지, purge + embargo |
| **CPCV** | LdP AFML 2018 §12 | 3 (셋업↑) | N group 중 k조합 → 다중 path Sharpe 분포 |
| **DSR** | Bailey & LdP JPM 2014 | **5** | N 시도수 + skewness/kurtosis 보정. **L0→L1 게이트** |
| **PSR** | Bailey & LdP J. Risk 2012 / Lo FAJ 2002 | 5 | 관측 Sharpe > ref Sharpe 확률 |
| **White RC / Hansen SPA** | White Econometrica 2000 / Hansen JBES 2005 | 3 | Bootstrap multiple testing 보정 |

## 6-field

**작동 원리**:
- IS/OOS: train/test 분리.
- Walk-forward: 슬라이딩 윈도우 train→test 반복. anchored (확장) vs rolling (고정).
- Purged K-Fold: train fold 인접 데이터 purge + embargo (label overlap leakage 방지).
- CPCV: N개 group 중 k조합 → 다중 path → Sharpe distribution.
- DSR: PSR을 N에 대해 보정. skewness/kurtosis 반영. "운으로 통과할 확률".
- PSR: 관측 Sharpe > reference (예: 0) 확률 산출. Non-normality 보정.
- White RC / Hansen SPA: Bootstrap "best strategy among many가 우연일 확률".

**전제 조건**: 다년 데이터, label horizon 명확, N 시도수 추적, 수익률 moments.

**트레이드오프**:
- 5.A: 운영 진입 전 엄격 (DSR p<0.05, PSR ≥ 0.95).
- 5.B: 운영 sharpe 신뢰구간 PSR/DSR 지속 update.

**한계**:
- 단일 IS/OOS split = lucky split 가능, regime mismatch.
- Walk-forward 윈도우 길이 grid search = meta-overfitting.
- Purged K-Fold 데이터 손실, horizon 길수록 ↑.
- CPCV 계산 비용 폭증, path 독립성 가정.
- **DSR은 N을 솔직히 기록해야 의미** — 1인 운영자 자기보고 risk.
- PSR N<60에서 신뢰 매우 약함.
- SPA Bootstrap block size 선택 어렵, 컴퓨팅 비용.

**반증/실패**:
- Bailey & LdP 2014: 10,000개 random strategy 중 IS Sharpe > 2가 우연히 발생할 확률 매우 높음.
- 일반 K-fold 시계열 적용 시 Sharpe 0.5 overestimation (LdP 2018, p.106).
- Harvey & Liu 2015: Finance 발표 strategy 50-60%가 multiple testing 보정 후 무의미.
- Sullivan/Timmermann/White 1999: 1990년대 trading rule 절반 이상이 SPA 적용 후 유의성 상실.

**로컬 실행 태그**: 모두 [LOCAL-OK] (mlfinlab + empyrical + pandas).

## PRD 함의

- **자유도 N 자동 ledger 의무**: 1인 운영자 자기보고 risk → DSR 보호 못 함.
- **L0 → L1 게이트**: CPCV PSR ≥ 0.95 (ref Sharpe=0) AND DSR p-value < 0.05 AND MaxDD < 한도×0.7.
- 다수 후보 strategy 생성 시 SPA 검정 필수.
- 페이퍼 단계 통과는 2 regime 최소 (bull-only overfitting 회피).

## Sources

- Bailey & López de Prado JPM 2014 (DSR)
- López de Prado AFML 2018 (Ch.7, Ch.12)
- Harvey & Liu JPM 2015
