$ErrorActionPreference = "Stop"
$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$backupScript = Join-Path $PSScriptRoot "backup.ps1"
$taskName = "GitBackup-" + (Split-Path $repoRoot -Leaf)
if (Get-ScheduledTask -TaskName $taskName -ErrorAction SilentlyContinue) {
    throw "Task already exists. Inspect it in Task Scheduler; this installer will not overwrite it."
}
$argument = '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' + $backupScript + '"'
$action = New-ScheduledTaskAction -Execute "powershell.exe" -Argument $argument -WorkingDirectory $repoRoot
$trigger = New-ScheduledTaskTrigger -Daily -At "2:00AM"
$settings = New-ScheduledTaskSettingsSet -StartWhenAvailable -RunOnlyIfNetworkAvailable -ExecutionTimeLimit (New-TimeSpan -Minutes 30)
$account = [System.Security.Principal.WindowsIdentity]::GetCurrent().Name
$principal = New-ScheduledTaskPrincipal -UserId $account -LogonType Interactive -RunLevel Limited
Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Principal $principal -Description "Create a verified local Git bundle and push branches/tags without force."
Write-Host "[OK] Daily 02:00 backup task installed: $taskName"
Write-Host "[INFO] Review it in Windows Task Scheduler and run it manually once."
