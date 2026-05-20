---
id: R04-OI-A8-hitl-multi-channel
round: 4
teammate: OI
axis_id: A8
axis_name: HITL channel 4단계 다중화 + fault domain 분리
canonical_axis: hitl-multi-channel
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§7 HITL channel 다중화"]
choices_count: 4
created_at: 2026-05-19
status: final
confidence: high
source_question: "R03-VQ-A5 의 HITL 채널 권장을 본 워크플로우에 매핑. Fault domain 분리."
sources: []
linked: [R04-OI-full, R03-VQ-A5-hitl-circuit-killswitch, R04-OI-A6-telegram-standalone, R04-OI-A7-desktop-notification]
saas_flag: true
---

# OI A8 — HITL Multi-Channel (4단계)

## 채널 분류 + fault domain

| Priority | 채널 | fault domain | LOCAL | 시나리오 |
|---|---|---|---|---|
| 1차 | **Claude Code permission prompt** | in-session (Claude Code) | [LOCAL-OK] | 사용자 PC 앞 + 세션 active |
| 2차 | **Telegram bot** (inline keyboard /approve /reject) | mobile push (Telegram cloud) | [LOCAL-PARTIAL] + [SaaS-FLAG] | 외출 / 백그라운드 |
| 3차 | **win11toast actionable** (button → file create) | desktop OS toast | [LOCAL-OK] | 세션 떨어졌지만 PC 앞 |
| 4차 | SMTP email (P0 백업) | email SMTP relay | [LOCAL-PARTIAL] | 모든 위 fail 시 |
| **금지** | 외부 dead-man receiver (Pushover/Pagerduty) | external cloud | **[LOCAL-BLOCKED]** | anchor ② 위반 |

## Fault domain 분리 원리

- 1+2+3차 서로 다른 fault domain → 동시 down 확률 ≈ 0
- Telegram 한국 ISP 차단 시 → 1차/3차 + SMTP fallback
- PC 꺼져있을 때 → 2차 (Telegram 모바일) 만 살아있음
- 세션 crash + 사용자 부재 → 어떤 채널도 응답 X → BR-4/5 task stale-detect (R02-AR-A5) → kill-switch

## HITL 요청 → 응답 흐름

```
Workflow → .workflow/hitl/pending/req-001.json
  ├─ Claude Code permission hook (in-session)
  ├─ Telegram bot poll → /pending → InlineKeyboard
  └─ win11toast actionable button

3 channels race:
  → 사용자 click Approve (어느 채널이든)
  → atomic file rename: pending/req-001.json → approved/req-001.json
  → Workflow poll → state transition
```

## Atomic resolution

```python
def resolve_hitl(req_id, action, by) -> bool:
    """First responder wins (atomic file rename)."""
    src = Path(f".workflow/hitl/pending/{req_id}.json")
    if not src.exists(): return False  # already resolved
    dst_dir = Path(f".workflow/hitl/{action}d")
    dst_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.rename(src, dst_dir / src.name)  # POSIX atomic
        with (dst_dir / src.name).open("a") as f:
            f.write(f"\n# resolved by={by} action={action} ts={time.time()}\n")
        return True
    except OSError:
        return False  # race lost
```

## 사용자 escalation 결정 (옵션 A, LI A4)

본 round 의 사용자 escalation 결과 Gemini 차단 + Codex add-on. HITL channel 자체와 무관 — adversarial review 시 Codex 호출 가능 (옵션 A 채택 시).
