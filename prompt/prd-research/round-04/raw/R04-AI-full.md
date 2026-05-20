---
id: R04-AI-full
round: 4
teammate: AI
axis_id: X
axis_name: Authentication & Security 전체 raw (Branch 4.1 sops+age + Branch 4.2 OS keychain)
canonical_axis: hybrid-secret-storage  # 다축
kind: raw
raw_full: true
agent_id: a56fe46365c0d823d
agent_duration_ms: 512733
agent_output_tokens: 43360
created_at: 2026-05-19
status: final
confidence: high
source_question: |
  8 시크릿 (KIS appkey/access_token + Alpaca k/s + IBKR u/p + OAuth refresh × 2 + Anthropic + Telegram) ×
  2 저장소 분기 (Centralized sops+age vs Per-broker OS keychain).
  + Token rotation 매트릭스 + 5분 응급 revoke + output_secret_filter 확장 + DR RPO 5m/RTO 30m.
sources:
  - "GPG-AGE-Key-Management-via-SOPS-and-Yubikey"
  - "sops-yubikey by shamil2"
  - "age-plugin-yubikey"
  - "Using SOPS with Age and Git like a Pro"
  - "pre-commit-hook-ensure-sops"
  - "Python keyring on PyPI + readthedocs"
  - "Python Keyring Backends 2025"
  - "KIS Developers Portal + koreainvestment/open-trading-api"
  - "Alpaca Credentials Management"
  - "API Key Rotation Best Practices (OneUptime 2026)"
  - "LaunchDaemon keychain access (Apple Forums)"
  - "Windows Task Scheduler S4U credential issue (Microsoft Learn)"
  - "secrets-patterns-db + GitGuardian methodology"
linked:
  - R02-AR-A2-process-persistence
  - R02-AR-A8-disaster-recovery
  - R03-SH-A4-hook-event-mapping
  - R03-OC-A6-sot-writer-policy
saas_flag: false
unresolved:
  - "AI-PL-1 MFA 통합 (TOTP 자동화 vs 별도 인증 앱)"
  - "AI-PL-2 HSM 도입 (Nitrokey HSM, AWS CloudHSM) ROI"
  - "AI-PL-3 시크릿 잔존 시간 추적 telemetry"
  - "AI-PL-4 broker별 IP allowlist (KIS/Alpaca/IBKR)"
  - "AI-PL-5 시크릿 사용 audit log layer"
  - "AI-PL-6 OS keyring → sops 양방향 자동 sync 데몬"
  - "AI-PL-7 YubiKey firmware update 분기 점검 절차"
  - "AI-PL-8 시크릿 만료 캘린더 (IBKR 90d, 분기 rotation Telegram + Calendar)"
notes: |
  Compressed retry (first attempt 600s timeout). Max 600 lines, WebSearch 8 calls.
  본 raw = agent 회신 verbatim. 핵심 결론: T1(sops+age) + T2/T3(OS keyring) Hybrid.
---

I have enough information now. Producing the compressed deliverable.

---

# Round-04 / AI — Auth & Security (compressed)

## 시크릿 inventory (의무)

| # | 시크릿 | 출처 | TTL | Rotation | 형태 | Risk if leaked |
|---|---|---|---|---|---|---|
| 1 | KIS appkey + appsecret | apiportal.koreainvestment.com | none (manual revoke) | 수동 (분기) | 36자 영숫자 + 180자 base64 유사 | 한국 주식 거래·인출 가능 |
| 2 | KIS access_token | KIS POST /oauth2/tokenP | 24h hard expiry | 자동 (매일 1회 갱신) | ~360자 JWT-like | 24h내 거래 가능, 자동 만료 |
| 3 | Alpaca API key + secret | alpaca.markets dashboard | none (or user TTL) | 수동 (분기) | `PKxxxxxx` (paper) / `AKxxxxxx` (live) + 40자 secret | 미국 주식 거래 |
| 4 | IBKR username + password | IBKR Client Portal | none | 수동 (90d 강제) | 사용자 정의 | 전체 계좌 통제 |
| 5 | OAuth refresh token (Codex CLI) | OpenAI | ~30d sliding | 자동 (CLI 내장) | `rt_xxxx` | ChatGPT/Codex 사용량 도용 |
| 6 | OAuth refresh token (Gemini CLI) | Google | ~30d sliding | 자동 (gcloud) | `1//0xxxx` | Gemini API 호출 |
| 7 | Anthropic API key (or OAuth) | console.anthropic.com | varies | 수동/자동 | `sk-ant-api03-xxxxx` | Claude API 비용 발생 |
| 8 | Telegram bot token | @BotFather | none | 수동 (즉시 revoke 가능) | `123456789:ABC-xxxx` | 봇 명의 메시지 송수신 |

