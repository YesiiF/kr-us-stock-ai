---
id: R02-AR-A4-file-locking
round: 2
teammate: AR
axis_id: A4
axis_name: 파일 락·동시성 (filelock / portalocker / SQLite WAL / DuckDB / atomic write)
canonical_axis: file-locking-concurrency
kind: digest
created_at: 2026-05-17
source_question: |
  Cross-platform file lock (filelock vs portalocker) + SQLite WAL/DuckDB + SOT 단일 쓰기 + atomic write 패턴.
  파킹로트 T3 (Windows 파일락).
sources:
  - filelock PyPI (tox-dev)
  - portalocker PyPI (BoboTiG)
  - SQLite WAL mode (sqlite.org/wal.html)
  - DuckDB 1.x release notes
linked:
  - R02-AR-full
  - R01-WA-A3-sot-persistence
extracted_from: R02-AR-full
extracts_sections: ["§D 파일 락·동시성 제어"]
tradeoffs:
  - "filelock advisory only vs portalocker Win mandatory (byte range)"
  - "SOT를 SQLite WAL로 두면 file lock 문제 자동 해결"
choices_count: 4  # filelock / portalocker / SQLite-DuckDB / atomic write
status: final
confidence: high
unresolved: []
saas_flag: false
notes: |
  파킹로트 T3 verified: filelock cross-platform OK, portalocker Windows mandatory lock 필요 시.
  OneDrive sync 폴더 SOT 위험 — local disk 권장.
---

# R02-AR-A4: 파일 락·동시성

## 비교

| 도구 | 작동 | 한계 |
|---|---|---|
| **filelock** (tox-dev) | OS별 fcntl/msvcrt 자동 wrapper, advisory only | 다른 프로세스 lock 무시 가능 |
| **portalocker** (BoboTiG) | shared/exclusive/timeout, Windows에서 mandatory byte range lock | 더 풍부, 학습 곡선 |
| **SQLite WAL** | reader 다수 + writer 1, `journal_mode=WAL` + `synchronous=NORMAL` | -wal 파일 누락 시 데이터 손실 (cloud sync 도구 주의) |
| **DuckDB** | OLAP, columnar, 0.10+ concurrent reader+writer 일부 | 매번 전체 파일 mmap 옵션 주의 |
| **Atomic write** | tmp + fsync + `os.replace` (POSIX rename atomic) | 큰 파일 매번 rewrite 비효율, SQLite 전환 |

## 6-field

**작동 원리**:
- filelock/portalocker: OS native (fcntl Unix, msvcrt Win).
- SQLite WAL: `PRAGMA journal_mode=WAL` + `wal_checkpoint(TRUNCATE)` 주기.
- Atomic write: `foo.json.tmp.<pid>` → fsync → `os.replace` (POSIX rename atomic, Windows `MoveFileEx(MOVEFILE_REPLACE_EXISTING)`).

**전제 조건**: 로컬 디스크 (NFS·SMB 비권장).

**트레이드오프**:
- filelock: 단순, advisory.
- portalocker: 강력, Windows mandatory.
- SOT를 SQLite로 두면 file lock 문제 자동 해결 (ACID 보장).

**한계**:
- Python GIL 외부 별도 프로세스가 lock 무시 가능.
- SQLite ~수십 GB 한계.
- DuckDB는 TB까지 가능하지만 active connection 시 단순 cp 불일치 위험.
- Windows OneDrive sync 폴더 락 무시 + partial sync = 데이터 손상.
- Python `os.rename` Windows에서 대상 존재 시 실패 → `os.replace` 사용.

**반증/실패**: NFS/SMB advisory lock 신뢰성 ↓. WAL mode 비정상 종료 후 `-wal` 누락 (cloud sync 미동기화 시) → 최근 트랜잭션 손실.

**로컬 실행 태그**: 모두 [LOCAL-OK].

## PRD 함의

- 자동매매 SOT는 **SQLite WAL** (file lock 문제 자동 해결, ACID, append-only event table).
- Cross-platform 코드 = `filelock` 기본. Windows mandatory 필요 시 `portalocker`.
- 클라우드 sync 폴더 (OneDrive·iCloud·Dropbox)에 SOT 두지 말 것.
- Atomic write 패턴: `pathlib.Path.replace` (Windows·POSIX 동일 동작).

## Sources

- filelock PyPI (tox-dev/filelock)
- portalocker PyPI (BoboTiG/portalocker)
- SQLite WAL docs
