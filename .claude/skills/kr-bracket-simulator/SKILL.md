---
name: kr-bracket-simulator
description: |
  Bracket order (TP/SL) simulation for KIS / Kiwoom / LS which lack native
  bracket. Main → wait fill → place TP and SL → on one fill, cancel the
  other → EOD unfilled, cancel both + alert.
paths: ["outputs/kr-bracket-*.yaml"]
disable-model-invocation: false
---

# kr-bracket-simulator skill

State machine (see kr-bracket-simulator agent for details).

SL/size change post-fill: HITL mandatory (3 absolutes).
