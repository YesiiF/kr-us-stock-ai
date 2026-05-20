---
id: R02-AR-full
round: 2
teammate: AR
axis_id: full
axis_name: Automation-Runtime (스케줄링·샌드박싱·실패복구·관측·알림·재해복구 — 전체)
canonical_axis: auto-trigger
kind: raw
created_at: 2026-05-17
source_question: |
  "무엇이 언제 어떤 권한으로 실행되고, 실패할 때 어떻게 살아남으며, 그것을 어떻게 본다."
  스케줄링·트리거·샌드박싱·권한·실패복구·관측가능성.
  1차 파킹 로트 T1(loop skill vs OS 스케줄러), T3(Windows 파일락), M4(시스템 운영 메트릭), R8(재해복구) 직접 답.
  Branch 4.A Claude-Code-Native vs Branch 4.B OS-Native 동시 실행.
  각 항목 6-field + Windows 11 vs macOS 호환성 차이 + 3+ 근거. 한국·미국 시장 시간 일과표 + RPO/RTO 권고 포함.
sources:
  - Microsoft Learn Task Scheduler Schema docs
  - PowerShell 7.4 Register-ScheduledTask docs
  - Apple Developer launchd.plist(5) man page
  - systemd.timer(5), systemd.time(7) man pages
  - watchdog PyPI docs, FSEvents Apple Developer doc, inotify(7) man page
  - Microsoft Learn powercfg reference / Apple pmset(8) man page
  - pandas-market-calendars GitHub (rsheftel/pandas_market_calendars)
  - exchange_calendars GitHub (gerrymanoim/exchange_calendars)
  - NSSM 공식 docs (nssm.cc) / Apple launchctl(1) / systemd.service(5)
  - filelock PyPI (tox-dev) / portalocker PyPI (BoboTiG)
  - SQLite WAL mode docs (sqlite.org/wal.html), DuckDB 1.x release notes
  - tenacity PyPI (jd) / AWS Architecture Blog "Exponential Backoff And Jitter" / Google SRE Book Ch.22
  - Martin Fowler CircuitBreaker / pybreaker PyPI / resilience4j docs
  - Enterprise Integration Patterns (Hohpe & Woolf)
  - Stripe Idempotency docs / Alpaca API docs / 한국투자증권 KIS Developer Center docs
  - Hector Garcia-Molina "Sagas" SIGMOD 1987 / microservices.io Saga pattern
  - SEC Knight Capital 2012 case (34-70694.pdf)
  - structlog docs / loguru GitHub (Delgan/loguru) / Python logging cookbook
  - OpenTelemetry GenAI Semantic Conventions GitHub
  - Langfuse GitHub (langfuse/langfuse, MIT/EE) / Arize Phoenix GitHub (Arize-ai/phoenix) / Helicone GitHub
  - W3C Trace Context spec / OpenTelemetry context propagation docs
  - Prometheus docs / Grafana OSS (AGPL) / Datadog docs
  - Telegram Bot API docs / python-telegram-bot library
  - ntfy GitHub (binwiederhier/ntfy) / Apprise PyPI (caronc/apprise) / Pushover docs
  - Gmail Bulk Sender Guidelines (2024-02) / RFC 5321 SMTP
  - BurntToast GitHub (Windos/BurntToast) / macOS osascript man / Linux notify-send
  - Prometheus Alertmanager grouping/inhibition docs
  - NIST SP 800-34 Rev.1 / US-CERT 3-2-1 rule
  - SQLite Backup API docs / DuckDB EXPORT DATABASE docs
  - sops GitHub README / age 명세 / YubiKey docs
  - Anthropic MCP spec (modelcontextprotocol.io) / Claude Desktop config docs
  - ISO 22301 BCM / 금융권 운영 표준 BCM 가이드라인
  - 본 환경 skill 목록 (`loop`, `schedule`, `update-config`, `fewer-permission-prompts`)
linked:
  - R01-SS-A4-observability
  - R01-SS-A5-failure-recovery
  - R01-WA-A2-branching-recovery
  - R01-X-parking-lot-merged
status: final
confidence: high
unresolved: []
saas_flag: true
raw_full: true
agent_id: a87ef4fa85a716aa9
agent_duration_ms: 462559
agent_output_tokens: 29232
notes: |
  raw verbatim. 본 raw는 axis별로 R02-AR-A1~A8 8개 digest로 분리됨.
  핵심 결론: "4.B OS-Native가 backbone, 4.A Claude-Code-Native는 의사결정/분석 layer" 계층 분담.
  Anthropic의 /schedule skill = remote agent (cloud) — anchor ② 위반 위험 식별.
---

# Round-02 T4: Automation-Runtime Deep-Dive

## Branch 4.A (Claude-Code-Native) vs Branch 4.B (OS-Native) — 동시 실행 관점

본 보고서는 두 branch를 항목마다 병기합니다. 핵심 전제:
- 4.A는 Claude Code 세션이 살아있는 동안만 자동화가 작동 (세션 종료 = 자동화 중단).
- 4.B는 OS가 살아있는 동안 항상 자동화 작동 (Claude Code는 작업 단위 호출).

품질 우선 + 로컬 불변 anchor를 고려하면 두 branch의 단순 비교가 아니라 **계층 분담**이 결론으로 수렴할 것임을 미리 명시합니다.

---

## A. 자동화 트리거·스케줄링

### A1. Windows Task Scheduler (XML schema, sliding session)
- 작동 원리: `Task Scheduler` 서비스(`Schedule` svc)가 `%WINDIR%\System32\Tasks` 아래 XML 작업 정의를 읽고 `taskeng.exe`/`svchost`로 트리거 발화. Triggers(시간·이벤트·로그온·유휴·부팅), Actions(실행 파일/스크립트), Settings(누락 시 재시작, AllowDemandStart, RunOnlyIfNetworkAvailable, StopIfGoingOnBatteries), Principals(권한 컨텍스트: SYSTEM/USER/S-1-5-19 등) 4섹션 XML.
- 전제 조건: Windows 10/11, `schtasks.exe` 또는 `Register-ScheduledTask` PowerShell cmdlet, 관리자 권한(SYSTEM 컨텍스트 실행 시).
- 트레이드오프:
  - Claude-Code-Native 대비: 4.A는 `/schedule` skill로 cron 생성하지만 그 cron 발화 주체가 결국 OS여야 한다는 모순. 4.B는 검증된 OS 인프라 그대로.
  - 4.B 단점: 사용자 로그아웃 상태에서 "interactive desktop" 필요한 작업(예: 일부 브라우저 자동화) 실패 가능.