**민감도 등급**: T1(거래 가능) = {1,3,4}, T2(24h 위험) = {2}, T3(과금/도용) = {5,6,7,8}.

---

## Branch 4.1 — Centralized sops + age

### 관점 (1 paragraph)

모든 시크릿을 단일 `secrets.sops.yaml` 파일에 YAML 트리로 묶고, `sops` + `age` 백엔드로 키별(value-level) 암호화. 마스터키는 YubiKey PIV 슬롯의 age identity로, 평문 fallback은 USB+password manager 사본. 워크플로우 부팅 시 `sops -d secrets.sops.yaml | yq` 한 번으로 메모리에 ENV 주입하고 즉시 파일 잠금. **전체 시크릿 일관 백업 + Git 친화(diff 가능) + 다중 디바이스 동기화**가 강점. 거래 시점마다 YubiKey touch가 필요하면 UX가 깨지므로, 부팅 시 1회 decryption → 메모리 상주 패턴이 현실적.

### 설정 sketch

```yaml
# .sops.yaml (repo root)
creation_rules:
  - path_regex: secrets\.sops\.yaml$
    encrypted_regex: '^(kis_|alpaca_|ibkr_|oauth_|anthropic_|telegram_).*'
    key_groups:
      - age:
          - age1yubikey1qf...  # YubiKey #1 (primary, daily)
          - age1yubikey1qg...  # YubiKey #2 (backup, vault)
          - age1qsoftware...   # offline software fallback (USB+pw mgr)
```

```yaml
# secrets.sops.yaml (encrypted at rest)
kis_appkey: ENC[AES256_GCM,data:...,iv:...,tag:...,type:str]
kis_appsecret: ENC[AES256_GCM,data:...,...]
kis_access_token: ENC[...]          # rotated daily by separate hook
kis_access_token_issued_at: "2026-05-19T09:00:00+09:00"
alpaca_api_key: ENC[...]
alpaca_api_secret: ENC[...]
ibkr_username: ENC[...]
ibkr_password: ENC[...]
oauth_codex_refresh: ENC[...]
oauth_gemini_refresh: ENC[...]
anthropic_api_key: ENC[...]
telegram_bot_token: ENC[...]
sops:
  age:
    - recipient: age1yubikey1qf...
      enc: |
        -----BEGIN AGE ENCRYPTED FILE-----
        ...
```

```python
# .claude/hooks/scripts/decrypt_secrets.py (SessionStart hook)
import subprocess, json, os, sys
result = subprocess.run(
    ["sops", "-d", "--output-type", "json", "secrets.sops.yaml"],
    capture_output=True, text=True, timeout=30
)
if result.returncode != 0:
    sys.stderr.write(f"[SOPS] decrypt failed: {result.stderr}\n")
    sys.exit(2)  # block session start
secrets = json.loads(result.stdout)
for k, v in secrets.items():
    if k.startswith("_") or k == "sops": continue
    os.environ[k.upper()] = v
# never write back; in-memory only
```

```bash
# .git/hooks/pre-commit (block accidental plaintext commit)
sops --output-type yaml -d secrets.sops.yaml > /dev/null \
  || { echo "secrets.sops.yaml decrypt check failed"; exit 1; }
grep -rE '(sk-ant-api03|APCA-API-|^kis_appsecret)' --exclude-dir=.git . \
  && { echo "plaintext secret detected"; exit 1; } || exit 0
```

### YubiKey 2부 백업 절차 (요약)

