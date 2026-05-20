---
id: R02-AR-A3-sandbox
round: 2
teammate: AR
axis_id: A3
axis_name: 샌드박싱·권한 (OS-level + Claude Code permission + venv/Docker/VM + 시크릿 + 네트워크 egress)
canonical_axis: sandbox-permissions
kind: digest
created_at: 2026-05-17
source_question: |
  Claude Code permission + Hook exit code + OS sandbox (AppContainer/Job Object, sandbox-exec, firejail/bwrap/gVisor) +
  venv/Docker/VM + 시크릿 (keychain/sops/age/1Password) + 네트워크 egress 제어.
sources:
  - Microsoft Learn Job Objects
  - Apple sandbox-exec(1)
  - firejail GitHub (netblue30)
  - gVisor docs (google/gvisor)
  - sops GitHub (getsops, CNCF)
  - age GitHub (FiloSottile)
linked:
  - R02-AR-full
  - R02-PI-A8-sandbox-permissions  # Claude Code 측면
extracted_from: R02-AR-full
extracts_sections: ["§C 샌드박싱·권한 모델"]
tradeoffs:
  - "4.A settings.json + Hook sandbox-like vs 4.B OS sandbox 강력 + 설정 복잡"
  - "sops+age (fully local) vs 1Password CLI (SaaS 의존)"
choices_count: 6  # CC permission / Hook / OS sandbox / venv-Docker-VM / 시크릿 / 네트워크
status: final
confidence: high
unresolved:
  - "Windows native sandbox (AppContainer/Job Object) Claude Code 통합 미문서화"
saas_flag: true
notes: |
  macOS sandbox-exec는 Apple deprecated 표시 (향후 제거 위험), App Sandbox entitlement 대체 검토.
  1Password CLI = SaaS-FLAG. sops + age + YubiKey가 fully local 권장.
---

# R02-AR-A3: 샌드박싱·권한

## 영역별

| 영역 | 도구 | 로컬 |
|---|---|---|
| **CC permission** | settings.json + Hook | [LOCAL-OK] |
| **Hook exit code** | 0/1/2 (1 silent ignore 함정) | [LOCAL-OK] |
| **OS sandbox (Win)** | AppContainer / Job Object / srvany | [LOCAL-PARTIAL] (미문서화 통합) |
| **OS sandbox (macOS)** | sandbox-exec (deprecated 주의) / App Sandbox entitlement / TCC | [LOCAL-OK] |
| **OS sandbox (Linux)** | firejail / bubblewrap / gVisor / seccomp-bpf / namespaces | [LOCAL-OK] |
| **venv / Docker / VM** | Python venv, Docker Desktop (라이선스), Hyper-V/VMware/Parallels | [LOCAL-OK] |
| **시크릿** | Win Credential Manager / macOS Keychain / libsecret / .env / **age** / **sops** / 1Password CLI / Bitwarden | [LOCAL-OK] (sops+age) / [LOCAL-PARTIAL] (1Password SaaS) |
| **네트워크 egress** | Windows Defender Firewall / macOS PF / Little Snitch / iptables / OpenSnitch / hosts | [LOCAL-OK] |

## 6-field

**작동 원리**:
- 4.A: settings.json 패턴 + Hook으로 sandbox-like.
- 4.B OS-level: bwrap/sandbox-exec/Job Object로 file·network·process 제한.
- 시크릿: OS keychain (사용자 단위) + sops/age 파일 vault.

**전제 조건**: Sandbox는 관리자 권한. 시크릿 keychain은 로그인 세션 unlock. 네트워크 firewall은 관리자.

**트레이드오프**:
- 4.A: 코드 규약 + Hook 강제. OS-level enforcement 아님 — Python script 내부 우회 가능.
- 4.B: 강력하지만 설정 복잡. Docker Desktop = 라이선스, Hyper-V = Windows Pro.

**한계**:
- Hook 실행 시간 (< 500ms 권장).
- macOS sandbox-exec deprecated → App Sandbox entitlement 대체 (서명 필요).
- Windows Credential Manager = 사용자 단위, service 컨텍스트는 별도 vault.
- python-dotenv `.env` 0644 다른 사용자 읽음.
- 화이트리스트 너무 좁아 OCSP/CRL 도메인 차단 → TLS handshake 실패.
- macOS LaunchDaemon은 user keychain 접근 불가.

**반증/실패**: firejail `--nogroups`/`--noroot` 옵션이 nvidia-uvm 차단 (CUDA 실패). Docker Desktop 4.30.x macOS Sequoia 15와 충돌 (2025-04, 컨테이너 네트워킹).

**로컬 실행 태그**: 위 표.

## PRD 함의

- 트레이딩 시스템 = VM 격리 + read-only mount + sops+age + YubiKey master.
- 네트워크 egress 화이트리스트: `api.kis.com`, `api.alpaca.markets`, `api.anthropic.com`, OCSP/CRL.
- Hook은 turn-level guard, OS sandbox는 process-level guard — 다중 방어.
- macOS는 App Sandbox entitlement 대체 준비 (sandbox-exec deprecated).

## Sources

- Microsoft Learn Job Objects
- firejail GitHub (netblue30)
- sops GitHub (getsops/sops, CNCF graduated)
- age GitHub (FiloSottile)
