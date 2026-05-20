---
id: R04-OI-A7-desktop-notification
round: 4
teammate: OI
axis_id: A7
axis_name: Desktop notification cross-platform (win11toast / pync / notify-send)
canonical_axis: desktop-notification-cross-platform
kind: digest
extracted_from: R04-OI-full
extracts_sections: ["§4.2 Desktop notification only"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "OS-native desktop notification HITL 3rd channel — Win11/macOS/Linux 매핑."
sources: []
linked: [R04-OI-full, R04-OI-A8-hitl-multi-channel]
saas_flag: false
---

# OI A7 — Desktop Notification

## Windows (win11toast — primary)

`win10toast-click` 는 Win11 호환성 미해결 (2022 stale). **win11toast 가 active**.

```python
from win11toast import toast
ICON = str(Path(__file__).parent / "assets/icon.png")

def notify(title, body, severity="P2", on_click=None):
    audio_map = {
        "P0": "ms-winsoundevent:Notification.Looping.Alarm",   # 반복
        "P1": "ms-winsoundevent:Notification.Looping.Alarm2",
        "P2": "ms-winsoundevent:Notification.Default",
        "P3": "silent",
    }
    duration_map = {"P0": "long", "P1": "long", "P2": "short", "P3": "short"}
    toast(title=f"[{severity}] {title}", body=body, icon=ICON,
          audio={"src": audio_map[severity], "loop": severity == "P0"},
          duration=duration_map[severity],
          on_click=on_click,
          buttons=[{"activationType": "protocol", "arguments": on_click, "content": "Open"}] if on_click else None)
```

## macOS (pync / osascript)

```python
import subprocess
def notify_mac(title, body, severity="P2"):
    subprocess.run(["osascript", "-e",
        f'display notification "{body}" with title "[{severity}] {title}"'])
```

## Linux (libnotify)

```python
def notify_linux(title, body, severity="P2"):
    urgency = {"P0": "critical", "P1": "critical", "P2": "normal", "P3": "low"}[severity]
    subprocess.run(["notify-send", "-u", urgency, f"[{severity}] {title}", body])
```

## 한계

- 사용자 PC 앞일 때만 유효 (야간 무용)
- Win11 **Focus Assist** 활성 시 silently suppressed → Telegram backup 사실상 의무
- 다중 모니터/RDP 위치 불안정

## 파킹 (OI-PL-12)

win11toast Focus Assist 회피 (Critical 등급 등록) — Win11 critical priority 메커니즘 활용.

## LOCAL 태그

모두 [LOCAL-OK] (OS native).
