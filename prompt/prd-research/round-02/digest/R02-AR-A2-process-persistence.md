---
id: R02-AR-A2-process-persistence
round: 2
teammate: AR
axis_id: A2
axis_name: 프로세스 모델·영속 실행 (세션 영속 / daemon-service / PID lock / 휴면 복구)
canonical_axis: process-persistence
kind: digest
created_at: 2026-05-17
source_question: |
  Claude Code session 영속성·background process·NSSM/launchd LaunchDaemon/systemd service·PID lock·전원 끊김 복구.
sources:
  - NSSM 공식 docs (nssm.cc)
  - Apple launchctl(1) / systemd.service(5)
  - SQLite WAL mode docs
  - 본 환경 Bash tool `run_in_background`
linked:
  - R02-AR-full
  - R02-PI-A7-context-compaction
extracted_from: R02-AR-full
extracts_sections: ["§B 프로세스 모델 & 영속 실행"]
tradeoffs:
  - "4.A 세션 컨텍스트 풍부 vs 24h+ 세션 토큰·메모리 누수·auto-compaction"
  - "4.B service 검증 인프라 vs session 0 격리 (GUI 호출 불가)"
choices_count: 5  # session / background / daemon-service / PID lock / 복구
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  Claude Code 세션은 셸 child process — 사용자 로그오프 시 종료. tmux/screen (Unix), pwsh background job (Win) 필요.
  미체결 주문 복구 시 브로커 idempotency key 미지원이면 중복 주문 위험.
---

# R02-AR-A2: 프로세스·영속 실행

## 5 영역

| 영역 | 작동 | 한계 |
|---|---|---|
| **Claude Code session 영속** | 셸 child process, `--continue`/`/resume` | 24h+ 세션 토큰·메모리·rate-limit 누수, 환각 누적 |
| **Background process** | `Bash run_in_background: true` + Monitor tool | 세션 종료 = SIGTERM, 진정한 daemon 아님 |
| **Daemon / Service** | Win: NSSM `sc.exe`. macOS: LaunchDaemon. Linux: systemd | session 0 격리(Win) GUI 불가. macOS LaunchDaemon user keychain 접근 불가 |
| **PID lock** | `filelock`/`portalocker` cross-platform | stale PID(crash) 대응, NFS/SMB 락 신뢰성 ↓ |
| **휴면·재부팅·전원 끊김 복구** | 부팅 자동 시작 + checkpoint(`last_run.json`) 재시작 | 미체결 주문 멱등성 의존, WAL 미체크포인트 시 데이터 손실 |

## 6-field

**작동 원리**:
- Claude Code = 셸 child. context 메모리 보존, conversation.jsonl 영속.
- Background: `run_in_background` detach + notification, Monitor tool로 stream.
- Service: Win NSSM 또는 `sc.exe create`. macOS LaunchDaemon /Library/LaunchDaemons/. Linux systemd `Type=simple/forking/notify`.
- PID lock: `/var/run/foo.pid` or `%LOCALAPPDATA%`, fcntl/msvcrt locking.
- 복구: checkpoint + 시작 스크립트 "복구 모드" 분기.

**전제 조건**: Service는 관리자 권한 + service account. PID는 동일 사용자 컨텍스트 + lock 디렉토리 쓰기 권한.

**트레이드오프**:
- 4.A: 컨텍스트 풍부 → 의사결정 품질 ↑. 세션 종료 위험.
- 4.B: 세션 매번 새로 시작 → 컨텍스트 손실, 단 SOT 파일로 외부화 회피 가능. 검증된 인프라.

**한계**:
- 24h+ 세션: 토큰 누적·메모리 누수·auto-compaction. 모델이 "이미 처리했다" 환각 회귀 (Anthropic Discord 보고).
- `start /B` Windows 콘솔 닫힐 때 종료. `Start-Process -WindowStyle Hidden`은 살아남지만 stdio 캡처 불가.
- NSSM Python venv 활성화 누락 → 시작 직후 ImportError 무음 실패.
- NFS·SMB advisory lock 신뢰성 ↓.
- SQLite WAL 미체크포인트 + 정전 → 일부 거래 로그 손실.

**반증/실패**: 장시간 세션 환각 누적 보고. OneDrive sync 폴더에 SOT 두면 OneDrive가 lock 무시.

**로컬 실행 태그**: 모두 [LOCAL-OK].

## PRD 함의

- 4.A 세션은 의사결정·분석 layer (사용자 깨어있을 때).
- 4.B service가 24/7 backbone — kill-switch heartbeat, 정기 보고서, 야간 청산.
- SOT는 로컬 디스크 + atomic write + WAL checkpoint 주기.
- 미체결 주문 복구 시 client-side idempotency dedup layer 필수.

## Sources

- NSSM docs (nssm.cc)
- Apple launchctl(1) / systemd.service(5)
- SQLite WAL mode (sqlite.org/wal.html)
