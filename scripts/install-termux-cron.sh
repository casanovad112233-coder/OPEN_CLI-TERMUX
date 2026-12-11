#!/usr/bin/env bash
set -Eeuo pipefail
die() { printf '[ERROR] %s\n' "$*" >&2; exit 1; }
command -v git >/dev/null 2>&1 || die "Git is required."
command -v crontab >/dev/null 2>&1 || die "Install cronie first: pkg install cronie"
root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Run inside the workspace repository."
script="$root/scripts/backup.sh"
[[ -f "$script" ]] || die "Backup script not found: $script"
mkdir -p "$HOME/.cache/open-cli"
log="$HOME/.cache/open-cli/backup.log"
marker="# OPEN_CLI_TERMUX_BACKUP"
current="$(crontab -l 2>/dev/null || true)"
if grep -Fq "$marker" <<< "$current"; then
  echo "[INFO] Backup schedule already exists; no change made."
  exit 0
fi
printf -v qroot '%q' "$root"
printf -v qscript '%q' "$script"
printf -v qlog '%q' "$log"
entry="0 2 * * * cd $qroot && bash $qscript >> $qlog 2>&1 $marker"
{ printf '%s\n' "$current"; printf '%s\n' "$entry"; } | crontab -
if ! pgrep -x crond >/dev/null 2>&1; then crond; fi
echo "[OK] Daily 02:00 backup schedule installed."
echo "[INFO] Review with: crontab -l"
echo "[INFO] Logs: $log"
