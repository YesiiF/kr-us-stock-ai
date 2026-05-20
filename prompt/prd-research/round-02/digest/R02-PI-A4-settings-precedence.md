---
id: R02-PI-A4-settings-precedence
round: 2
teammate: PI
axis_id: A4
axis_name: `.claude/` 디렉터리 + settings 우선순위·permissions merge
canonical_axis: permissions-security
kind: digest
created_at: 2026-05-17
source_question: |
  settings.json 우선순위·permissions allow/deny merge·additionalDirectories·apiKeyHelper 보안 면적.
sources:
  - https://code.claude.com/docs/en/settings
  - https://code.claude.com/docs/en/permissions
linked:
  - R02-PI-full
  - R01-OA-A5-safety-gates
extracted_from: R02-PI-full
extracts_sections: ["§D .claude/ 디렉터리 구조 & settings 우선순위"]
tradeoffs:
  - "1.1 project commit + local 비밀 + allow rules → prompt-free 자동매매 vs 1.2 deny 절대 우선 + managed 강제"
choices_count: 5  # managed / CLI args / local / project / user
status: final
confidence: high
unresolved:
  - "apiKeyHelper / awsCredentialExport / headersHelper 보안 면적은 round-02b 후보"
saas_flag: false
notes: |
  Permission rules는 override가 아닌 merge. deny가 어느 layer에서든 매칭되면 차단.
  `additionalDirectories`는 file access만 grant — subagent/commands/hooks 미로드.
---

# R02-PI-A4: settings.json 우선순위

## 6-field

**작동 원리**
Precedence (highest → lowest):
1. Managed (`/Library/.../ClaudeCode/managed-settings.json`)
2. CLI args
3. `.claude/settings.local.json` (gitignored)
4. `.claude/settings.json` (committed)
5. `~/.claude/settings.json` (user)

Permission rules / Hook / env 모두 **merge** (override 아님). Deny가 어느 layer에서든 매칭되면 차단.

**전제 조건**
- 파일 존재만으로 활성
- Managed settings는 admin privileges 필요 경로

**트레이드오프**
- 1.1: project settings git commit으로 팀 공유 + local settings로 개인 비밀(API 키). permission allow + `allowed-tools` skill frontmatter로 prompt-free 자동매매.
- 1.2: **`permissions.allow`는 화이트리스트 추가만, deny가 우선** — managed deny 있으면 어떤 allow도 무효. workspace trust dialog 1회 승인 강제. `disableAllHooks` / `allowManagedHooksOnly`가 managed에 있으면 사용자 hook 모두 무력화.

**한계**
- `additionalDirectories`는 file access만 grant — skills + 일부 plugin settings만 로드, **subagent / commands / hooks 미로드**
- `defaultMode: "bypassPermissions"`는 `.git`·`.claude`·`.vscode`·`.idea`·`.husky` 보호 안 함 → VM/container 권장
- `apiKeyHelper`·`awsCredentialExport`·`headersHelper` 외부 명령 호출은 sandbox 내에서도 실행됨 (보안 함정 — round-02b 검증 후보)

**반증/실패**
GitHub Issue 다수에서 settings.local.json이 managed deny를 우회한다고 보고됐으나 실제 deny rule은 모든 scope 정상 동작 (오해 사례).

**로컬 실행 태그**
[LOCAL-OK]

## PRD 함의

- 자동매매 시스템은 managed settings layer로 deny rule 강제 (사용자 settings 우회 차단).
- `bypassPermissions`는 `.git`/`.claude` 보호 안 함 → VM 격리 + read-only mount 권장.
- `apiKeyHelper` 등 credential helper의 sandbox 면적은 round-02b 보충 조사 필요.

## Sources

- https://code.claude.com/docs/en/settings
- https://code.claude.com/docs/en/permissions