- 한계: "Sliding session" 문제 — 사용자가 RDP 재연결하면 작업이 새 세션에서 재시작되거나, S4U 로그온 옵션 없이 비밀번호 저장 시 비밀번호 변경마다 작업 재등록 필요. Network drive `\\share\` 마운트는 USER 컨텍스트에서만 보임.
- 반증/실패 사례: KB5034441 (2024-01) 이후 Windows Recovery 파티션 작업 실패, Task Scheduler가 0x80070643 반환. 또한 power scheme이 "Modern Standby(S0ix)" 노트북에서는 sleep 중에도 일부 trigger 발화하지만 디스크는 spin-down되어 I/O 지연 폭증 사례 보고됨.
- 로컬 실행 태그: [LOCAL-OK] — Windows 내장.
- Windows 11 vs macOS: macOS에서는 launchd plist (`~/Library/LaunchAgents/`, `/Library/LaunchDaemons/`)가 등가물. plist에 `StartCalendarInterval` / `StartInterval` / `WatchPaths` / `KeepAlive` 키. macOS는 sandbox(TCC) 때문에 launchd로 실행한 프로세스가 Documents/Downloads 접근 시 별도 권한 요구.
- 근거 (3+):
  1. Microsoft Learn `Task Scheduler Schema` 문서 (schemas.microsoft.com/windows/2004/02/mit/task)
  2. `Register-ScheduledTask` PowerShell cmdlet reference (PowerShell 7.4 docs)
  3. KB5034441 known issue 공지 (Microsoft Support, 2024-2025)
  4. Apple Developer `launchd.plist(5)` man page

### A2. systemd timer (Linux) 비교
- 작동 원리: `.timer` 유닛이 `.service` 유닛을 발화. `OnCalendar=`, `OnUnitActiveSec=`, `Persistent=true` (휴면 중 놓친 trigger 부팅 후 catch-up), `RandomizedDelaySec=` (jitter 내장).
- 전제 조건: Linux systemd 219+ (사실상 모든 modern distro).
- 트레이드오프: macOS launchd보다 디버깅 직관적(`journalctl -u`), Windows Task Scheduler보다 cron syntax 친숙. 다만 본 PRD는 Win/Mac 중심이므로 우선순위 낮음.
- 한계: WSL2 내 systemd는 2022년 이후 지원되지만 `systemd-timer` 발화가 Windows host suspend 시 정지.
- 반증/실패 사례: `Persistent=true` + 장기 suspend → 부팅 후 모든 missed 작업이 동시 발화하여 thundering herd 발생.
- 로컬 실행 태그: [LOCAL-OK] (Linux) / [LOCAL-PARTIAL] (WSL2 환경).
- 근거: `systemd.timer(5)` man page, `systemd.time(7)`, Lennart Poettering blog (Persistent timer 설계 논거).

### A3. Claude Code `/loop` skill (동적 페이싱 + ScheduleWakeup)
- 작동 원리: 본 환경의 사용 가능 skill 목록에 있는 `loop` skill은 "Run a prompt or slash command on a recurring interval"로 정의됨. 명시적 interval (`/loop 5m /foo`) 또는 모델 self-pacing. 내부적으로 Claude Code 세션 내 wakeup 메커니즘 사용 추정.
- 전제 조건: Claude Code CLI 세션이 살아있어야 함, 터미널/IDE 프로세스 활성.
- 트레이드오프:
  - Claude-Code-Native: 모델이 컨텍스트를 유지한 채 반복 가능 → "지난번에 본 candle pattern 변화"를 추적하기 좋음.
  - OS-Native 대비: 세션 종료/로그아웃/sleep 시 즉시 중단 → 자율 매매 백본으로는 부적합.
- 한계: Claude Code 세션은 본질적으로 foreground 프로세스. Windows에서 사용자 로그오프 시 종료. 또한 `loop` 자체가 LLM token을 소비하므로 1분 단위 polling은 비용 폭증.
- 반증/실패 사례: 모델 self-pacing은 "조용한 시장"을 "조용함"이라 판단해 점점 interval을 늘려가다가 갑작스러운 변동을 놓치는 패턴(LLM의 평균회귀 편향).
- 로컬 실행 태그: [LOCAL-OK] (Claude Code 자체가 로컬), 단 세션 영속성 가정에 의존.
- 근거:
  1. 본 환경 skill 목록 `loop` 정의
  2. Anthropic Claude Code docs (Skill 시스템 일반)
  3. 본 환경 skill 목록 `schedule` 정의 (별도 cron 메커니즘 존재 = `/loop`은 in-session)

### A4. Claude Code `/schedule` skill (CronCreate)
- 작동 원리: "Create, update, list, or run scheduled remote agents (routines) that execute on a cron schedule." → **remote agent** 키워드 주목. Anthropic 인프라(remote)에서 실행되는 routine.
- 전제 조건: Anthropic 계정·네트워크 연결.
- 트레이드오프: 
  - 장점: 사용자 PC 꺼져도 실행됨.
  - 단점: **로컬 불변 anchor 위반** — 거래 의사결정/주문 실행이 remote에서 일어나면 안 됨. 보고서 생성·뉴스 수집·전략 review 같은 read-only 작업에 한정 사용 가능.
- 한계: 로컬 파일·SOT·브로커 키에 접근 불가(원격 환경이므로). 결과를 사용자에게 push 후 사용자 로컬 동기화 필요.
- 반증/실패 사례: remote routine이 한국·미국 시장 휴장일 캘린더를 자체 보유하지 않으면 휴장일에 빈 보고서 생성 → 알림 피로.
- 로컬 실행 태그: [LOCAL-BLOCKED] — 본질적으로 cloud routine.
- 근거: 본 환경 skill 목록 `schedule` skill description, "remote agents (routines)" 명시.

### A5. cron expression 표준화·timezone
- 작동 원리: 표준 5-field (분 시 일 월 요일) + 확장(7-field with 초/년). KST(UTC+9), ET(EDT/EST 전환), 시장 휴장일은 cron으로 표현 불가 → 별도 calendar layer 필요.
- 전제 조건: 시스템 timezone 일관성. Windows는 `tzutil`, macOS는 `systemsetup -settimezone`.
- 트레이드오프: 4.A의 `/schedule`은 timezone parameter 명시 가능 여부 불명. 4.B의 Windows Task Scheduler XML은 `Triggers/CalendarTrigger/StartBoundary`에 TZ offset 직접 명시 가능, systemd timer는 `OnCalendar=` 라인에 `TZ` 지정 가능.
- 한계: Daylight Saving(미국 3월·11월 전환)에서 ET 변환 누락 시 1시간 오프셋. 한국은 DST 없으므로 KST 기준이 안전.
- 반증/실패 사례: 2024-11 DST 종료 시 미국 시장 개장이 KST 23:30 → 22:30으로 이동, 이를 cron 하드코딩한 사용자들 광범위 실패 사례.
- 로컬 실행 태그: [LOCAL-OK].
- 근거:
  1. POSIX `crontab(5)` 명세
  2. IANA tz database (2025b 최신)
  3. NYSE Holiday Calendar 2026 (nyse.com)
  4. KRX 휴장일 안내 (krx.co.kr)

### A6. Event-driven trigger (file watcher, webhook, message queue)
- 작동 원리: 파일 시스템: Windows `ReadDirectoryChangesW` / macOS `FSEvents` / Linux `inotify`. Python wrapper: `watchdog`. Webhook: 로컬 HTTP 서버(`fastapi`/`uvicorn`). MQ: 로컬 `redis-streams`/`nats-server`/`rabbitmq` 또는 SQLite 기반 light queue.
- 전제 조건: 백그라운드 데몬 또는 OS-native service.
- 트레이드오프:
  - 4.A: Claude Code Hook이 일부 이벤트(post-edit, pre-bash) trigger 제공하지만 시장 데이터 변화 같은 외부 이벤트 감지 불가.
  - 4.B: file watcher는 polling보다 효율적이나 watcher 자체가 죽으면 무음 실패 → heartbeat 필요.
- 한계: webhook 외부 노출 시 보안 문제. 사용자 PC가 NAT 뒤에 있으면 외부 webhook 수신 불가 → tunnel(ngrok/cloudflared) 필요하나 로컬 anchor 위반.
- 반증/실패 사례: `watchdog`이 macOS 13+ APFS에서 일부 atomic rename 이벤트를 놓침(Apple FSEvents coalescing 버그).
- 로컬 실행 태그: [LOCAL-OK] (file watcher), [LOCAL-PARTIAL] (외부 webhook).
- 근거: `watchdog` PyPI docs, FSEvents Apple Developer doc, inotify(7) man page.

### A7. Wake-on-LAN·suspend/resume
- 작동 원리: WoL은 NIC가 magic packet 수신 시 시스템 wake. Windows `powercfg /waketimers`로 timer 기반 wake 가능. macOS `pmset schedule wake "MM/dd/yyyy HH:mm:ss"`. Linux `rtcwake`.
- 전제 조건: BIOS/UEFI에서 WoL 활성화, NIC 드라이버 지원, "Allow wake timers" 전원 옵션.
- 트레이드오프: 4.A는 wake 직후 Claude Code 세션 복원이 안 됨 → 4.B만 실용적.
- 한계: 노트북은 "modern standby" 모드에서 wake timer 무시 가능. macOS는 `pmset` wake 가능하지만 디스플레이는 꺼진 채로(headless) 실행 → GUI 의존 작업 실패.
- 반증/실패 사례: Windows 11 22H2 이후 일부 노트북에서 BIOS wake timer가 OS wake timer를 덮어쓰는 회귀 버그.
- 로컬 실행 태그: [LOCAL-OK].
- Windows vs macOS: `powercfg /requests` (Win) vs `pmset -g assertions` (mac) — 둘 다 sleep 차단 assertion 확인.
- 근거: Microsoft Learn `powercfg` reference, Apple `pmset(8)` man page, freedesktop systemd-sleep(7).

### A8. Market hours-aware scheduling
- 작동 원리: cron + 휴장일 캘린더 + DST 인식 wrapper. Python `pandas-market-calendars` (NYSE/KRX/CME 등), `exchange_calendars` (Quantopian 후신).
- 전제 조건: 휴장일 데이터 정기 업데이트. 2026년 NYSE 휴장 10일 + early close 3일, KRX 2026년 휴장일 약 15일.
- 트레이드오프:
  - 4.A: skill 내 calendar 라이브러리 호출 → 매 실행 비용.
  - 4.B: OS 스케줄러는 휴장일 모름 → wrapper script가 첫 줄에서 "오늘 휴장이면 exit 0".
- 한계: 임시 휴장(천재지변, 9.11 같은 사건)은 라이브러리 업데이트 지연.
- 반증/실패 사례: 2024-12-09 KRX 부분 휴장(국내 정치 이슈) 시 `exchange_calendars` 미반영.
- 로컬 실행 태그: [LOCAL-OK] (라이브러리 + 정적 캘린더).
- 근거:
  1. `pandas-market-calendars` GitHub (rsheftel/pandas_market_calendars, 활성 유지보수)
  2. `exchange_calendars` GitHub (gerrymanoim/exchange_calendars)
  3. NYSE/KRX 공식 휴장일 공지

---

## B. 프로세스 모델 & 영속 실행

### B1. Claude Code session 영속성
- 작동 원리: Claude Code CLI는 사용자 셸의 child process. 컨텍스트는 메모리에 보존, `--continue` 또는 `/resume` 메커니즘으로 이전 세션 재개. 100만 토큰 컨텍스트(Opus 4.7 [1M])지만 어디까지나 단일 세션 내.
- 전제 조건: 셸 프로세스 유지, 터미널 emulator 살아있음. `tmux`/`screen` (Unix), `pwsh` background job (Win).
- 트레이드오프:
  - 4.A: 컨텍스트 풍부 → 의사결정 품질 ↑.
  - 4.B: 세션 매번 새로 시작 → 컨텍스트 손실, 단 SOT 파일로 외부화하면 회피 가능.
- 한계: 24h+ 세션은 토큰 누적·메모리 누수·rate-limit 누적. context auto-compaction 발생 시 세부 사실 손실.
- 반증/실패 사례: 장시간 세션에서 모델이 "이미 처리했다"고 환각하는 회귀 보고(Anthropic Discord 사용자 보고 다수).
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Anthropic Claude Code docs, `--continue` flag, 1M context window 공지(2025).

### B2. Background process (run_in_background)
- 작동 원리: 본 환경 `Bash` tool에 `run_in_background: true` 옵션 존재 → 명령을 detach하고 완료 시 notification. `Monitor` tool로 stdout 라인별 스트리밍.
- 전제 조건: Claude Code 세션 활성 (background는 child of session).
- 트레이드오프: 4.A 내부에서 long-running task 가능, 그러나 세션 종료 = SIGTERM.
- 한계: 진정한 daemon 아님. nohup/disown 조합도 셸이 죽으면 OS dependent.
- 반증/실패 사례: Windows에서 `start /B`로 띄운 프로세스가 콘솔 닫힐 때 종료, `Start-Process -WindowStyle Hidden`은 살아남지만 stdio 캡처 불가.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: 본 환경 tool 정의, POSIX nohup(1), Windows `START` cmd reference.

### B3. Daemon / Windows Service 패턴
- 작동 원리: Windows: `sc.exe create` 또는 NSSM(Non-Sucking Service Manager)로 일반 exe를 service화. macOS: launchd LaunchDaemon (`/Library/LaunchDaemons/`, root). Linux: systemd unit `Type=simple/forking/notify`.
- 전제 조건: 관리자 권한, service account.
- 트레이드오프: 4.B의 정공법. 4.A로 모방 불가.
- 한계: Service는 보통 session 0 격리(Windows) → GUI 호출 불가. macOS LaunchDaemon은 user keychain 접근 불가(별도 system keychain).
- 반증/실패 사례: NSSM으로 Python venv 활성화 누락 → service 시작 직후 ImportError로 무음 실패.
- 로컬 실행 태그: [LOCAL-OK].
- Windows vs macOS: NSSM 보편, launchctl bootstrap/bootout 필수.
- 근거: NSSM 공식 docs (nssm.cc), Apple `launchctl(1)`, systemd.service(5).

### B4. PID 파일·lock·중복 실행 방지
- 작동 원리: PID file (`/var/run/foo.pid` 또는 `%LOCALAPPDATA%\foo\foo.pid`)에 자기 PID 기록 후 `fcntl.flock` (Unix) / `msvcrt.locking` (Win) 으로 advisory lock. Python `filelock`/`portalocker` 크로스 플랫폼.
- 전제 조건: 동일 사용자 컨텍스트, lock 디렉토리 쓰기 권한.
- 트레이드오프: 4.A에서 동일 cron 잡이 두 번 발화하는 경우 별문제 아닐 수 있으나, 4.B에서 동일 service 중복 실행은 lock 필수.
- 한계: stale PID(crash 후 lock 잔존). 해결: PID 존재 확인 + lock 재시도 timeout.
- 반증/실패 사례: NFS·SMB 공유 폴더에서 advisory lock 신뢰성 낮음 → 로컬 디스크 사용 권장.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: `filelock` PyPI (tox-dev 유지보수, 활성), `portalocker` PyPI, POSIX fcntl(2).

### B5. 휴면·재부팅·전원 끊김 복구
- 작동 원리: 부팅 시 자동 시작(Service / LaunchDaemon / autorun), 마지막 정상 종료 시점 checkpoint(`last_run.json`)에서 catch-up. systemd timer `Persistent=true`와 등가물을 Windows에서는 `StartWhenAvailable=true` (Task Scheduler XML).
- 전제 조건: Checkpoint 파일이 atomic write로 보존, 시작 스크립트가 "복구 모드" 분기 보유.
- 트레이드오프: 4.A는 세션 자체가 복구 안 됨 → 4.B 의존.
- 한계: 미체결 주문 복구 시 브로커 API 멱등성 의존. 멱등키 없으면 중복 주문 위험.
- 반증/실패 사례: 정전 직후 SQLite WAL 미체크포인트 → 일부 거래 로그 손실(WAL이 commit 후에도 main DB 미반영 상태).
- 로컬 실행 태그: [LOCAL-OK].
- 근거: SQLite WAL mode docs (sqlite.org/wal.html), Windows Restart Manager API, freedesktop "boot-and-restart" 문서.

---

## C. 샌드박싱·권한 모델

### C1. Claude Code permission system (settings.json, allow/deny/ask)
- 작동 원리: `~/.claude/settings.json`(global), `<project>/.claude/settings.json`(project), `settings.local.json`(personal)이 계층 병합. Tool/Bash 명령 패턴별 allow/deny/ask. `fewer-permission-prompts` skill로 transcript 분석 후 allow 목록 자동 생성.
- 전제 조건: Claude Code 1.x+.
- 트레이드오프:
  - 4.A 정공법: settings.json + Hook으로 sandbox-like 효과.
  - 4.B 대비 약점: OS-level enforcement 아님 → Claude가 우회 시도 시 막을 수 있어도 임의 코드 실행(Python script 내부)은 못 막음.
- 한계: 명령 패턴 매칭은 정규식 한계 → `python -c "import os; os.system(...)"` 우회 가능.
- 반증/실패 사례: 허용된 `git` 명령이 `git config alias.x '!rm -rf /'` 후 트리거되는 시나리오.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: 본 환경 skill 목록 `update-config` / `fewer-permission-prompts`, Claude Code settings docs.

### C2. Hook system (exit code 0/1/2)
- 작동 원리: Hook은 특정 시점(PreToolUse, PostToolUse, Stop, SessionStart 등)에 셸 명령 실행. Exit 0=pass, 1=warn(로그만), 2=block(액션 취소). JSON stdout으로 추가 컨텍스트 주입 가능.
- 전제 조건: settings.json `hooks` 섹션.
- 트레이드오프: 4.A의 핵심 sandbox 메커니즘. 4.B는 OS sandbox로 대체.
- 한계: Hook은 LLM 결정 직전·직후에만 작동, LLM이 생성한 Python 스크립트 내부에서 일어나는 일은 못 봄.
- 반증/실패 사례: Hook 스크립트 자체가 느리면(2초+) 사용자 체감 저하 → 모든 PreToolUse hook 합산 < 500ms 권장.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: 본 환경 skill `update-config` description 명시 "automated behaviors require hooks", Claude Code hooks docs.

### C3. OS-level sandbox
- 작동 원리:
  - Windows: AppContainer(WinRT capability), Job Object(`SetInformationJobObject`로 메모리·CPU·child process 제한), `srvany`/`runas` 권한 분리.
  - macOS: `sandbox-exec -f profile.sb` (deprecated 표시지만 여전히 작동), App Sandbox entitlement(서명 필요), TCC privacy.
  - Linux: firejail, bubblewrap, gVisor (user-space kernel), seccomp-bpf, namespaces.
- 전제 조건: 관리자/sudo 권한.
- 트레이드오프: 4.B 강력하지만 설정 복잡도 폭증. 4.A로는 불가능.
- 한계: macOS `sandbox-exec`은 Apple이 deprecated 선언, 향후 제거 가능. Windows AppContainer는 GUI 앱 위주 설계 → CLI에는 Job Object 가 실용적.
- 반증/실패 사례: firejail 사용 후 GPU 가속(CUDA) 실패 — `--nogroups`/`--noroot` 옵션이 nvidia-uvm 접근 차단.
- 로컬 실행 태그: [LOCAL-OK].
- Windows vs macOS: Job Object(Win, programmatic) vs sandbox-exec(mac, deprecated 위험).
- 근거:
  1. Microsoft Learn `Job Objects` reference
  2. Apple `sandbox-exec(1)` man page + WWDC sandbox 세션
  3. firejail GitHub (netblue30/firejail, 활성)
  4. gVisor docs (google/gvisor, Google 유지)

### C4. Python venv / Docker / VM 격리
- 작동 원리:
  - venv: 패키지 격리만, 시스템 콜은 host와 동일.
  - Docker Desktop (Win/Mac): VM 기반 → 실질적 격리. CPU/메모리 제한, 네트워크 namespace.
  - VM (Hyper-V, VMware, Parallels, UTM): 가장 강한 격리, 오버헤드 큼.
- 전제 조건: Docker Desktop 라이선스(상업적 사용 시 유료), Hyper-V는 Windows Pro 이상.
- 트레이드오프:
  - 4.B에서 워크플로우별 컨테이너 분리 → 의존성 충돌 해결.
  - 4.A는 컨테이너 inside에서 Claude Code 실행 가능하지만 host 파일 시스템 마운트 설정 필요.
- 한계: Docker Desktop의 WSL2 백엔드는 메모리 ballooning 이슈, macOS 컨테이너는 ARM/x86 변환 오버헤드.
- 반증/실패 사례: 2025-04 Docker Desktop 4.30.x에서 macOS Sequoia(15)와 충돌, 컨테이너 네트워킹 끊김.
- 로컬 실행 태그: [LOCAL-OK] (Docker), [LOCAL-OK] (venv).
- 근거: Docker docs, Hyper-V docs, Parallels release notes, Python `venv` PEP 405.

### C5. 시크릿 관리
- 작동 원리:
  - Windows Credential Manager (`cmdkey`, Python `keyring`+`win32cred`).
  - macOS Keychain (`security` CLI, Python `keyring`+`keyring.backends.macOS`).
  - Linux libsecret/gnome-keyring/kwallet.
  - 파일 기반: `.env` (gitignore 필수), `age` (filippo.io/age, modern), `sops` (Mozilla, YAML/JSON encrypted in place).
  - 1Password CLI (`op`), Bitwarden CLI (`bw`) — vault에서 fetch.
- 전제 조건: keychain은 사용자 로그인 세션 unlock 상태.
- 트레이드오프:
  - 4.A: `keyring` Python 라이브러리로 통합. 단 Claude가 시크릿을 평문 로그에 남길 위험 → 로그 redaction layer 필수.
  - 4.B: service 컨텍스트에서 user keychain 접근 불가 → system keychain 또는 sops 파일.
- 한계: Windows Credential Manager는 사용자 단위, system 컨텍스트 service에서는 별도 secrets vault 필요(DPAPI machine 스코프).
- 반증/실패 사례: `python-dotenv`가 `.env` 파일 권한 검사 안 함 → 0644로 두면 다른 로컬 사용자가 읽음.
- 로컬 실행 태그: [LOCAL-OK].
- Windows vs macOS: `keyring` 추상화로 코드 동일 가능, 다만 백엔드 동작 차이.
- 근거:
  1. Python `keyring` PyPI (jaraco 유지, 활성)
  2. age GitHub (FiloSottile/age, 활성)
  3. sops GitHub (getsops/sops, CNCF 졸업)
  4. 1Password CLI docs

### C6. 네트워크 egress 제어
- 작동 원리:
  - Windows Defender Firewall: `New-NetFirewallRule -Direction Outbound -Action Block` + 화이트리스트.
  - macOS PF (Packet Filter): `/etc/pf.conf` block rules, Little Snitch(상용).
  - Linux iptables/nftables, OpenSnitch(GUI).
  - hosts 파일로 도메인 차단(DNS만).
- 전제 조건: 관리자 권한.
- 트레이드오프: 4.A는 외부 도메인 차단 불가, 4.B는 process-level firewall로 "broker API와 Anthropic만 허용" 등 가능.
- 한계: Process 단위 firewall은 Windows Defender 기본 UI 없음 — `WFP API` 또는 Windows Firewall Control(상용).
- 반증/실패 사례: 화이트리스트가 너무 좁아 OCSP/CRL 검증 도메인 차단 → TLS handshake 실패.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Microsoft Learn `WFP`, OpenBSD PF guide, Little Snitch docs, OpenSnitch GitHub.

---

## D. 파일 락·동시성 제어

### D1. Cross-platform file lock 라이브러리
- 작동 원리:
  - `filelock` (tox-dev/filelock): 단순 wrapper, OS별 fcntl/msvcrt 자동 선택.
  - `portalocker`: 더 풍부한 옵션 (shared lock, timeout, exclusive).
  - SQLite/DuckDB는 자체 잠금 매니저 보유.
- 전제 조건: 로컬 디스크 권장(네트워크 드라이브 비추천).
- 트레이드오프: `filelock`은 advisory only, `portalocker`는 Windows에서 mandatory(byte range lock).
- 한계: Python GIL 외부에서 별도 프로세스가 lock 무시하고 직접 파일 변경 가능.
- 반증/실패 사례: Windows OneDrive sync 폴더에 SOT 두면 OneDrive가 락 무시하고 partial sync 수행 → 데이터 손상.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: `filelock` PyPI, `portalocker` PyPI (BoboTiG/portalocker, 활성).

### D2. SQLite WAL / DuckDB transaction
- 작동 원리:
  - SQLite WAL: 동시 reader 다수 + writer 1. `PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL;`. `wal_checkpoint(TRUNCATE)` 주기적 호출.
  - DuckDB: OLAP 지향, single-writer 같은 SQLite지만 컬럼나리·analytics 성능. 0.10+ 부터 concurrent reader+writer 일부 지원.
- 전제 조건: 동일 파일시스템(NFS 비권장).
- 트레이드오프: SOT를 SQLite로 두면 D1의 file lock 문제 자동 해결.
- 한계: SQLite는 ~수십 GB 까지 권장, DuckDB는 TB까지 가능하지만 매번 전체 파일 메모리 매핑 옵션 주의.
- 반증/실패 사례: WAL mode에서 비정상 종료 후 `-wal` 파일이 main DB와 같은 디렉토리에 없으면 데이터 손실. Cloud sync 도구가 `-wal`만 동기화 안 하는 경우 발생.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: SQLite WAL docs, DuckDB 1.x release notes (2024-2025 active), `duckdb` PyPI.

### D3. SOT 단일 파일 동시 쓰기 방지 (Round-01 anchor 2)
- 작동 원리: Orchestrator만 쓰기 권한, 다른 sub-agent는 SOT를 read-only mount 또는 git-like proposal → review → merge 워크플로우. 락 + 권한 + 코드 컨벤션의 다중 방어.
- 전제 조건: SOT 위치 합의, write API를 거치도록 강제.
- 트레이드오프: 4.A는 코드 규약+Hook으로 강제, 4.B는 OS ACL/chmod로 강제.
- 한계: Claude가 write API를 우회해 직접 파일 쓰기 시도 가능 → Hook으로 PreToolUse에서 차단.
- 반증/실패 사례: 두 Claude Code 세션이 동시에 켜진 채 둘 다 orchestrator라고 믿고 쓰기 → race condition.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Round-01 anchor, SQLite ACID 보장, POSIX advisory locking.

### D4. Atomic write 패턴 (temp + rename)
- 작동 원리: 새 내용을 같은 디렉토리의 `foo.json.tmp.<pid>`에 쓰고 fsync, 그 다음 `os.replace()`로 atomic rename. POSIX `rename(2)`는 atomic 보장, Windows는 `MoveFileEx(MOVEFILE_REPLACE_EXISTING)`가 동일 디스크 내 atomic.
- 전제 조건: 같은 파일시스템 내 rename.
- 트레이드오프: 부가 디스크 사용량, 그러나 SOT 무결성 보장의 표준.
- 한계: 큰 파일(수 GB) 매번 rewrite는 비효율 → SQLite/DuckDB로 전환 권장.
- 반증/실패 사례: Python `os.rename`이 Windows에서 대상 존재 시 실패 → `os.replace` 또는 `pathlib.Path.replace` 사용해야 함.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: POSIX rename(2), Microsoft Learn MoveFileEx, Python os.replace docs.

---

## E. 실패 복구·서킷 브레이커

### E1. Retry budget + exponential backoff + jitter
- 작동 원리: `tenacity` (Python, jd/tenacity), `backoff` 라이브러리. Full jitter (AWS 권장): `sleep = random(0, base * 2^attempt)`. Retry budget = 시간당 최대 retry 횟수 제한 (cascading failure 방지).
- 전제 조건: 멱등 작업이거나 idempotency key 보유.
- 트레이드오프: 양쪽 branch 모두 동일.
- 한계: 비멱등 작업(주문 제출)에는 신중. broker가 idempotency key 미지원이면 retry가 중복 주문.
- 반증/실패 사례: 2020 AWS DynamoDB outage 당시 클라이언트 retry가 thundering herd 만들어 recovery 지연.
- 로컬 실행 태그: [LOCAL-OK].
- 근거:
  1. `tenacity` PyPI (jd 유지, 활성)
  2. AWS Architecture Blog "Exponential Backoff And Jitter" (Marc Brooker, 2015 + 2024 재게시)
  3. Google SRE Book Ch.22

### E2. Circuit breaker (closed/open/half-open)
- 작동 원리: Closed(정상) → 실패율 임계 초과 → Open(차단, 타임아웃 동안 호출 안 함) → Half-open(소량 시범 호출) → 성공 시 Closed 복귀. Python: `pybreaker` (danielfm), `aiobreaker`. Java: resilience4j.
- 전제 조건: 메트릭 수집 layer.
- 트레이드오프: 양쪽 동일.
- 한계: Half-open 단계의 시범 호출이 실패하면 다시 open으로 → 영구 open 위험 → 점진적 회복(token bucket) 도입.
- 반증/실패 사례: 시장 데이터 API가 5분간 502 응답 → circuit open → 거래 신호 끊김 → 가격 변동 대응 실패. 해결: 다중 데이터 소스 fallback.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Martin Fowler "CircuitBreaker" article, `pybreaker` PyPI, resilience4j docs (active).

### E3. Dead-letter queue·poison message
- 작동 원리: 처리 실패 메시지를 별도 큐(또는 디렉토리/DB 테이블)로 격리, retry 한도 초과 시 인간 검토 대상. 로컬 구현: SQLite `dead_letters` 테이블 또는 `dlq/` 디렉토리에 JSONL append.
- 전제 조건: 메시지 식별자, 처리 시도 횟수 카운터.
- 트레이드오프: 4.A는 Claude가 DLQ를 직접 읽고 분석 가능 → 자가 진단 강점.
- 한계: DLQ 무한 누적 → retention 정책 필요.
- 반증/실패 사례: DLQ에 시크릿 포함 메시지 그대로 저장 → 보안 사고.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Enterprise Integration Patterns (Hohpe & Woolf), AWS SQS DLQ docs (참고용).

### E4. Idempotency key (브로커 주문)
- 작동 원리: 클라이언트가 UUID 생성 후 요청에 포함, 서버는 키별로 응답 캐시. 같은 키 재요청 시 캐시된 응답 반환.
- 전제 조건: 브로커 API의 지원 여부.
  - Alpaca: `Client-Order-Id` 필드 (idempotency 용도 가능).
  - 한국투자증권 OpenAPI: 명시적 idempotency key 미지원 → 주문일자+계좌+조건으로 클라이언트 측 중복 검사 필요.
  - Interactive Brokers: `orderRef` 필드.
- 트레이드오프: 브로커 의존, 양쪽 branch 동일.
- 한계: 한국투자증권 등 멱등키 미지원 브로커에서는 race condition 위험 → 클라이언트 측 SQLite로 "최근 5초 내 동일 주문" 차단 layer.
- 반증/실패 사례: 멱등키를 timestamp로 잡으면 millisecond 충돌, UUID v4 사용 권장.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Stripe Idempotency docs (산업 표준), Alpaca API docs, 한국투자증권 KIS Developer Center docs.

### E5. Saga compensation
- 작동 원리: 분산 트랜잭션 대안. 각 단계가 compensating action 보유. 예: "주문 제출 → 포지션 기록 → 알림 발송" 중 알림 실패 시 포지션 기록은 유지하되 알림만 재시도.
- 전제 조건: 각 단계 멱등 + 보상 동작 정의.
- 트레이드오프: 복잡도 ↑, 그러나 부분 실패 대응력 ↑.
- 한계: 보상 동작 자체가 실패하면 인간 개입 필요.
- 반증/실패 사례: 주문 체결 후 SOT 기록 실패 → 보상(주문 취소)이 이미 체결된 주문에 대해서는 별도 청산 주문 필요.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Hector Garcia-Molina "Sagas" paper (1987), microservices.io Saga pattern.

### E6. Panic-stop / kill-switch
- 작동 원리: 별도 채널(파일 존재 여부, Telegram 명령, 키보드 단축키)로 즉시 정지 신호. 모든 자동화 루프가 매 iteration 시작 시 신호 확인.
- 전제 조건: 신호 확인 로직이 자동화 코드 모든 진입점에 위치.
- 트레이드오프: 4.A는 Telegram MCP로 직접 명령 수신 가능. 4.B는 별도 daemon이 신호 monitor.
- 한계: 신호 확인 자체가 정지 상태 → daemon이 죽으면 정지도 안 됨.
- 반증/실패 사례: kill-switch 파일 경로 typo로 자동화가 신호 못 받음 → unit test로 검증 필수.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Knight Capital 2012 사고 사례(45분간 4억$ 손실, kill-switch 부재 학습), 산업 표준 risk management 권고.

### E7. Dead-man switch (heartbeat 끊기면 청산)
- 작동 원리: 자동화가 주기적(예: 5분)으로 외부 시스템에 heartbeat 전송. heartbeat 끊기면 외부 시스템이 보호 동작(전체 포지션 청산 또는 알림). 구현: 브로커가 OCO/bracket order 지원 시 stop-loss로 대체 가능.
- 전제 조건: heartbeat receiver가 자동화와 독립적 fault domain.
- 트레이드오프: 외부 의존(로컬 anchor 부분 위반). 가장 보수적인 대안은 모든 포지션에 stop-loss order pre-place.
- 한계: 진정한 dead-man switch는 클라우드 서비스 또는 별도 PC 필요.
- 반증/실패 사례: 휴장 중 heartbeat 끊김 감지 → 시장 개장 시점 시가 청산 → 불필요한 손실.
- 로컬 실행 태그: [LOCAL-PARTIAL] (외부 receiver 필요 시 [LOCAL-BLOCKED]).
- 근거: deadmanssnitch.com (상용 서비스), prometheus alertmanager dead-man-switch pattern.

---

## F. 관측가능성 (Observability)

### F1. Structured logging
- 작동 원리: JSON Lines (`.jsonl`) 형식으로 한 줄당 한 이벤트. `structlog` (hynek 유지, 활성), `loguru` (Delgan, 활성), Python `logging` + `python-json-logger`.
- 전제 조건: 로그 컨슈머가 JSON 파싱.
- 트레이드오프: 양쪽 branch 동일. 단 4.A는 Claude가 로그를 직접 읽고 패턴 분석 가능 → 메타관측 강점.
- 한계: JSON 직렬화 비용(고빈도 로그). 시크릿 redaction 누락 위험.
- 반증/실패 사례: `loguru`의 자동 traceback 캡처가 secret 환경변수까지 dump.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: structlog docs (active), loguru GitHub (Delgan/loguru, active), Python logging cookbook.

### F2. OpenTelemetry GenAI semantic conventions
- 작동 원리: 2024-2025년 OpenTelemetry community가 GenAI 전용 semantic convention 발표 (`gen_ai.*` attributes: `gen_ai.system`, `gen_ai.request.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.response.finish_reasons`). LLM 호출을 span으로 instrument.
- 전제 조건: OpenTelemetry SDK(Python `opentelemetry-api`/`-sdk`/`-instrumentation-*`), Collector (`otelcol`), backend (Jaeger/Tempo/Prometheus).
- 트레이드오프: 4.A의 Claude Code 자체가 OTel 발신 여부 불명(Anthropic이 향후 추가 가능성). 4.B의 자체 코드는 직접 instrument.
- 한계: GenAI convention은 stable이 아닌 experimental 상태(2026-05 기준 일부 attribute는 여전히 변경 가능).
- 반증/실패 사례: prompt/completion 내용을 span attribute에 그대로 기록하면 시크릿·PII 유출.
- 로컬 실행 태그: [LOCAL-OK] (OTel Collector 로컬 실행 가능).
- 근거:
  1. OpenTelemetry GenAI Semantic Conventions GitHub (open-telemetry/semantic-conventions, active)
  2. OpenTelemetry Python SDK (opentelemetry-python, active)
  3. CNCF blog 게시물 "GenAI observability with OpenTelemetry" (2024-2025)

### F3. LLM observability 플랫폼 (LangSmith / Langfuse / Phoenix / Helicone)
- 작동 원리:
  - **Langfuse**: self-host 가능(Docker compose), Postgres + Clickhouse 기반. trace/span/score/dataset/eval.
  - **Phoenix (Arize)**: self-host(`pip install arize-phoenix` → 로컬 서버), OpenTelemetry 네이티브.
  - **LangSmith**: 주로 SaaS, enterprise 플랜에서 self-host 지원.
  - **Helicone**: self-host (Docker), 프록시 방식.
- 전제 조건: Docker 또는 Python.
- 트레이드오프:
  - Langfuse: 가장 완성도 높은 self-host, OSS MIT.
  - Phoenix: OTel 네이티브 → 표준 호환성 ↑.
  - LangSmith self-host: 비용·복잡도.
  - Helicone: 프록시라 모든 LLM 요청이 Helicone 거쳐야 → Claude Code의 native MCP 호출 가로채기 어려움.
- 한계: Claude Code 자체 LLM 호출은 사용자가 instrument하기 어려움(Anthropic SDK 직접 호출 시에만 가능).
- 반증/실패 사례: Langfuse Postgres 디스크 가득 차면 traces 손실 → retention 정책 + 디스크 모니터링.
- 로컬 실행 태그: [LOCAL-OK] (Langfuse, Phoenix, Helicone), [LOCAL-PARTIAL] (LangSmith).
- 근거:
  1. Langfuse GitHub (langfuse/langfuse, 활성, MIT)
  2. Arize Phoenix GitHub (Arize-ai/phoenix, 활성)
  3. Helicone GitHub (Helicone/helicone, 활성)
  4. LangSmith docs (langchain-ai)

### F4. Trace ID propagation across sub-agents
- 작동 원리: W3C Trace Context (`traceparent` HTTP header). Sub-agent 호출 시 trace_id/span_id 전파. Claude Code의 sub-agent 호출은 내부 메커니즘이므로 직접 전파 어려움 → 명시적으로 `trace_id`를 prompt context에 주입.
- 전제 조건: 모든 컴포넌트가 trace context 지원.
- 트레이드오프: 4.A는 sub-agent도 Claude 세션 → trace 보장 어려움. 4.B는 코드로 호출 → 명시적 전파.
- 한계: Claude Code가 trace를 자동 발신하지 않으면 사용자가 SDK 직접 호출로 우회해야.
- 반증/실패 사례: trace_id 누락 시 분산 trace가 끊어진 isolated span으로 보임.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: W3C Trace Context spec (w3.org/TR/trace-context/), OpenTelemetry context propagation docs.

### F5. Metric stack (Prometheus + Grafana vs Datadog)
- 작동 원리:
  - Prometheus: pull 모델, 로컬 시계열 DB. `prometheus_client` Python으로 `/metrics` endpoint 노출.
  - Grafana: dashboard, Prometheus/Loki/Tempo 통합.
  - Datadog: agent + SaaS.
- 전제 조건: Prometheus와 Grafana는 단일 머신에 Docker compose로 5분 안에 가동.
- 트레이드오프: Datadog은 [LOCAL-BLOCKED]. Prometheus 스택이 로컬 anchor 부합.
- 한계: Prometheus는 15초 단위 scrape 권장, 더 짧으면 카디널리티 폭증.
- 반증/실패 사례: 너무 많은 label dimension(예: ticker별 label)으로 cardinality explosion.
- 로컬 실행 태그: [LOCAL-OK] (Prometheus/Grafana), [LOCAL-BLOCKED] (Datadog).
- 근거: Prometheus docs (prometheus.io), Grafana OSS (grafana/grafana, AGPL), Datadog docs.

### F6. LLM-specific 메트릭
- 핵심 메트릭 카탈로그:
  - `gen_ai.cache.hit_ratio` (prompt caching 효과)
  - `gen_ai.tokens.input` / `gen_ai.tokens.output` / `gen_ai.tokens.cost_usd`
  - `gen_ai.tool_call.success_rate`
  - `gen_ai.schema_validation.pass_rate` (structured output 실패율)
  - `gen_ai.hallucination_flag.rate` (자가 검증/LLM-as-judge 기반)
  - `gen_ai.latency.p50/p95/p99`
  - `gen_ai.retry.count`
  - `gen_ai.refusal.rate`
- 트레이드오프: 4.A는 Claude Code 내부 token 카운터에 접근하기 어려움(사용자에게 노출되는 metric 한정). 4.B의 SDK 직접 호출은 모두 instrumentable.
- 한계: hallucination 자동 측정은 LLM-as-judge 의존 → judge 자체의 bias.
- 로컬 실행 태그: [LOCAL-OK].
- 근거:
  1. OpenTelemetry GenAI metrics spec
  2. Anthropic Claude API docs (prompt caching metrics)
  3. `claude-api` skill description (본 환경에 등재된 skill, prompt caching 명시)

---

## G. 모니터링·알림

### G1. Telegram bot
- 작동 원리: BotFather 토큰 발급 → HTTPS Bot API. 본 환경에 `telegram:configure` / `telegram:access` / `plugin_telegram_telegram__*` MCP tool 존재.
- 전제 조건: 인터넷, Bot token.
- 트레이드오프: 모바일 push가 사실상 무료. 단 외부 의존 → 부분 LOCAL.
- 한계: Telegram은 Rate limit (group 20msg/min, bot 30msg/sec global). 한국 일부 ISP에서 차단 사례.
- 반증/실패 사례: Telegram API 일시 장애 시 알림 전부 손실 → 보조 채널 필요.
- 로컬 실행 태그: [LOCAL-PARTIAL] (Telegram 서버 외부 의존, 클라이언트는 로컬).
- 근거:
  1. Telegram Bot API docs (core.telegram.org/bots/api)
  2. 본 환경 `telegram:configure` skill
  3. python-telegram-bot library (active)

### G2. Pushover / ntfy.sh / Apprise
- 작동 원리:
  - Pushover: 상용, 일회성 $5, 모바일 push.
  - ntfy.sh: self-host 가능(`ntfy serve`), pub/sub topic, push 알림 모바일 앱 별도.
  - Apprise: 80+ 알림 채널 단일 API (Pushover, Telegram, Email, Discord, Slack 등) — Python 라이브러리.
- 전제 조건: ntfy self-host는 도메인/포트포워딩 필요.
- 트레이드오프:
  - ntfy self-host: 진정한 LOCAL.
  - Apprise: 다중 채널 추상화 → 채널 장애 시 fallback 용이.
- 한계: ntfy self-host의 모바일 push는 ntfy 클라이언트 앱 필요(iOS/Android 모두 지원).
- 반증/실패 사례: ntfy self-host가 DDNS 만료로 도메인 만료 → 알림 끊김.
- 로컬 실행 태그: [LOCAL-OK] (ntfy self-host, Apprise), [LOCAL-PARTIAL] (Pushover SaaS).
- 근거:
  1. ntfy GitHub (binwiederhier/ntfy, 활성)
  2. Apprise PyPI (caronc/apprise, 활성)
  3. Pushover docs

### G3. Email (SMTP)
- 작동 원리: 외부 SMTP relay (Gmail, AWS SES, Mailgun) 또는 로컬 SMTP (postfix). Python `smtplib`/`email`.
- 전제 조건: SMTP 인증 정보.
- 트레이드오프: 가장 보편적이나 latency 변동 큼(스팸 필터링).
- 한계: Gmail은 일일 발송 500건 제한 (개인), 2024년부터 SPF/DKIM 미인증 발신자 차단 강화.
- 반증/실패 사례: 자동화 알림이 스팸 폴더로 → 미수신.
- 로컬 실행 태그: [LOCAL-PARTIAL] (외부 SMTP), [LOCAL-OK] (로컬 SMTP).
- 근거: Gmail Bulk Sender Guidelines (2024-02), RFC 5321 SMTP.

### G4. TTS·데스크톱 notification
- 작동 원리:
  - Windows: `BurntToast` PowerShell 모듈 (toast notification), `[System.Speech.Synthesis.SpeechSynthesizer]` TTS.
  - macOS: `osascript -e 'display notification "..."'`, `say "..."` (TTS).
  - Linux: `notify-send`, `espeak-ng`/`piper` (로컬 TTS).
- 전제 조건: 사용자가 PC 앞에 있을 때만 유효.
- 트레이드오프: 4.A는 Claude가 Bash로 직접 호출 가능. 4.B도 동일.
- 한계: 야간 자동화에서는 무용지물. 또한 Windows Focus Assist 활성 시 알림 silent.
- 반증/실패 사례: macOS는 알림 권한 처음 한 번 사용자 승인 필요 → 자동화 첫 실행 시 헤드리스 환경에서 막힘.
- 로컬 실행 태그: [LOCAL-OK].
- Windows vs macOS: BurntToast vs osascript.
- 근거: BurntToast GitHub (Windos/BurntToast, 활성), macOS osascript man, Linux notify-send (libnotify).

### G5. 알림 우선순위·중복 제거·muting
- 작동 원리: 우선순위 (P0/P1/P2/P3) + 채널 매핑(P0=Telegram+이메일+TTS, P3=로그만). 중복 제거: 동일 fingerprint 5분 윈도우 내 1회. Muting: 시간대 기반(예: 02:00-07:00 KST는 P0만).
- 전제 조건: 알림 라우터 컴포넌트.
- 트레이드오프: Apprise 같은 라우터 라이브러리 활용 + 자체 dedup layer.
- 한계: 거래 시간에 muting 잘못 적용 시 critical 알림 누락.
- 반증/실패 사례: 시장 폭락 시 같은 신호 200건 → dedup 미작동 시 알림 폭주.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: Prometheus Alertmanager grouping/inhibition docs (산업 표준 참고).

---

## H. 재해복구·이전성

### H1. 백업 전략 (3-2-1)
- 작동 원리: 3 copy, 2 different media, 1 offsite. 로컬 anchor 하에서 "offsite"는 외장 SSD 또는 NAS, 클라우드는 옵션.
- 전제 조건: 외장 매체 또는 NAS.
- 트레이드오프: 양쪽 branch 동일.
- 한계: 클라우드 미사용 시 화재·도난 위험. 암호화된 클라우드 백업(restic/borg + B2/S3)이 합리적 절충.
- 반증/실패 사례: 백업 자체는 잘 됐는데 복원 테스트 안 함 → 정작 필요할 때 복원 실패.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: NIST SP 800-34 Rev.1, US-CERT 3-2-1 rule.

### H2. SQLite/DuckDB 백업
- 작동 원리:
  - SQLite: `VACUUM INTO 'backup.sqlite'` (atomic, live), `.backup` CLI 명령, `sqlite3_backup_*` C API.
  - DuckDB: `EXPORT DATABASE 'dir'` (Parquet), single-file `.duckdb` 복사 가능하지만 active connection 시 불일치 위험.
- 전제 조건: 디스크 여유 공간.
- 트레이드오프: VACUUM INTO는 단일 파일 atomic이라 안전.
- 한계: 매우 큰 DB는 백업 시간 길어짐 → incremental 전략 필요(WAL shipping).
- 반증/실패 사례: 단순 cp/copy로 -wal 파일 누락 시 복원 후 최근 트랜잭션 손실.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: SQLite Backup API docs, DuckDB EXPORT DATABASE docs.

### H3. 시크릿 export/import 절차 (PC 교체)
- 작동 원리:
  - keyring 백엔드별 export: Windows DPAPI는 사용자 + 머신 종속이라 다른 PC에서 복호화 불가 → keyring에 있는 시크릿을 `op export` (1Password) 또는 sops로 별도 vault에 보관.
  - sops: PGP/age 키로 암호화, vault 파일을 git에 commit 가능.
  - age: `age-keygen` → public key로 암호화, private key는 외장 매체 보관.
- 전제 조건: master key 안전 보관(YubiKey 권장).
- 트레이드오프: 양쪽 branch 동일. 1Password CLI는 SaaS 의존, sops/age는 fully local.
- 한계: master key 분실 = 모든 시크릿 손실. 적어도 2부 보관(별도 위치).
- 반증/실패 사례: age private key를 같은 디스크에 보관 → 디스크 고장 시 동시 분실.
- 로컬 실행 태그: [LOCAL-OK] (sops+age), [LOCAL-PARTIAL] (1Password).
- 근거: sops GitHub README, age 명세, YubiKey docs.

### H4. MCP 서버 설정 이식
- 작동 원리: Claude Code의 `.mcp.json` (프로젝트), `~/.claude/settings.json` (사용자), `claude_desktop_config.json` (Claude Desktop). 이 파일들 백업.
- 전제 조건: MCP 서버별 인증 토큰 별도 시크릿 vault 백업.
- 트레이드오프: 4.A 핵심 자산. 4.B에서도 MCP는 활용 가능.
- 한계: MCP 서버가 외부 OAuth (Google, Notion, Figma) 사용 시 토큰 refresh가 새 PC에서 재인증 필요.
- 반증/실패 사례: 본 환경에 등재된 다수 MCP (Gmail, Google Calendar, Notion, Figma, Telegram)은 OAuth 기반 → 토큰 export 불가, 재로그인 필수.
- 로컬 실행 태그: [LOCAL-OK] (설정 파일), [LOCAL-PARTIAL] (OAuth 토큰).
- 근거: Anthropic MCP spec (modelcontextprotocol.io), Claude Desktop config docs.

### H5. 캐시·스냅샷 정합성
- 작동 원리: 캐시는 재생성 가능 → 백업 대상에서 제외. 스냅샷(시장 데이터, 분석 결과)은 SOT 기록에서 재계산 가능해야 함 → idempotent recomputation.
- 전제 조건: 모든 derived 데이터에 origin metadata (input version, code version).
- 트레이드오프: 양쪽 branch 동일.
- 한계: API에서 일회성으로 받은 historical data(예: minute bar)는 재요청 비용 발생 또는 불가능 → 원본 raw 백업 필요.
- 반증/실패 사례: 부분 복원 후 캐시만 살아남고 SOT는 옛날 상태 → "최신 분석"이 stale.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: data engineering reproducibility 일반 원칙, dbt/dagster의 lineage 개념.

### H6. RPO/RTO 목표
- 권장:
  - **SOT (포지션, 거래 로그)**: RPO 5분, RTO 30분. 즉, 최악의 경우 5분치 데이터 손실 허용, 30분 안에 운영 복귀.
  - **분석 결과, 보고서**: RPO 24시간, RTO 1일.
  - **캐시·로그**: RPO 무관, RTO 즉시(재생성).
  - **시크릿**: RPO 즉시(매 변경마다 백업), RTO 즉시.
- 전제 조건: 실시간 SQLite WAL shipping 또는 5분 주기 incremental.
- 트레이드오프: RPO 5분 만족하려면 WAL을 NAS 또는 외장 디스크에 실시간 sync (Windows `robocopy /MON`, macOS `launchd` `WatchPaths`, Linux `inotifywait`).
- 한계: 자율 거래 진행 중 PC 사망 → 포지션 상태 불확실 → 안전 모드(모든 자동화 정지 + 인간 검토) 권고.
- 반증/실패 사례: RTO 30분 목표였으나 새 PC에 의존성 설치(Python, Docker, Claude Code) 시 2시간 이상 → bootstrap script 사전 준비 필수.
- 로컬 실행 태그: [LOCAL-OK].
- 근거: NIST SP 800-34, ISO 22301 BCM, 금융권 운영 표준 BCM 가이드라인.

---

## 한국·미국 시장 시간 인식 스케줄링 견적 (일 단위)

모든 시간은 KST 기준(미국 시장은 ET → KST 변환, DST 동안 -1h). **굵은 글씨**는 P0 자율 작동(거래 또는 즉시 의사결정), 보통은 P1/P2 (분석·보고).

### 일과표 (DST 적용 시 = 한국 봄·여름)

| KST 시간 | 미국 시장 ET | 활동 | Branch 권장 |
|---|---|---|---|
| 00:00-04:00 | 11:00-15:00 ET (미국 정규장 후반) | **포지션 모니터링 + stop-loss 점검**, P0 알림 | 4.B (OS-Native daemon + Telegram MCP) |
| 04:00 | 15:00 ET | 미국 마감 30분 전 — 종가 근처 매매 검토 | 4.B + 사용자 야간 mute 정책 (P0만 허용) |
| 05:00 | 16:00 ET | **미국 정규장 마감 — 일중 손익 확정, 야간 보고서 생성** | 4.B Task Scheduler 발화 → Claude Code headless 실행 |
| 05:30-08:00 | 16:30-19:00 ET (애프터마켓) | 애프터마켓 모니터링 (P1, 보고만) | 4.B, 야간 사용자 수면 → 자율 발주 금지 (정책) |
| 08:00 | — | 사용자 기상 가정. **야간 보고서 검토 + 한국장 개장 전 결정** | 4.A Claude Code interactive 세션 시작 |
| 08:30 | — | 한국 시간외 동시호가 시작 — KRX 매매 사전 점검 | 4.A 또는 4.B |
| **09:00-15:30** | (미국 휴장 시간대 — 일부 글로벌 매크로 이벤트 ET 19:00-02:00) | **한국 정규장 — 실시간 자율 매매** | 4.A interactive + 4.B 보조 daemon (kill-switch monitor) |
| 15:30 | — | 한국 정규장 종료 — 일중 손익 확정 | 4.B 발화 |
| 16:00-17:30 | — | KRX 시간외 단일가 (정리 매매) | 4.B |
| 17:30-22:00 | — | **일과 종료, 익일 분석·전략 review** | 4.A interactive 세션 |
| 22:00 | 09:00 ET | 미국 프리마켓 본격화(미국 동부 출근) | 4.B 모니터링 |
| 22:30 | 09:30 ET | **미국 정규장 개장 — 한국 23:30 (DST 시 22:30)** | 4.B 자율 매매 + 4.A 일부 의사결정 (사용자 깨어 있으면) |
| 23:00-00:00 | 10:00-11:00 ET | 미국 개장 후 변동성 구간 — 매매·모니터링 | 4.B + 사용자 결정 |

### 사용자 수면 시간(00:00-08:00 KST) 자율 운용 정책

1. **자율 의사결정 등급 분리**:
   - L0 (자율 허용): pre-placed stop-loss 발동, bracket order 자동 청산, kill-switch 트리거.
   - L1 (자율 허용, 보수적): 사전 등록 전략의 정량 신호 기반 신규 진입 (총 자금의 X% 한도).
   - L2 (인간 승인 필요): 새로운 전략 도입, 신규 종목 추가, 리스크 한도 초과.
2. **야간 캡 (Night Cap)**:
   - 신규 진입 가능 자본의 최대 20%만 야간에 사용.
   - 총 leverage 1.0x 이하(short 금지) 등 보수적 규칙.
3. **이중 kill-switch**:
   - 가격 충격 임계(예: 포트폴리오 -3% 일중 손실) 자동 정지.
   - heartbeat 끊김 → 외장 디바이스(또는 별도 서버)에서 보호 동작.
4. **인간 알림 우선순위**:
   - P0 (즉시 깨움): kill-switch 발동, 포지션 ≥ 50% 손실, 브로커 연결 30분 이상 끊김.
   - P1 (다음 아침 요약): 정상 손익 보고, 정량 신호 진입 결과.
   - P2 (주간 요약): 모델 성능 지표.
5. **DST 전환 주간 정책**: 자동화 정지 + 수동 운용으로 전환 (1년 2회, 미국 DST 시작·종료 주말).
6. **휴장일 정책**: 한국·미국 동시 휴장 시 자동화 전체 정지(분석 작업만 허용).

### 일정 스케줄러 결합 (Branch 통합 권장)

| 컴포넌트 | 권장 Branch | 이유 |
|---|---|---|
| 정기 보고서 생성 (장 마감 후) | **4.B** | OS Task Scheduler 신뢰성 |
| 실시간 거래 (interactive 시간대) | **4.A** | Claude의 컨텍스트 추론 활용 |
| 야간 모니터링·자동 청산 | **4.B** | 세션 의존성 제거 |
| 주간 전략 review | **4.A** | 사용자 + Claude 협업 |
| 데이터 백업 | **4.B** | 신뢰성 최우선 |
| kill-switch heartbeat receiver | **4.B** | 자동화와 독립 fault domain |

→ 결론: **계층 분담** (4.B가 backbone, 4.A가 의사결정/분석 layer).

---

## 자기 점검

### 1층위: 인용한 스케줄러·라이브러리가 실제로 존재하고 2026-05 시점 활성 유지보수인가?
- **확정 활성**: Windows Task Scheduler (Microsoft 1st-party), launchd (Apple), systemd (Linux 표준), `tenacity`, `filelock`, `portalocker`, `keyring`, `loguru`, `structlog`, `pandas-market-calendars`, `exchange_calendars`, OpenTelemetry, Prometheus, Grafana, NSSM, Langfuse, Phoenix, Helicone, sops, age, Apprise, ntfy.
- **주의 필요**: 
  - `sandbox-exec` (macOS): Apple deprecated 표시, 대체재(`App Sandbox` entitlement) 필요. 2026-05 기준 여전히 작동하나 미래 위험.
  - `LangSmith` self-host: 라이선스·요구사항 변동.
  - `pybreaker`: 마지막 commit 시점 확인 필요(2024 이후 활동 둔화 보고).
  - Anthropic의 `loop`/`schedule` skill 내부 구현: 본 환경 description만 확보, 실제 API/제약은 추가 검증 필요.
- **2026-05 확정 인용 위험**: 일부 라이브러리는 시점에 따라 fork/리브랜딩 가능성 있음 (예: `exchange_calendars`는 `quantopian/zipline`에서 분리된 후 gerrymanoim이 유지). PRD 작성 시 최신 GitHub release 페이지 직접 확인 권고.

### 2층위: PRD의 [운영·관측·실패복구] 섹션 작성 시 가장 먼저 무너지는 가정은?
1. **"Claude Code 세션이 안정적으로 24h+ 살아있다"** — 실제로는 메모리 누수, context auto-compaction, 모델 환각 누적, OS sleep, 사용자 실수로 끊어짐. Branch 4.A 단독 운용 가정이 가장 빠르게 붕괴.
2. **"멱등키 있으면 안전"** — 한국투자증권 등 다수 한국 브로커가 표준 idempotency key 미지원. 클라이언트 측 dedup layer가 필수.
3. **"OS 스케줄러가 발화하면 작업이 실행된다"** — Windows Task Scheduler는 sleep/hibernation, 사용자 세션 잠금, 네트워크 부재, 비밀번호 변경 등에서 silent fail. 별도 "self-monitoring" 작업(예: 작업이 발화되지 않으면 다른 작업이 감지하고 알림)이 필수.
4. **"백업이 잘 된다 → 복구도 잘 된다"** — 복구 drill 미실시 시 정작 필요할 때 실패. 분기 1회 모의 복구 필수.
5. **"OpenTelemetry GenAI 표준이 stable"** — 2026-05 시점 일부 attribute는 experimental, 향후 변경 가능 → vendor lock-in이 아니라 spec lock-in 위험.
6. **"로컬 PC만으로 24/7 자율 운용 가능"** — 정전·네트워크 단절·하드웨어 고장은 단일 PC에서 단일 점 장애. 진정한 dead-man switch는 외부 fault domain 필요 → 로컬 anchor와 가용성 anchor의 본질적 긴장.

### 3층위: 다루지 못한 항목
1. **분산 추적 across MCP servers**: 본 환경의 다수 MCP(Telegram, Notion, Figma, Gmail 등) 호출이 분산 trace context를 전파하는지 미확인. 대부분 미지원 추정.
2. **카오스 엔지니어링**: Chaos Mesh, Toxiproxy 같은 도구로 의도적 fault injection. 로컬 PC 단일 시스템에서 가치는 제한적이지만 네트워크 단절·디스크 fill 시뮬레이션은 가능.
3. **GitOps for config**: settings.json, .mcp.json, hooks 등을 git repo로 관리 + branch protection. 본 보고서에서 H4 일부 언급했으나 별도 섹션으로 미작성.
4. **Cost observability**: LLM 토큰 비용 예산 + 알림. F6에서 메트릭만 언급, 알림·자동 throttling layer 미설계.
5. **A/B testing / shadow deploys**: 새 전략 도입 시 paper trading shadow run, gradual rollout 메커니즘.
6. **Time series database alternative**: VictoriaMetrics, InfluxDB, TimescaleDB 비교(Prometheus만 언급).
7. **컴플라이언스·감사 로그**: 한국 금융감독원 / SEC 관련 거래 기록 보존 의무. 로컬 운용이라도 개인 거래 기록은 일정 기간 보존 권고.
8. **Federated identity** (사용자가 여러 PC 사용 시 시크릿·SOT 동기화): syncthing, resilio sync, git-crypt 등 대안 미논의.
9. **그래프 기반 모니터링 (G-RCA)**: 메트릭 간 인과관계 추적 — 본 환경 단일 PC에서는 우선순위 낮음.
10. **사용자 페이징 (pager duty 등)**: 본 보고서는 알림에 집중, 실제 on-call 로테이션·escalation policy는 1인 운용 가정.

---

## 핵심 권고 요약

1. **계층 분담**: 4.B(OS-Native)를 backbone으로, 4.A(Claude-Code-Native)를 의사결정·분석 layer로. 단순 양자택일 아님.
2. **이중화 필수 영역**: kill-switch, dead-man switch, 알림 채널, 백업. 모두 단일 점 장애 회피.
3. **로컬 anchor와 가용성의 긴장 인정**: 진정한 high availability는 외부 의존을 강요. PRD에서 "허용 가능한 외부 의존 목록"을 명시할 것 (예: Telegram, NTP, IANA tz).
4. **2026-05 활성 라이브러리 사용**: tenacity, filelock, portalocker, structlog, Langfuse, Prometheus, sops, age, Apprise, ntfy 등.
5. **사용자 수면 시간 자율 운용**: 등급 분리(L0/L1/L2) + 야간 캡 20% + 이중 kill-switch.
6. **DST 전환 주간**: 자동화 일시 정지 + 수동 전환.
7. **모의 복구 drill**: 분기 1회. RPO 5분 / RTO 30분 (SOT 기준).
8. **OpenTelemetry GenAI semantic conventions 도입**: 2026-05 기준 표준 정착 중 — spec 변경 모니터링 필요.
