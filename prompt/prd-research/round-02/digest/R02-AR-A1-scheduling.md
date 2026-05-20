---
id: R02-AR-A1-scheduling
round: 2
teammate: AR
axis_id: A1
axis_name: 자동화 트리거·스케줄링 (Task Scheduler / launchd / `/loop` / `/schedule` / 시장 시간)
canonical_axis: scheduling-trigger
kind: digest
created_at: 2026-05-17
source_question: |
  Windows Task Scheduler / launchd / systemd timer / Claude Code `/loop`·`/schedule` skill / cron timezone / file watcher.
  한국·미국 시장 시간 인식 스케줄링. 파킹로트 T1.
sources:
  - Microsoft Learn Task Scheduler Schema
  - Apple Developer launchd.plist(5)
  - systemd.timer(5)
  - 본 환경 skill 목록 (`loop`, `schedule`)
  - https://github.com/rsheftel/pandas_market_calendars
linked:
  - R02-AR-full
  - R01-X-saas-flag-inventory
extracted_from: R02-AR-full
extracts_sections: ["§A 자동화 트리거·스케줄링"]
tradeoffs:
  - "4.A Claude-Code `/loop` (in-session) vs 4.B OS scheduler (검증된 인프라, 24/7)"
  - "`/schedule` skill = remote agent (cloud) — anchor ② 위반 위험"
choices_count: 8  # Task Scheduler / launchd / systemd / loop / schedule / cron / file watcher / market calendar
status: final
confidence: high
unresolved:
  - "Anthropic `loop`/`schedule` skill 내부 API 정확 사양"
saas_flag: true
notes: |
  파킹로트 T1 verified: "계층 분담" — 4.B backbone + 4.A 의사결정 layer.
  `/schedule` skill = remote agent (cloud routine) → 거래 의사결정·주문 절대 금지, read-only만.
  KRX 2026 휴장일 15일 + NYSE 10일 + early close 3일.
---

# R02-AR-A1: 자동화 트리거·스케줄링

## 비교

| 도구 | 작동 | 로컬 | 비고 |
|---|---|---|---|
| **Windows Task Scheduler** | `taskeng.exe`/`svchost`, 4섹션 XML | [LOCAL-OK] | sliding session, S4U 옵션, KB5034441 known issue |
| **launchd (macOS)** | plist `StartCalendarInterval`/`WatchPaths`/`KeepAlive` | [LOCAL-OK] | TCC 권한 (Documents/Downloads 별도) |
| **systemd timer (Linux)** | `.timer` + `Persistent=true` + `RandomizedDelaySec=` | [LOCAL-OK] (Linux) / [LOCAL-PARTIAL] (WSL2) | jitter 내장, journalctl 디버깅 직관 |
| **`/loop` skill** (Claude Code) | in-session recurring | [LOCAL-OK] | 세션 영속성 가정, 모델 self-pacing 평균회귀 편향 |
| **`/schedule` skill** (Claude Code) | **remote agents (cloud routine)** | **[LOCAL-BLOCKED] + SaaS-FLAG** | **read-only 작업 한정**, 거래 의사결정 금지 |
| **cron expression** | 5-field 표준 + DST 인식 wrapper | [LOCAL-OK] | KST DST 없음, ET DST 2026-11 전환 주의 |
| **file watcher** | Windows `ReadDirectoryChangesW` / FSEvents / inotify, Python `watchdog` | [LOCAL-OK] | watcher heartbeat 필요 |
| **market calendar** | `pandas-market-calendars`, `exchange_calendars` | [LOCAL-OK] | 임시 휴장 (2024-12-09 KRX) 라이브러리 지연 |

## 6-field

**작동 원리**: OS scheduler가 시간/이벤트/로그온/유휴/부팅 trigger → action 실행. Claude Code skill은 in-session/cloud-remote 별도. file watcher는 파일시스템 변경 감지.

**전제 조건**: OS-native는 관리자 권한 (SYSTEM 컨텍스트). Claude `/schedule`은 Anthropic 계정·네트워크.

**트레이드오프**:
- 4.A (`/loop`): 모델이 컨텍스트 유지하며 반복 — "지난번 candle pattern 변화" 추적 좋음. 세션 종료 = 즉시 중단, 자율 매매 백본 부적합.
- 4.B (OS-native): 검증된 인프라, 24/7. interactive desktop 필요 작업은 USER 컨텍스트.

**한계**:
- Windows: Modern Standby 노트북 sleep 중 trigger 발화하지만 디스크 spin-down 시 I/O 폭증. KB5034441 (2024-01) 후 Recovery 파티션 작업 0x80070643.
- WSL2 systemd: Windows host suspend 시 정지.
- `/loop`: 세션 종료 + 토큰 비용 폭증 (1분 polling).
- `/schedule`: **remote 실행 → anchor ② 위반 위험**. 로컬 파일·SOT·키 접근 불가.
- DST 전환: 2024-11 cron 하드코딩 광범위 실패.
- 임시 휴장: 라이브러리 미반영 (2024-12-09 KRX).

**반증/실패**: `watchdog` macOS 13+ APFS atomic rename 이벤트 놓침 (FSEvents coalescing 버그). Modern Standby에서 wake timer 무시.

**로컬 실행 태그**: 위 표 참조.

## PRD 함의

- **계층 분담**: 4.B = backbone, 4.A = 의사결정/분석 layer.
- `/schedule` skill은 보고서·뉴스 수집·전략 review (read-only) 한정. 거래 의사결정·주문 금지.
- DST 전환 주간 자동화 정지 정책 (1년 2회).
- 휴장 캘린더 + 시작 wrapper "오늘 휴장이면 exit 0".

## Sources

- Microsoft Learn Task Scheduler Schema
- Apple Developer launchd.plist(5)
- pandas-market-calendars / exchange_calendars