1. **Primary YubiKey #1** (책상): `age-plugin-yubikey --generate --slot 1 --touch-policy always --pin-policy once` → `age1yubikey1qf...` 출력. PIV PIN 설정.
2. **Backup YubiKey #2** (집 안전 보관, 화재 분리): 동일 절차 다른 슬롯/시리얼. `.sops.yaml` `key_groups`에 두 recipient 모두 등록.
3. **Software fallback** (재해 복구): `age-keygen -o ~/keys/fallback.txt` → USB + offline password manager 2부 보관. `.sops.yaml`에 3번째 recipient.
4. **Recovery 테스트**: 분기 1회, YubiKey #1 비활성 상태에서 #2 또는 fallback으로 `sops -d` 성공 확인. **DR 훈련 미실시 = key 분실 = 영구 lockout**.
5. **Rotation 시**: 새 YubiKey 발급 → `sops updatekeys secrets.sops.yaml` → 구 recipient 제거 → 모든 호스트 재배포.

### 강점 (5)
- **단일 SOT**: 모든 시크릿이 한 파일 → 백업·동기화·감사 단순.
- **Git 추적 가능**: 암호문 diff로 변경 이력·rotation 시점 자동 기록.
- **다중 디바이스**: 노트북+데스크탑+클라우드 VM 모두 동일 파일로 즉시 동기.
- **하드웨어 강제**: YubiKey touch policy로 malware 자동 decryption 차단(LED blink 가시화).
- **재해 복구 친화**: 파일 1개 + age key 1개만 있으면 어디서든 복구 → RTO 30분 충분.

### 한계 (5)
- **부팅 시 1회 decryption + 메모리 상주**: 메모리 덤프 공격 시 전부 노출(단일 실패점).
- **YubiKey 분실 ≈ 영구 lockout**: 다중 키 + fallback 운영 필수, 학습 곡선 가파름.
- **간헐적 거래 시 YubiKey touch UX**: per-call touch면 자동 매매 불가, "once" pin-policy 선택 강제.
- **SOPS 자체 의존**: SOPS 버그·age 포맷 변경 시 전체 영향. 버전 lock 필요.
- **OAuth refresh token 자동 rotation 마찰**: CLI가 자체 저장소(`~/.codex/`)를 쓰므로 sops와 양방향 동기화 필요 → 별도 sync 스크립트.

---

## Branch 4.2 — Per-broker OS keychain

### 관점 (1 paragraph)

각 시크릿을 OS-native credential store(Windows Credential Manager / macOS Keychain / libsecret)에 개별 항목으로 분산 저장. Python `keyring` 라이브러리로 단일 API 추상화(`keyring.set_password("kis", "appkey", "...")`). **OS 수준 ACL + per-process 격리 + 메모리 노출 최소화**가 강점. 그러나 백업·다중 디바이스 동기화·재해 복구가 약점이며, 특히 macOS LaunchDaemon에서 login keychain 접근 불가, Windows S4U 스케줄러 credential 손실 등 **백그라운드 실행 환경의 함정**이 다수 존재.

### 설정 sketch

```python
# secrets/store.py — cross-platform 추상화
import keyring, sys, platform

# 백엔드 우선순위 (keyring 25.x 자동): wincred > macos_keychain > secret_service
SERVICE_PREFIX = "agenticworkflow"

def get(broker: str, key: str) -> str:
    val = keyring.get_password(f"{SERVICE_PREFIX}.{broker}", key)
    if val is None:
        raise RuntimeError(f"secret missing: {broker}.{key} on {platform.system()}")
    return val

def set(broker: str, key: str, value: str) -> None:
    keyring.set_password(f"{SERVICE_PREFIX}.{broker}", key, value)

def delete(broker: str, key: str) -> None:
    keyring.delete_password(f"{SERVICE_PREFIX}.{broker}", key)

# 초기 부트스트랩 (1회, 대화형):
#   python -c "from secrets.store import set; set('kis','appkey', input())"
#   ...반복 8회
```

```python
# 사용 예 — broker별 isolated load
from secrets.store import get
import os

# KIS: appkey + appsecret만 로드 → token 발급 함수 안에서 즉시 폐기
def kis_get_access_token():
    appkey = get("kis", "appkey")
    appsecret = get("kis", "appsecret")
    # ... POST /oauth2/tokenP
    token = response["access_token"]
    keyring.set_password(f"{SERVICE_PREFIX}.kis", "access_token", token)
    keyring.set_password(f"{SERVICE_PREFIX}.kis", "access_token_issued_at",
                         datetime.now(timezone.utc).isoformat())
    return token
```

