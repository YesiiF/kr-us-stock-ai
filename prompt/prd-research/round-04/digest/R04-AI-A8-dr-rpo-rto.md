---
id: R04-AI-A8-dr-rpo-rto
round: 4
teammate: AI
axis_id: A8
axis_name: Disaster Recovery (RPO 5m / RTO 30m, 시크릿 부분)
canonical_axis: dr-rpo-rto-secret
kind: digest
extracted_from: R04-AI-full
extracts_sections: ["§Disaster Recovery"]
choices_count: 0
created_at: 2026-05-19
status: final
confidence: high
source_question: "R02-AR-A8 의 RPO 5분 / RTO 30분 시크릿 부분 + 분기 mock drill."
sources: []
linked: [R04-AI-full, R02-AR-A8-disaster-recovery, R04-AI-A2-sops-age-yubikey]
saas_flag: false
---

# AI A8 — Disaster Recovery (시크릿 부분)

## RPO 5분 (Recovery Point Objective)

시크릿 변경이 5분 내 백업 반영:
- sops 파일 Git commit 즉시 GitHub private repo 미러
- 5분 cron 추가 백업 (NAS / cloud encrypted)
- OS keyring 5분 cron `keyring export → sops re-encrypt` (secondary backup)

## RTO 30분 (Recovery Time Objective)

| 단계 | 시간 | 행동 |
|---|---|---|
| 0-5분 | OS + Python + sops + age 설치 | `winget install` / `brew install` / `apt install` |
| 5-10분 | YubiKey #2 (backup) 연결, PIV PIN | 물리 접근 필요 |
| 10-15분 | `git clone` + `sops -d secrets.sops.yaml` 검증 | YubiKey touch 1회 |
| 15-20분 | OS keyring 항목 복원 (sops 백업으로부터) | `python scripts/restore_keyring.py` |
| 20-25분 | broker healthcheck (KIS 잔고 / Alpaca account / IBKR connect) | smoke test |
| 25-30분 | 자동화 재개, kill switch 해제 | `rm .HALT_TRADING` |

## 분기 mock drill (의무)

- 분기 1회 필수 — 미실시 시 RTO 30분 보장 불가
- 체크리스트: `docs/runbook/dr-quarterly.md` (구현 단계 생성)
- 시뮬레이션: YubiKey #1 비활성 → #2 또는 software fallback 으로 복구 성공 확인

## RPO/RTO 미달 시나리오

1. **YubiKey #1 + #2 + software fallback 동시 분실** → 영구 lockout, 전 시크릿 broker 매뉴얼 재발급 (1주~). RTO 대상 외.
2. **단일 디바이스 운영 (노트북만)** → 신규 디바이스 조달 시간 별도. **노트북 + 데스크탑 2디바이스 운영 권장**.

## LOCAL 태그

- sops 파일 Git remote (private, 암호문): LOCAL+REMOTE-OK
- YubiKey 마스터키: [LOCAL-HARDWARE]
- DR 훈련 결과 보고서 (메타데이터만, 시크릿 미포함): LOCAL+REMOTE-OK

## 파킹 로트

- YubiKey firmware update 분기 점검 (AI-PL-7)
- 시크릿 만료 캘린더 자동화 (AI-PL-8)
