---
id: R02-AR-A8-disaster-recovery
round: 2
teammate: AR
axis_id: A8
axis_name: 재해복구·이전성 (3-2-1 / SQLite backup / 시크릿 export / MCP 설정 / RPO 5m / RTO 30m)
canonical_axis: disaster-recovery
kind: digest
created_at: 2026-05-17
source_question: |
  3-2-1 백업 / SQLite VACUUM INTO + DuckDB EXPORT / 시크릿 export (sops+age+YubiKey) /
  MCP 설정 이식 + OAuth 재인증 / 캐시 정합성 / RPO/RTO 목표. 파킹로트 R8.
sources:
  - NIST SP 800-34 Rev.1
  - SQLite Backup API docs
  - DuckDB EXPORT DATABASE docs
  - sops GitHub (getsops, CNCF graduated)
  - age GitHub (FiloSottile)
  - Anthropic MCP spec
linked:
  - R02-AR-full
  - R02-AR-A3-sandbox  # 시크릿 관리
  - R01-X-parking-lot-merged  # R8
extracted_from: R02-AR-full
extracts_sections: ["§H 재해복구·이전성"]
tradeoffs:
  - "True LOCAL (외장 SSD+NAS) vs 클라우드 백업 (화재·도난 회피)"
  - "RPO 5분/RTO 30분 (SOT) vs RPO 24h (분석·보고서)"
choices_count: 6  # 3-2-1 / SQLite-DuckDB / 시크릿 / MCP / 캐시 / RPO-RTO
status: final
confidence: high
unresolved: []
saas_flag: true
notes: |
  파킹로트 R8 verified: RPO 5m / RTO 30m (SOT 기준).
  본 환경 MCP 다수 (Gmail/Calendar/Notion/Figma)는 OAuth 기반 → 토큰 export 불가, 재로그인 필수.
  age private key 분실 = 모든 시크릿 손실 → YubiKey 2부 보관 (별도 위치).
---

# R02-AR-A8: 재해복구·이전성

## RPO/RTO 권장

| 대상 | RPO | RTO | 구현 |
|---|---|---|---|
| **SOT (포지션·거래 로그)** | **5분** | **30분** | SQLite WAL + NAS robocopy /MON 실시간 |
| 분석·보고서 | 24h | 1일 | 일일 backup |
| 캐시·로그 | — | 즉시 | 재생성 |
| 시크릿 | 즉시 | 즉시 | sops + age, YubiKey 2부 |

## 6 영역

| 영역 | 도구 | 비고 |
|---|---|---|
| **3-2-1 백업** | 3 copy / 2 media / 1 offsite | 로컬 anchor 하에서 offsite = 외장 SSD/NAS (클라우드는 옵션) |
| **SQLite backup** | `VACUUM INTO 'backup.sqlite'` (atomic live), `.backup` CLI, `sqlite3_backup_*` C API | 단순 cp는 -wal 누락 위험 |
| **DuckDB backup** | `EXPORT DATABASE 'dir'` (Parquet), single-file 복사 active connection 시 불일치 | |
| **시크릿 export** | sops+age (fully local), 1Password (SaaS) | Windows DPAPI는 머신 종속 — 별도 vault 필요 |
| **MCP 설정 이식** | `.mcp.json` (project), `~/.claude/settings.json` (user), `claude_desktop_config.json` | OAuth 토큰 export 불가 → 재로그인 |
| **캐시 정합성** | derived = idempotent recomputation, origin metadata (input ver, code ver) | API 일회성 historical 원본 raw 백업 |

## 6-field

**작동 원리**:
- 3-2-1: 3 copy, 2 different media, 1 offsite.
- SQLite VACUUM INTO: atomic, live.
- DuckDB EXPORT: Parquet directory.
- sops: PGP/age 키 암호화, git commit 가능. age: `age-keygen`, public encrypt, private 외장 매체.
- MCP 설정 백업 = 파일 백업, OAuth = 재인증.

**전제 조건**: 외장 매체 or NAS. master key 안전 보관 (YubiKey).

**트레이드오프**:
- True LOCAL: sops+age+YubiKey, 클라우드 미사용 → 화재·도난 위험.
- 클라우드 백업: restic/borg + B2/S3 암호화 → 절충.

**한계**:
- 백업 자체 잘 됐는데 복구 테스트 안 함 → 정작 필요할 때 실패.
- 큰 DB 백업 시간 길어짐 → incremental (WAL shipping).
- 단순 cp/copy로 -wal 누락 → 최근 트랜잭션 손실.
- Windows DPAPI 머신 종속 → 다른 PC 복호화 불가.
- 1Password CLI = SaaS 의존.
- MCP OAuth 토큰 export 불가 (Gmail/Calendar/Notion/Figma) → 새 PC 재로그인.
- master key 분실 = 모든 시크릿 손실.
- 캐시만 살아남고 SOT 옛날 상태 → "최신 분석" stale.
- API historical data 재요청 비용·불가 → 원본 raw 백업 필요.
- RTO 30분 목표였으나 새 PC 의존성 설치 (Python·Docker·Claude Code) 2시간+ → bootstrap script 사전 준비 필수.

**반증/실패**: age private key 같은 디스크 보관 → 디스크 고장 시 동시 분실. cloud sync가 -wal만 미동기화.

**로컬 실행 태그**: sops+age [LOCAL-OK], 1Password [LOCAL-PARTIAL] + SaaS-FLAG.

## PRD 함의

- **RPO 5분 / RTO 30분 (SOT)** PRD 명문화.
- 시크릿 = sops + age + YubiKey **2부 별도 위치**.
- MCP OAuth 재인증 절차 PRD에 포함 (PC 교체 시).
- 분기 1회 모의 복구 drill 의무.
- bootstrap script 사전 준비 (Python venv + Docker + Claude Code 설치 자동화).
- 자율 거래 중 PC 사망 시 안전 모드 (모든 자동화 정지 + 인간 검토).

## Sources

- NIST SP 800-34 Rev.1
- SQLite Backup API docs
- sops GitHub (CNCF graduated)
- age GitHub (FiloSottile)