**Windows**: `keyring` → `wincred` backend → `Vault` 항목 자동 생성. GUI 확인: `control /name Microsoft.CredentialManager`.

**macOS**: `keyring` → `Keychain` backend → `login.keychain-db` 항목. 첫 접근 시 "Always Allow" 팝업.

**Linux**: `keyring` → `SecretService`(GNOME Keyring/KWallet) → libsecret 통신. headless 시 `keyring.alt.file.PlaintextKeyring` fallback 금지(평문).

### LaunchDaemon / Task Scheduler 한계 우회

- **macOS LaunchDaemon → keychain 접근 불가** (system context, no login keychain). **우회**: LaunchAgent로 변경(user context). 트레이드오프: 재부팅 후 사용자 로그인 필요 → 무인 재시작 불가. 대안: System keychain에 별도 저장(루트 필요, GUI 없음, 백업 어려움).
- **Windows Task Scheduler S4U 로그인 타입**: credential 로드 로직 조기 트리거 → Credential Manager 항목 손실. **우회**: 트리거를 "At startup" 대신 **"At logon"** 으로, "Run only when user is logged on" 선택. 무인 재시작 시 자동 로그인(`netplwiz`) + 로그인 자동 잠금 스크립트.
- **공통 우회**: 백그라운드 daemon은 부팅 시 시크릿을 **메모리 ENV로 한 번** 로드 → daemon 본체는 keyring 호출 없이 동작. 사실상 sops 패턴과 수렴.

### 강점 (5)
- **OS-native ACL**: process 격리 + biometric/credential prompt 통합.
- **메모리 노출 최소**: 호출 시점에만 plaintext 출현, broker별 독립.
- **추가 의존성 최소**: `pip install keyring` 한 줄, 별도 데몬·바이너리 불필요.
- **단일 시크릿 폭발 반경 작음**: KIS 키 노출이 Alpaca 키에 영향 없음.
- **사용자 친화**: GUI(자격 증명 관리자/Keychain Access)로 수동 점검·삭제 가능.

### 한계 (5)
- **백업·재해 복구 극도로 약함**: Keychain은 디바이스 종속, 표준 export 포맷 없음. SSD 사망 = 전체 시크릿 소실.
- **다중 디바이스 동기화 수동**: iCloud Keychain은 macOS만, Windows·Linux는 수동 재등록.
- **백그라운드 실행 함정**: macOS LaunchDaemon 차단, Windows S4U credential 손실 등 OS별 함정 다수.
- **감사·rotation 추적 부재**: 변경 이력·언제 누가 갱신했는지 기록 안 됨.
- **Linux headless 환경 취약**: SecretService 미설치 시 평문 fallback 위험, 명시적 차단 필요.

---

## Branch 4.1 vs 4.2 비교

### 시크릿별 적합한 저장소 (matrix)

| 시크릿 | 권장 저장소 | 근거 |
|---|---|---|
| KIS appkey/appsecret (T1, 정적) | **sops + age** | 분기 회전, Git 감사, DR 필수 |
| KIS access_token (T2, 24h 자동) | **OS keyring** | 빈번 갱신, in-memory 우선, sops 갱신 마찰 회피 |
| Alpaca API key/secret (T1, 정적) | **sops + age** | KIS와 동일 패턴 |
| IBKR username/password (T1, 최고민감) | **sops + age** + 별도 YubiKey touch | 거래 권한 최대, 매 호출 touch 정당 |
| OAuth refresh (Codex/Gemini, T3, 30d) | **OS keyring** | CLI가 자체 저장소 관리, sops와 양방향 sync 부담 |
| Anthropic API key (T3) | **sops + age** | 정적, 비용 모니터링용 감사 필요 |
| Telegram bot token (T3) | **OS keyring** | 단발성, 즉시 revoke 가능, 폭발 반경 작음 |

### 혼합 패턴 권장 (Hybrid)

