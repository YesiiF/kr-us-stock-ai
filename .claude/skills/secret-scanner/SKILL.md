---
name: secret-scanner
description: |
  Two-pass secret detection over agent output: regex + Shannon entropy
  gate. Extends parent's 25+ patterns with 8 broker-specific patterns
  (KIS appkey/secret, Alpaca k/s, IBKR user/pass, Kiwoom, LS, Anthropic,
  Codex refresh, Telegram bot token).
paths: ["outputs/**", ".workflow/journal/**", ".workflow/triggers/**"]
disable-model-invocation: false
---

# secret-scanner skill

Pass 1: regex match against the 33-pattern catalog.
Pass 2: Shannon entropy > 4.5 over candidate strings ≥ 20 chars.

Outgoing Telegram messages and any user-facing surface MUST run this
scanner first.

See `code-quality-guide.md §6.3 Security` and ADR-004.
