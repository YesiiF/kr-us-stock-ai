---
id: R02-PI-A8-sandbox-permissions
round: 2
teammate: PI
axis_id: A8
axis_name: Permission 모델·Sandbox (OS-level)
canonical_axis: sandbox-permissions
kind: digest
created_at: 2026-05-17
source_question: |
  Permission modes·rule syntax·bwrap/sandbox-exec·dangerouslyDisableSandbox·bypassPermissions 보호 사각.
sources:
  - https://code.claude.com/docs/en/permissions
  - https://code.claude.com/docs/en/sandboxing
linked:
  - R02-PI-full
  - R02-AR-A3-sandbox
extracted_from: R02-PI-full
extracts_sections: ["§H Permission 모델 & Sandbox"]
tradeoffs:
  - "1.1 deny rules + sandbox allowedDomains 화이트리스트 + dangerously-skip-permissions로 무인 자동매매 vs 1.2 bypassPermissions가 .git/.claude 보호 안 함 + Bash 패턴 fragile"
choices_count: 6  # default/acceptEdits/plan/auto/dontAsk/bypassPermissions
status: final
confidence: high
unresolved:
  - "Windows native sandbox (AppContainer/Job Object) Claude Code 통합 미문서화"
saas_flag: false
notes: |
  Evaluation order: deny → ask → allow (first match wins). Deny 절대 우선.
  Sandbox는 Bash tool에만 적용. MCP server·Edit tool은 우회.
---

# R02-PI-A8: Permission & Sandbox

## 6-field

**작동 원리**
- Permission modes: `default` / `acceptEdits` / `plan` / `auto`(research preview) / `dontAsk` / `bypassPermissions`. `Shift+Tab`로 cycle.
- Rule syntax: `Tool` / `Tool(specifier)`. Evaluation: **deny → ask → allow** (first match wins). Deny 절대 우선.
- Bash 패턴: glob `*` + process wrapper strip (`timeout`, `nice`, `nohup`, `time`, `stdbuf`, bare `xargs`). Compound (`&&`, `||`, `;`, `|`)는 각 subcommand 독립 매칭.
- Read/Edit: gitignore-style, `//abs`, `~/home`, `/project-rel`, `./cwd-rel` 4종 anchor.
- **Sandbox**: bwrap(Linux) / sandbox-exec(macOS) 기반 OS-level Bash 격리. `sandbox.filesystem.{allowWrite,denyWrite,denyRead,allowRead}` + `sandbox.network.{allowedDomains,deniedDomains,allowLocalBinding,...}`.
- `dangerouslyDisableSandbox`: Bash/PowerShell tool의 per-invocation boolean.

**전제 조건**
- Linux: `bwrap` 또는 `sandbox.bwrapPath` 지정
- macOS: sandbox-exec 기본 내장 (Apple deprecated 표시 주의)
- Windows: sandboxing 제한적 ([추측] WSL 권장)

**트레이드오프**
- 1.1: `permissions.deny`에 `Bash(rm -rf *)`, `Edit(/.git/**)`, `Read(./.env)` 등 layered defense. sandbox `allowedDomains: ["api.kis.com", "api.alpaca.markets"]` 화이트리스트. project settings + `--dangerously-skip-permissions`로 무인 자동매매.
- 1.2: `bypassPermissions`는 `.git`·`.claude`·`.vscode`·`.idea`·`.husky` 보호 안 함. Bash 패턴 fragile (`curl http://github.com/ *`로 막아도 환경변수·redirect로 우회 가능 — 공식 경고). Permission rule이 model decision 강제 못함.

**한계**
- `bypassPermissions`도 `rm -rf /`·`rm -rf ~`는 prompt (circuit breaker)
- WebFetch 차단은 Bash가 열려 있으면 의미 없음 (curl/wget 직접)
- Read/Edit deny rule은 **Python/Node 스크립트가 직접 파일 open**하면 무력
- Sandbox는 Bash tool에만 적용 (MCP server·Edit tool 우회)
- `bwrap` 미설치 시 `sandbox.failIfUnavailable: true`로 강제 가능, 아니면 sandbox 무력

**반증/실패**
공식: "Read and Edit deny rules apply to Claude's built-in file tools and to file commands Claude Code recognizes in Bash... They do not apply to arbitrary subprocesses." → 자동매매 파이썬 스크립트가 secrets 파일 직접 열면 permission deny 우회.

**로컬 실행 태그**
- Permission rules: **[LOCAL-OK]**
- Sandbox: **[LOCAL-OK]** (Linux/macOS), **[LOCAL-PARTIAL]** (Windows, 미문서화)

## PRD 함의

- 자동매매 시스템은 VM 격리 + read-only mount 권장 (bypassPermissions 보호 사각 회피).
- Bash 패턴 deny만으로 부족 — OS sandbox + 별도 Python 권한 layer 병용.
- Windows 환경은 sandbox [PARTIAL] 명기 + WSL 격리 옵션 PRD 제공.

## Sources

- https://code.claude.com/docs/en/permissions
- https://code.claude.com/docs/en/sandboxing