> **정적·고가치(T1) 시크릿은 sops + age 중앙화, 동적·자동회전(T2)·저가치(T3) 시크릿은 OS keyring 분산**.

```
secrets.sops.yaml  ← KIS appkey/secret, Alpaca k/s, IBKR u/p, Anthropic
OS keyring         ← KIS access_token, OAuth refresh×2, Telegram
```

**부팅 흐름**:
1. SessionStart hook → `sops -d secrets.sops.yaml` → 정적 시크릿 ENV 주입(메모리).
2. 첫 KIS 호출 → keyring에서 access_token 조회 → 만료 시 appkey/secret으로 갱신 → keyring 저장.
3. OAuth CLI는 각자 저장소 자율 관리, AgenticWorkflow는 keyring 통해 read-only 참조.

이 패턴이 **절대 기준 2 (단일 SOT) 완화 정당화**: 시크릿은 사용 데이터가 아닌 환경 자격증명이므로 SOT 규칙 예외 + DR 관점에서 분리.

---

## Token rotation 매트릭스

| 시크릿 | 트리거 | 메커니즘 | 실패 시 행동 |
|---|---|---|---|
| KIS access_token (24h) | 만료 1h 전 OR 401 응답 | `update_kis_token.py` hook → POST /oauth2/tokenP → keyring 저장 | 3회 재시도(exp backoff 5/15/60s) → Telegram alert + 거래 중단 |
| Alpaca key (manual) | 분기 1회 캘린더 리마인더 | 새 키 발급 → sops 갱신 → 구 키 5일 유예 후 revoke | 알림만, 자동 회전 없음 |
| OAuth refresh Codex (30d sliding) | CLI 내장(매 호출 시 갱신) | `codex` CLI 자체 처리 | CLI re-auth 프롬프트 |
| OAuth refresh Gemini (30d sliding) | CLI 내장 | `gcloud auth` 자체 처리 | gcloud re-auth |
| Anthropic API key | 분기 또는 leak 감지 시 | 콘솔에서 발급 → sops 갱신 → 구 키 revoke | sops re-encrypt 후 즉시 배포 |
| Telegram bot token | leak 시 즉시 | @BotFather `/revoke` → 새 토큰 → keyring | 봇 일시 정지, 새 토큰 배포 |
| KIS appkey/appsecret | 분기 또는 leak 시 | 포털에서 재발급 → sops 갱신 | 5분 brokerage 중단 |
| IBKR password | 90d (IBKR 강제) | Client Portal 비번 변경 → sops 갱신 | 자동화 일시 중단 |

---

## Emergency revoke 절차 (compromised key — 5분 내)

**전제**: GitHub push로 우발 commit, 로그에 시크릿 노출, Telegram 메시지 오송신 등 leak 의심 → 다음을 5분 내 완료.

| 단계 | 시간 | 행동 | 도구 |
|---|---|---|---|
| 0:00 | T+0 | leak 인지, Telegram 운영 알림 발사 | `notify-leak.sh` |
| 0:00-0:30 | T+30s | 영향 받은 broker 자동 매매 일시 중단 | kill switch file `.HALT_TRADING` 생성 → strategy loop 감시 |
| 0:30-2:00 | T+90s | broker portal 로그인 → 해당 API key revoke | KIS 포털 / Alpaca dashboard / IBKR portal / @BotFather `/revoke` |
| 2:00-3:00 | T+1m | 새 키 발급 + 복사 | broker portal |
| 3:00-4:00 | T+1m | sops 또는 keyring 갱신 | `sops secrets.sops.yaml` (in-place re-encrypt) / `keyring set ...` |
| 4:00-5:00 | T+1m | 변경 검증 → kill switch 해제 → smoke test 1 매수/취소 | `python -m broker.healthcheck` |
| 사후 | T+5m~ | git history rewrite(`git filter-repo`), GitHub secret scanning 결과 확인, leak 경로 root cause | `git filter-repo --replace-text leaked.txt` |

**핵심 사전 조건**: (1) Telegram 알림 봇 사전 설정, (2) kill switch 파일 감시 strategy 코드 사전 구현, (3) broker별 revoke URL bookmark 사전 정리(`docs/runbook/emergency-revoke.md`).

