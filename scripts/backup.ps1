$ErrorActionPreference = "Stop"

function Invoke-Git {
    param([Parameter(ValueFromRemainingArguments = $true)][string[]]$GitArgs)
    & git @GitArgs
    if ($LASTEXITCODE -ne 0) {
        throw "git $($GitArgs -join ' ') failed with exit code $LASTEXITCODE"
    }
}

if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw "Git is required." }
$repoRoot = (& git rev-parse --show-toplevel 2>$null)
if ($LASTEXITCODE -ne 0 -or -not $repoRoot) { throw "Run inside a Git repository." }
Set-Location $repoRoot

$status = (& git status --porcelain)
if ($LASTEXITCODE -ne 0) { throw "Could not inspect Git working tree." }
if ($status) { throw "Working tree is not clean. Commit or safely stash changes; nothing was pushed." }

Invoke-Git remote get-url origin | Out-Null
$repoName = Split-Path $repoRoot -Leaf
$backupRoot = $env:GIT_BACKUP_DIR
if (-not $backupRoot) { $backupRoot = Join-Path $HOME "PrivateGitBackups\$repoName" }
New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null

$stamp = (Get-Date).ToUniversalTime().ToString("yyyyMMddTHHmmssZ")
$bundle = Join-Path $backupRoot "$repoName-$stamp.bundle"

Write-Host "[INFO] Creating bundle: $bundle"
Invoke-Git bundle create $bundle --all
Invoke-Git bundle verify $bundle
Write-Host "[INFO] Pushing branches without force."
Invoke-Git push origin --all
Write-Host "[INFO] Pushing tags without force."
Invoke-Git push origin --tags
Write-Host "[INFO] Backup complete: $bundle"
