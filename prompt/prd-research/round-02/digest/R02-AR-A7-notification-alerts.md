---
id: R02-AR-A7-notification-alerts
round: 2
teammate: AR
axis_id: A7
axis_name: 모니터링·알림 (Telegram / Pushover / ntfy self-host / Apprise / SMTP / TTS / P0~P3 + dedup + muting)
canonical_axis: notification-alerts
kind: digest
created_at: 2026-05-17
source_question: |
  Telegram bot · Pushover · ntfy self-host · Apprise 다중 채널 · SMTP · TTS / 데스크톱 notification.
  P0~P3 우선순위 + dedup + muting 정책.
sources:
  - Telegram Bot API docs
  - python-telegram-bot library
  - ntfy GitHub (binwiederhier)
  - Apprise PyPI (caronc)
  - Pushover docs
  - Gmail Bulk Sender Guidelines (2024-02)
  - BurntToast GitHub (Windos)
  - Prometheus Alertmanager docs
linked:
  - R02-AR-full
  - R01-OA-A5-safety-gates  # 운영자 인지·게이트
extracted_from: R02-AR-full
extracts_sections: ["§G 모니터링·알림"]
tradeoffs:
  - "Telegram 모바일 push 사실상 무료 vs 외부 의존 + 한국 ISP 차단 사례"
  - "ntfy self-host (true LOCAL) vs DDNS 만료·도메인 이슈"
choices_count: 7  # Telegram / Pushover / ntfy / Apprise / SMTP / TTS / dedup-muting
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  Apprise = 80+ 채널 단일 API (Python 라이브러리). 채널 장애 시 fallback 용이.
  Telegram = [LOCAL-PARTIAL] (외부 서버), ntfy self-host = [LOCAL-OK].
  야간 02:00-07:00 KST는 P0만 허용 정책.
---

# R02-AR-A7: 알림·모니터링

## 채널 비교

| 채널 | 작동 | 로컬 | 비고 |
|---|---|---|---|
| **Telegram bot** | BotFather token + HTTPS Bot API | [LOCAL-PARTIAL] | 본 환경 telegram MCP, rate limit (bot 30msg/sec), 한국 ISP 차단 사례 |
| **Pushover** | 상용 일회성 $5, 모바일 push | [LOCAL-PARTIAL] + SaaS-FLAG | 신뢰성 |
| **ntfy** | self-host `ntfy serve`, pub/sub topic, 모바일 앱 | **[LOCAL-OK]** self-host | DDNS 만료 위험 |
| **Apprise** | 80+ 채널 단일 API (Pushover/Telegram/Email/Discord/Slack) | [LOCAL-OK] (라이브러리) | 다중 채널 추상화 + fallback |
| **SMTP** | Gmail/SES/Mailgun or 로컬 postfix | [LOCAL-PARTIAL] / [LOCAL-OK] (로컬) | Gmail 일일 500건, SPF/DKIM 미인증 차단 강화 |
| **TTS / 데스크톱** | Win BurntToast + SAPI, macOS osascript + say, Linux notify-send + espeak/piper | [LOCAL-OK] | 야간 무용 |

## 우선순위·dedup·muting

- **P0** (즉시 깨움): kill-switch 발동, 포지션 ≥50% 손실, 브로커 연결 30분+ 끊김 → Telegram + Email + TTS
- **P1** (다음 아침): 정상 손익, 정량 신호 진입 결과
- **P2** (주간): 모델 성능 지표
- **P3** (로그만)
- **Dedup**: 동일 fingerprint 5분 윈도우 1회
- **Muting**: 02:00-07:00 KST = P0만, 거래시간 muting 잘못 적용 시 critical 누락 위험

## 6-field

**작동 원리**: 알림 라우터 (Apprise 권장) + dedup layer + 시간대 muting + 채널 매핑.

**전제 조건**: ntfy self-host = 도메인/포트포워딩. Telegram bot token. SMTP 인증.

**트레이드오프**:
- Telegram: 모바일 push 사실상 무료, 외부 의존.
- ntfy self-host: true LOCAL, DDNS·도메인 관리.
- Apprise: 다중 채널 fallback (Telegram 장애 시 ntfy).

**한계**:
- Telegram API 일시 장애 → 알림 전부 손실. 보조 채널 필수.
- Gmail 2024-02부터 SPF/DKIM 미인증 차단 강화. 자동화 알림이 스팸 폴더.
- 사용자 PC 앞에 있을 때만 TTS/데스크톱 유효. 야간 무용.
- macOS 알림 권한 첫 사용자 승인 (헤드리스 환경 막힘).
- 거래 시간 muting 잘못 적용 시 critical 누락.

**반증/실패**: 시장 폭락 시 같은 신호 200건 → dedup 미작동 시 알림 폭주. ntfy DDNS 만료 → 알림 끊김.

**로컬 실행 태그**: 위 표 참조.

## PRD 함의

- **이중화 필수**: Telegram (primary) + ntfy self-host (fallback) + SMTP (P0 백업).
- Apprise로 채널 라우팅 + dedup layer + 시간대 muting.
- P0 정의: kill-switch 발동, 포지션 -50%, 브로커 30분 끊김.
- 야간 muting 정책 (02:00-07:00 KST P0만).

## Sources

- ntfy GitHub (binwiederhier, 활성)
- Apprise PyPI (caronc/apprise)
- Telegram Bot API docs
- Prometheus Alertmanager grouping/inhibition