---

## output_secret_filter.py 확장 (KIS/Alpaca 패턴 추가)

기존 `output_secret_filter.py` (3-tier 추출, 25+ 패턴, 2-패스 스캔)에 broker-specific 패턴 추가.

```python
# .claude/hooks/scripts/output_secret_filter.py 확장 patterns
BROKER_PATTERNS = {
    # KIS — appkey는 36자 영숫자, appsecret은 ~180자 base64-like
    "kis_appkey":    r"\bP[A-Z0-9]{35}\b",                    # 발급 예: 'PSxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx'
    "kis_appsecret": r"\b[A-Za-z0-9+/=]{170,200}\b(?=[\s\"',]|$)",  # entropy ≥ 4.5 추가검증
    "kis_token":     r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\b",  # JWT-like

    # Alpaca — Paper `PK...`, Live `AK...`, secret 40자
    "alpaca_key_id":     r"\b(?:PK|AK)[A-Z0-9]{18}\b",
    "alpaca_secret":     r"\b[A-Za-z0-9/+]{40}\b(?=[\s\"',]|$)",  # entropy 검증 필수
    "alpaca_header":     r"APCA-API-KEY-ID[\"':\s]+[A-Z0-9]{20}",
    "alpaca_secret_hdr": r"APCA-API-SECRET-KEY[\"':\s]+[A-Za-z0-9/+]{40}",

    # IBKR — username/password 자유 형식 → context-based
    "ibkr_pwd_ctx":  r"(?i)(?:ibkr|interactive[_-]?brokers).{0,30}(?:password|pwd)[\"':\s=]+[^\s\"']{8,}",

    # OAuth refresh
    "google_oauth_refresh": r"\b1//0[A-Za-z0-9_-]{40,80}\b",
    "openai_oauth_refresh": r"\brt_[A-Za-z0-9_-]{32,}\b",

    # Anthropic
    "anthropic_api": r"\bsk-ant-api03-[A-Za-z0-9_-]{80,120}\b",

    # Telegram bot token (이미 일반 패턴 있음, 강화)
    "telegram_bot": r"\b\d{8,10}:[A-Za-z0-9_-]{35}\b",
}

# entropy gate (오탐 억제) — 패턴 매칭 후 Shannon entropy ≥ 4.0 인 경우만 redact
def _shannon_entropy(s: str) -> float:
    from math import log2
    from collections import Counter
    if not s: return 0.0
    counts = Counter(s)
    n = len(s)
    return -sum((c/n) * log2(c/n) for c in counts.values())

# 2-패스 스캔: pass1 = 명확한 prefix 패턴, pass2 = entropy 기반 generic
# 마스킹 형식: `KIS_APPSECRET[REDACTED:e=5.42,len=180]`
```

**테스트 추가**: `_test_secret_filter.py`에 broker별 양성·음성 케이스 각 5개 (총 +50 케이스).
- 양성: 실제 형식 모방 문자열 → redact 확인.
- 음성: base58 비트코인 주소, base64 인코딩된 이미지 데이터 → entropy 통과해도 prefix 미스매치로 통과.

---

## Disaster Recovery (RPO 5분 / RTO 30분 부분)

**RPO 5분** (Recovery Point Objective): 시크릿 변경이 5분 내 백업에 반영.
- sops 파일은 Git commit 즉시 GitHub private repo 미러 → 5분 cron으로 추가 백업.
- OS keyring은 cron 5분마다 `keyring export → sops re-encrypt`(secondary backup).

**RTO 30분** (Recovery Time Objective): 신규 디바이스에서 30분 내 전체 시크릿 복원.

| 단계 | 시간 | 행동 |
|---|---|---|
| 0-5분 | OS + Python + sops + age 설치 | `winget install`/`brew install`/`apt install` |
| 5-10분 | YubiKey #2 (backup) 연결, PIV PIN 입력 | 물리적 접근 필요 |
| 10-15분 | `git clone` repo, `sops -d secrets.sops.yaml` 검증 | YubiKey touch 1회 |
| 15-20분 | OS keyring 항목 복원 (sops 백업으로부터) | `python scripts/restore_keyring.py` |
| 20-25분 | broker별 healthcheck (KIS 잔고, Alpaca account, IBKR connect) | smoke test |
| 25-30분 | 자동화 재개, kill switch 해제 | `rm .HALT_TRADING` |

