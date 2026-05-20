# =========================================================================
#  setup-commands.ps1
#
#  prompts\ 폴더의 단계별 .md 파일들을 .claude\commands\ 에 복사해
#  Cursor의 Claude Code에서 /01-1-research 같은 슬래시 명령으로 호출할
#  수 있도록 셋업하는 스크립트.
#
#  사용법:
#    PowerShell 창에서 이 스크립트가 있는 폴더로 이동한 뒤 실행:
#      cd "D:\claude\AgenticWorkflow-main"
#      .\setup-commands.ps1
#
#  최초 실행 시 PowerShell 보안 정책에 막힐 수 있는데, 그때는 한 번만:
#      Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
#  를 실행하고 다시 시도하세요.
#
#  안전성:
#    - 기존 .claude\commands\ 안의 동일 파일명은 덮어씁니다.
#    - prompts\ 폴더 안의 파일은 변경하지 않습니다 (복사만).
#    - README.md, STATUS.md, 03-0_rationale.md 는 슬래시 명령에서 제외합니다.
# =========================================================================

$ErrorActionPreference = 'Stop'

Write-Host ""
Write-Host "=== Claude Code 슬래시 명령 셋업 ===" -ForegroundColor Cyan
Write-Host ""

# 1) prompts 폴더 위치 자동 탐지
$candidates = @(
    (Join-Path (Get-Location) "prompts"),
    (Join-Path (Get-Location) "stock anlysis strategy\prompts"),
    "D:\claude\AgenticWorkflow-main\prompts",
    "D:\claude\AgenticWorkflow-main\stock anlysis strategy\prompts"
)

$promptsRoot = $null
foreach ($p in $candidates) {
    if (Test-Path -LiteralPath $p) {
        $promptsRoot = (Resolve-Path -LiteralPath $p).Path
        break
    }
}

if (-not $promptsRoot) {
    Write-Host "[ERROR] prompts 폴더를 찾을 수 없습니다." -ForegroundColor Red
    Write-Host "탐색한 경로:" -ForegroundColor Yellow
    foreach ($p in $candidates) { Write-Host "  - $p" }
    Write-Host ""
    Write-Host "prompts 폴더 경로를 직접 지정하려면:" -ForegroundColor Yellow
    Write-Host "  .\setup-commands.ps1 -PromptsRoot 'D:\어떤\경로\prompts'" -ForegroundColor Yellow
    exit 1
}

Write-Host "[FOUND] prompts 폴더: $promptsRoot" -ForegroundColor Green

# 2) .claude\commands 폴더 생성 (Cursor가 열려있는 작업 폴더 기준)
$commandsDir = Join-Path (Get-Location) ".claude\commands"
if (-not (Test-Path -LiteralPath $commandsDir)) {
    New-Item -ItemType Directory -Path $commandsDir -Force | Out-Null
    Write-Host "[CREATED] $commandsDir" -ForegroundColor Green
} else {
    Write-Host "[EXISTS]  $commandsDir" -ForegroundColor Gray
}
Write-Host ""

# 3) 슬래시 명령으로 만들지 않을 파일 목록
$exclude = @(
    'README.md',
    'STATUS.md',
    '03-0_rationale.md'   # 실행 프롬프트가 아닌 설명문이라 제외
)

# 4) prompts 폴더의 모든 .md 파일을 .claude\commands\ 로 복사
$mdFiles = Get-ChildItem -LiteralPath $promptsRoot -Recurse -Filter *.md `
    | Where-Object { $exclude -notcontains $_.Name }

$copied = 0
$skipped = 0

Write-Host "복사 중..." -ForegroundColor Cyan
foreach ($f in $mdFiles) {
    # 파일명에서 .md 제거 → 언더스코어를 하이픈으로 → 명령어로 사용
    # 예: 01-1_research.md  ->  01-1-research.md
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($f.Name)
    $cmdName  = ($baseName -replace '_', '-') + '.md'
    $dest     = Join-Path $commandsDir $cmdName

    Copy-Item -LiteralPath $f.FullName -Destination $dest -Force
    Write-Host ("  /{0,-25} <- {1}" -f $baseName.Replace('_','-'), $f.FullName.Substring($promptsRoot.Length+1)) -ForegroundColor DarkGray
    $copied++
}

Write-Host ""
Write-Host "[DONE]  $copied 개 파일을 슬래시 명령으로 등록했습니다." -ForegroundColor Green
Write-Host ""
Write-Host "이제 Cursor의 Claude Code 입력창에서 아래처럼 사용하세요:" -ForegroundColor Cyan
Write-Host ""
Write-Host "    /01-1-research" -ForegroundColor Yellow
Write-Host "    (응답을 검토하고 '승인' 회신)" -ForegroundColor DarkGray
Write-Host "    /clear" -ForegroundColor Yellow
Write-Host "    /01-2-reflect" -ForegroundColor Yellow
Write-Host "    ..." -ForegroundColor DarkGray
Write-Host ""
Write-Host "전체 실행 순서는 prompts\STATUS.md 를 참고하세요." -ForegroundColor Cyan
Write-Host ""
