# Git Backup Operations

## Behavior
The Termux/Linux and Windows scripts require a clean working tree and an origin remote. They create a timestamped Git bundle, verify it, then push local branches and tags without force-pushing.

They do not back up untracked or ignored files, external databases, Git LFS objects, or uncommitted changes. Commit important work first. Store other important data using a separate encrypted backup process.

## Termux / Linux
    cd /path/to/OPEN_CLI-TERMUX
    BACKUP_DIR="$HOME/private-git-backups" bash scripts/backup.sh

## Windows PowerShell
    Set-Location C:\path\to\OPEN_CLI-TERMUX
    $env:GIT_BACKUP_DIR = "$HOME\PrivateGitBackups"
    .\scripts\backup.ps1

## Scheduling
Schedule only after confirming the target directory is private and has enough free space. A scheduled run stops if the working tree is dirty; it never silently commits or discards work.

- Termux: configure a user-managed scheduler only after manual testing.
- Windows: use Task Scheduler with the repository directory as working directory.

## Restore test
    git clone /path/to/repository.bundle restored-repository
    cd restored-repository
    git log --oneline -5

Restore into a separate directory, never over the working repository. A bundle preserves Git refs and history, not a complete system image.