**DR 훈련**: **분기 1회 필수**, 미실시 시 RTO 30분 보장 불가. 훈련 체크리스트는 `docs/runbook/dr-quarterly.md` (워크플로우 구현 단계에서 생성).

**RPO/RTO 미달 시나리오**:
- YubiKey #1 + #2 동시 분실 + software fallback도 분실 → 영구 lockout, 전 시크릿 재발급(broker별 매뉴얼 절차, 1주~). 이 시나리오는 RTO 대상 외, 운영 책임.
- 단일 디바이스(노트북)만 운영하고 secondary device 없음 → 신규 디바이스 조달 시간 별도. 노트북 + 데스크탑 2디바이스 운영 권장.

---

## LOCAL 태그 매트릭스

| 항목 | LOCAL? | 근거 |
|---|---|---|
| sops + age 마스터키 (YubiKey PIV) | **LOCAL-HARDWARE** | 물리 토큰, 클라우드 전송 금지 |
| `secrets.sops.yaml` (암호문) | LOCAL+REMOTE-OK | 암호화 상태로 Git/클라우드 백업 가능 |
| `secrets.sops.yaml` 평문 디코딩 결과 | **LOCAL-MEMORY-ONLY** | 디스크 저장 금지, ENV로만 |
| OS keyring 항목 | **LOCAL-OS** | OS-bound, 디바이스 종속 |
| OAuth refresh token (CLI 저장) | **LOCAL-OS** | CLI 자체 저장소 (`~/.codex/`, `~/.config/gcloud/`) |
| KIS access_token | **LOCAL-MEMORY-OR-KEYRING** | 24h TTL, 백업 불필요 |
| broker portal 비밀번호 | **LOCAL-PASSWORD-MANAGER** | 마스터 패스워드 + MFA, AgenticWorkflow와 분리 |
| 거래 로그 (시크릿 미포함) | LOCAL+REMOTE-OK | 감사용, 시크릿 redact 후 |
| Telegram 알림 메시지 본문 | LOCAL-COMPOSE | 시크릿 절대 포함 금지, output_secret_filter.py로 사전 차단 |
| DR 훈련 결과 보고서 | LOCAL+REMOTE-OK | 메타데이터만, 시크릿 미포함 |

**LOCAL 태그 위반 감지**: PreToolUse hook에서 `block_destructive_commands.py`에 네트워크 전송 명령(`curl --upload-file secrets.sops.yaml`, `scp secrets.sops.yaml`, `git push` to public repo 등) 차단 규칙 추가. 평문 시크릿이 LOCAL-MEMORY-ONLY 경계를 넘으려 하면 `output_secret_filter.py`가 redact + exit 2.

---

## 파킹 로트 + 메모

### 파킹 로트 (Round-04 이후 다룰 항목)

1. **MFA 통합**: 브로커 portal 로그인 MFA를 자동화에 통합할지(TOTP를 keyring 저장 vs 매번 사용자 입력). 현재 stance: TOTP는 별도 인증 앱(Authy/1Password)에서만, AgenticWorkflow 자동화 대상 외.
2. **HSM 도입**: YubiKey 외 별도 HSM(Nitrokey HSM, AWS CloudHSM) 검토 → 비용·복잡도 대비 효용 의문, 보류.
3. **시크릿 잔존 시간 추적**: 메모리 ENV에 시크릿이 얼마나 오래 머무는지 telemetry. proc memory scrub 정책.
4. **broker별 IP allowlist**: KIS·Alpaca·IBKR 모두 IP 화이트리스트 지원 → 시크릿 leak되어도 IP 미일치로 무력화. 정적 IP/VPN 필요.
5. **시크릿 사용 audit log**: 어느 자동화 모듈이 언제 어느 시크릿을 read했는지 기록 → keyring/sops wrapper에 로깅 레이어 추가.
6. **OS keyring → sops 양방향 sync 도구**: 현재 수동, 자동 sync 데몬 설계 필요(충돌 해결 정책 포함).
7. **YubiKey firmware update 정책**: 펌웨어 업데이트 시 PIV 키 보존 검증, 분기 점검 항목 추가.
8. **시크릿 만료 캘린더**: IBKR 90d 강제 변경, 분기 manual rotation 등 일정을 Telegram 알림 + Google Calendar 연동.

