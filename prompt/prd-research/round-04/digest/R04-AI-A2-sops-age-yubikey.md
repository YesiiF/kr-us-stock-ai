---
id: R04-AI-A2-sops-age-yubikey
round: 4
teammate: AI
axis_id: A2
axis_name: Branch 4.1 Centralized sops + age + YubiKey 2부 (T1 시크릿)
canonical_axis: sops-age-yubikey
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Branch 4.1 — Centralized sops + age"]
tradeoffs: ["Git diff 추적 + 다중 디바이스 vs 메모리 상주 + YubiKey 분실 lockout"]
choices_count: 1
created_at: 2026-05-19
status: final
confidence: high
source_question: "T1 정적·고가치 시크릿 (KIS/Alpaca/IBKR/Anthropic) 의 sops + age + YubiKey 2부 백업."
sources: []
linked: [R04-AI-full, R04-AI-A3-os-keychain, R02-AR-A8-disaster-recovery]
saas_flag: false
---

# AI A2 — sops + age + YubiKey 2부 (Branch 4.1)

## 관점

모든 T1 시크릿을 `secrets.sops.yaml` 단일 파일 + age 백엔드 key-level 암호화. 마스터 = YubiKey PIV. 부팅 시 1회 decryption → ENV 주입 → 메모리 상주.

## 설정 (key 부분)

```yaml
# .sops.yaml
creation_rules:
  - path_regex: secrets\.sops\.yaml$
    encrypted_regex: '^(kis_|alpaca_|ibkr_|oauth_|anthropic_|telegram_).*'
    key_groups:
      - age:
          - age1yubikey1qf...  # YubiKey #1 primary daily
          - age1yubikey1qg...  # YubiKey #2 backup vault
          - age1qsoftware...   # offline software fallback (USB+pw_mgr)
```

```python
# .claude/hooks/scripts/decrypt_secrets.py — SessionStart hook
import subprocess, json, os, sys
result = subprocess.run(["sops", "-d", "--output-type", "json", "secrets.sops.yaml"],
    capture_output=True, text=True, timeout=30)
if result.returncode != 0:
    sys.stderr.write(f"[SOPS] decrypt failed: {result.stderr}\n"); sys.exit(2)
secrets = json.loads(result.stdout)
for k, v in secrets.items():
    if k.startswith("_") or k == "sops": continue
    os.environ[k.upper()] = v
# never write back; in-memory only
```

```bash
# .git/hooks/pre-commit
sops -d secrets.sops.yaml > /dev/null || exit 1
grep -rE '(sk-ant-api03|APCA-API-|^kis_appsecret)' --exclude-dir=.git . \
  && exit 1 || exit 0
```

## YubiKey 2부 백업 절차 (R02-AR-A8)

1. **Primary YubiKey #1** (책상): `age-plugin-yubikey --generate --slot 1 --touch-policy always --pin-policy once`
2. **Backup YubiKey #2** (집 안전 보관, 화재 분리): 동일 절차 다른 슬롯
3. **Software fallback**: `age-keygen -o ~/keys/fallback.txt` → USB + offline password manager 2부
4. **Recovery 테스트**: 분기 1회 #1 비활성 → #2 또는 fallback `sops -d` 성공 확인
5. **Rotation**: 새 YubiKey 발급 → `sops updatekeys` → 구 recipient 제거 → 재배포

## 5 강점

1. 단일 SOT — 모든 시크릿 한 파일
2. Git 추적 (암호문 diff 변경 이력)
3. 다중 디바이스 (파일 1개 동기화)
4. 하드웨어 강제 (YubiKey touch policy)
5. 재해 복구 친화 (RTO 30분 충분)

## 5 한계

1. 부팅 1회 decryption → 메모리 상주 (단일 실패점)
2. YubiKey 분실 ≈ 영구 lockout (다중 키 + fallback 의무)
3. YubiKey touch UX — "once" pin-policy 강제 (per-call touch = 자동매매 불가)
4. SOPS 자체 의존 (버전 lock)
5. OAuth refresh CLI 양방향 sync 부담

## LOCAL 태그

- sops + age (encrypted YAML): [LOCAL-OK] + remote OK (암호문)
- YubiKey PIV: [LOCAL-HARDWARE]
- sops 평문 디코딩 결과: **[LOCAL-MEMORY-ONLY]** (디스크 금지)
