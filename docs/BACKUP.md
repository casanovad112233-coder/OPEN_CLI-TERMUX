# Git Backup Operations

## Behavior
The Termux/Linux and Windows scripts require a clean working tree and an origin remote. They create a timestamped Git bundle, verify it, then push local branches and tags without force-pushing.

They do not back up untracked or ignored files, external databases, Git LFS objects, or uncommitted changes. Commit important work first. Store other important data using a separate encrypted backup process.

## Termux / Linux
    cd /path/to/OPEN_CLI-TERMUX
    BACKUP_DIR="$HOME/private-git-backups" bash scripts/backup.sh

To install a daily 02:00 local-time schedule:
    pkg install cronie
    bash scripts/install-termux-cron.sh

The installer does not overwrite an existing marked schedule. Start crond after reboot using Termux:Boot if Android stops the background service. Android battery/background restrictions can delay or prevent scheduled execution; verify the log and run a restore test.

## Windows PowerShell
    Set-Location C:\path\to\OPEN_CLI-TERMUX
    $env:GIT_BACKUP_DIR = "$HOME\PrivateGitBackups"
    .\scripts\backup.ps1

To install a daily 02:00 schedule for the current Windows user:
    .\scripts\install-windows-backup-task.ps1

The installer refuses to overwrite a task with the same name. Review the task in Windows Task Scheduler and run it manually once.

## Restore test
    git clone /path/to/repository.bundle restored-repository
    cd restored-repository
    git log --oneline -5

Restore into a separate directory, never over the working repository. A bundle preserves Git refs and history, not a complete system image.