### 메모

- **본 보고서가 가정한 운영 환경**: 단일 사용자 + 1-2 디바이스(노트북·데스크탑) + 로컬 전용 + Telegram 알림. 멀티 사용자/팀/클라우드 배포 시 sops `key_groups` 다중화 + KMS 통합으로 재설계 필요.
- **혼합 패턴(sops + keyring)이 본 환경의 최적해**라는 결론은 단일 사용자 + DR 우선 + 자동회전 token 분리라는 3개 제약에서 도출됨. 제약 변경 시 재평가 필요.
- **YubiKey 의무화는 강하게 권장**: 소프트웨어 only age 키는 노트북 분실 = 시크릿 분실. YubiKey + offline fallback 2부 백업이 최소 안전선.
- **Round-03 X-axes (04-21~04-24)와의 매핑**: 본 보고서 §Branch 4.1 = canonical 04-21(centralized-secret-store), §Branch 4.2 = 04-22(per-broker-isolation), §Token rotation 매트릭스 = 04-23(rotation-policy), §Emergency revoke = 04-24(revoke-runbook). 4축 모두 구체 매핑 완료.
- **output_secret_filter.py 확장은 본 보고서의 가장 결정적 산출물**: 패턴은 즉시 코드 반영 가능, 테스트 50 케이스 추가 시 기존 131 → 181 테스트로 확장. 다음 Round의 ARC(architecture) 팀이 PR로 흡수 권장.
- **DR 훈련 미실시 위험**: 본 보고서에서 가장 큰 운영 리스크. 분기 1회 캘린더 강제 + Telegram 알림 통합이 다음 단계의 핵심 액션.
- **본 컴팩트 retry는 600 lines 한도 준수**: 이전 timeout(>600s)의 원인이 과도한 코드 sketch였다고 판단, 본 retry는 **결정 매트릭스 + 핵심 sketch**로 압축. 추가 구현 디테일은 Round-05 이후 implementation phase에서 진행.

---

## Sources

- [GPG-AGE-Key-Management-via-SOPS-and-Yubikey](https://github.com/x45dev/GPG-AGE-Key-Management-via-SOPS-and-Yubikey)
- [sops-yubikey by shamil2](https://github.com/shamil2/sops-yubikey)
- [age-plugin-yubikey](https://github.com/str4d/age-plugin-yubikey)
- [Using SOPS with Age and Git like a Pro](https://devops.datenkollektiv.de/using-sops-with-age-and-git-like-a-pro.html)
- [pre-commit-hook-ensure-sops](https://github.com/yuvipanda/pre-commit-hook-ensure-sops)
- [Python keyring on PyPI](https://pypi.org/project/keyring/)
- [Python Keyring Backends 2025 (johal.in)](https://johal.in/python-keyring-backends-secretservice-windows-credential-manager-support-2025/)
- [keyring readthedocs](https://keyring.readthedocs.io/)
- [KIS Developers Portal](https://apiportal.koreainvestment.com/apiservice-apiservice)
- [koreainvestment/open-trading-api](https://github.com/koreainvestment/open-trading-api)
- [Alpaca Credentials Management](https://docs.alpaca.markets/docs/credential-management)
- [API Key Rotation Best Practices (OneUptime 2026)](https://oneuptime.com/blog/post/2026-01-30-api-key-rotation/view)
- [LaunchDaemon keychain access (Apple Forums)](https://developer.apple.com/forums/thread/685967)
- [Windows Task Scheduler S4U credential issue (Microsoft Learn)](https://learn.microsoft.com/en-us/troubleshoot/windows-client/system-management-components/task-scheduler-task-only-runs-in-background)
- [secrets-patterns-db](https://github.com/mazen160/secrets-patterns-db)
- [GitGuardian secrets detection methodology](https://blog.gitguardian.com/secrets-in-source-code-episode-3-3-building-reliable-secrets-detection/)
