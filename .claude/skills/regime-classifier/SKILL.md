---
name: regime-classifier
description: |
  Market regime classification using sklearn IsolationForest + CUSUM
  change-point detection. Produces a regime tag (bull-trend / bear-trend /
  range / crisis) per market with confidence ≥ 0.60 threshold.
paths: ["outputs/macro-*.parquet", "outputs/regime-*.yaml"]
disable-model-invocation: false
---

# regime-classifier skill

Features: rolling-stdev quantiles, MA stack (20/60/200), cross-asset
rolling correlation, VIX level, USD/KRW deviation from 60d mean.

Below-confidence output → "uncertain" regime; downstream gates choose
conservative parameter sets.
