#!/usr/bin/env bash
set -Eeuo pipefail

die() { printf '[ERROR] %s\n' "$*" >&2; exit 1; }
log() { printf '[INFO] %s\n' "$*"; }

command -v git >/dev/null 2>&1 || die "Git is required."
repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Run inside a Git repository."
cd "$repo_root"

[[ -z "$(git status --porcelain)" ]] || die "Working tree is not clean. Commit or safely stash changes; nothing was pushed."
git remote get-url origin >/dev/null 2>&1 || die "Remote origin is not configured."

backup_root="${GIT_BACKUP_DIR:-$HOME/private-git-backups/$(basename "$repo_root")}"
mkdir -p "$backup_root"
chmod 700 "$backup_root" 2>/dev/null || true
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
bundle="$backup_root/$(basename "$repo_root")-$stamp.bundle"

log "Creating bundle: $bundle"
git bundle create "$bundle" --all
git bundle verify "$bundle" || die "Bundle verification failed; no push attempted."

log "Pushing branches without force."
git push origin --all
log "Pushing tags without force."
git push origin --tags
log "Backup complete: $bundle"
