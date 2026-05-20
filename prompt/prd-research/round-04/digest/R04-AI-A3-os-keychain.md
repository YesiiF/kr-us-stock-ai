---
id: R04-AI-A3-os-keychain
round: 4
teammate: AI
axis_id: A3
axis_name: Branch 4.2 Per-broker OS keychain (T2/T3 시크릿)
canonical_axis: os-keychain-cross-platform
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Branch 4.2 — Per-broker OS keychain"]
tradeoffs: ["OS-native ACL + per-process 격리 vs 백업·DR 약함"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "T2/T3 동적·자동회전 시크릿의 OS keyring + Python keyring cross-platform 추상."
sources: []
linked: [R04-AI-full, R04-AI-A2-sops-age-yubikey, R02-AR-A2-process-persistence]
saas_flag: false
---

# AI A3 — Per-broker OS Keychain (Branch 4.2)

## 관점

OS-native credential store (Win Credential Manager / macOS Keychain / Linux libsecret). Python `keyring` 단일 API 추상. **OS ACL + per-process 격리 + 메모리 노출 최소**. 백업·DR 약점.

## Cross-platform 추상화

```python
# secrets/store.py
import keyring

SERVICE_PREFIX = "agenticworkflow"

def get(broker: str, key: str) -> str:
    val = keyring.get_password(f"{SERVICE_PREFIX}.{broker}", key)
    if val is None: raise RuntimeError(f"secret missing: {broker}.{key}")
    return val

def set(broker: str, key: str, value: str):
    keyring.set_password(f"{SERVICE_PREFIX}.{broker}", key, value)

def delete(broker: str, key: str):
    keyring.delete_password(f"{SERVICE_PREFIX}.{broker}", key)

# 초기 부트스트랩 (1회 대화형):
#   python -c "from secrets.store import set; set('kis','appkey', input())"
```

| OS | Backend |
|---|---|
| Windows | `wincred` → Vault. GUI: `control /name Microsoft.CredentialManager` |
| macOS | `Keychain` → `login.keychain-db`. 첫 접근 "Always Allow" 팝업 |
| Linux | `SecretService` (GNOME Keyring/KWallet) → libsecret. headless `PlaintextKeyring` fallback **금지** |

## LaunchDaemon / Task Scheduler 한계

| OS | 한계 | 우회 |
|---|---|---|
| macOS LaunchDaemon | system context, login keychain 접근 불가 | **LaunchAgent 변경 (user context)** — 무인 재시작 불가. 대안 System keychain (루트, GUI X, 백업 어려움) |
| Windows Task Scheduler S4U | credential 로드 조기 트리거 → Vault 손실 | **At logon + "Run only when logged on"**. 무인 재시작 = 자동 로그인 (`netplwiz`) + 자동 잠금 스크립트 |
| 공통 우회 | — | **부팅 시 1회 ENV 로드** → daemon 본체는 keyring 호출 없이 동작 (사실상 sops 와 수렴) |

## 5 강점

1. OS-native ACL + process 격리
2. 메모리 노출 최소 (호출 시점만 plaintext, broker별 독립)
3. 의존성 최소 (`pip install keyring`)
4. 단일 시크릿 폭발 반경 작음
5. 사용자 친화 (GUI 수동 점검)

## 5 한계

1. **백업·DR 극도로 약함** (디바이스 종속, export 표준 X)
2. **다중 디바이스 동기화 수동**
3. **백그라운드 실행 함정** (macOS LaunchDaemon / Win S4U)
4. **감사·rotation 추적 부재**
5. **Linux headless 취약** (SecretService 없으면 평문 위험 — 명시적 차단 의무)

## LOCAL 태그

- OS keyring 항목: [LOCAL-OS] (디바이스 종속)
- Python `keyring`: [LOCAL-OK]
- OAuth refresh (CLI 저장 `~/.codex/`, `~/.config/gcloud/`): [LOCAL-OS]
