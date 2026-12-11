#!/usr/bin/env bash
set -Eeuo pipefail

APP_NAME="open-cli-workspace"
CONFIG_ROOT="${XDG_CONFIG_HOME:-$HOME/.config}/open-cli"
REGISTRY="$CONFIG_ROOT/projects.tsv"

die() { printf '[ERROR] %s\n' "$*" >&2; exit 1; }
info() { printf '[INFO] %s\n' "$*"; }
ok() { printf '[OK] %s\n' "$*"; }
warn() { printf '[WARN] %s\n' "$*" >&2; }

usage() {
  cat <<'USAGE'
Personal Engineering Workspace Manager

Usage:
  bash scripts/workspace.sh <command> [arguments]

Commands:
  register [name] [path]  Register a local Git repository (default: current repo)
  list                    List registered projects
  status [project]        Show Git status for one or all registered projects
  sync [project]          Safe fetch + fast-forward pull + push (clean tree required)
  backup [project]        Run the repository's existing backup script
  doctor [project]        Check tools and repository configuration
  release <version>       Create and push an annotated v-prefixed SemVer tag
  help                    Show this help

Examples:
  bash scripts/workspace.sh register open-cli-termux "$HOME/OPEN_CLI-TERMUX"
  bash scripts/workspace.sh list
  bash scripts/workspace.sh status
  bash scripts/workspace.sh sync open-cli-termux
  bash scripts/workspace.sh backup open-cli-termux
  bash scripts/workspace.sh doctor
  bash scripts/workspace.sh release 1.0.0

Registry:
  ${XDG_CONFIG_HOME:-$HOME/.config}/open-cli/projects.tsv

Safety:
  - sync refuses dirty working trees and never force-pushes.
  - release requires a clean tree and refuses an existing tag.
  - backup delegates to the project's existing backup script.
USAGE
}

valid_name() {
  [[ "$1" =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ ]]
}

ensure_registry() {
  mkdir -p "$CONFIG_ROOT"
  chmod 700 "$CONFIG_ROOT" 2>/dev/null || true
  touch "$REGISTRY"
  chmod 600 "$REGISTRY" 2>/dev/null || true
}

lookup_project() {
  local key="$1"
  [[ -f "$REGISTRY" ]] || return 1
  awk -F '\t' -v key="$key" '$1 == key { sub(/^[^\t]*\t/, ""); print; exit }' "$REGISTRY"
}

resolve_project() {
  local key="${1:-}"
  local path=""
  [[ -n "$key" ]] || die "Project name or path is required."
  if [[ -d "$key/.git" || -f "$key/.git" ]]; then
    path="$(cd "$key" && pwd -P)"
  elif [[ -d "$key" ]] && git -C "$key" rev-parse --show-toplevel >/dev/null 2>&1; then
    path="$(git -C "$key" rev-parse --show-toplevel)"
  else
    path="$(lookup_project "$key" || true)"
    [[ -n "$path" ]] || die "Project not registered or not a Git repository: $key"
  fi
  [[ -d "$path" ]] || die "Registered project path no longer exists: $path"
  git -C "$path" rev-parse --show-toplevel >/dev/null 2>&1 || die "Not a Git repository: $path"
  printf '%s\n' "$path"
}

project_name_for_path() {
  basename "$1"
}

register_project() {
  local name="${1:-}"
  local input_path="${2:-.}"
  local path
  [[ -d "$input_path" ]] || die "Directory does not exist: $input_path"
  path="$(cd "$input_path" && pwd -P)"
  git -C "$path" rev-parse --show-toplevel >/dev/null 2>&1 || die "Not a Git repository: $path"
  path="$(git -C "$path" rev-parse --show-toplevel)"
  [[ -n "$name" ]] || name="$(project_name_for_path "$path")"
  valid_name "$name" || die "Invalid project name. Use letters, numbers, dot, underscore or hyphen."
  [[ "$path" != *$'\t'* && "$path" != *$'\n'* ]] || die "Project path cannot contain tabs or newlines."
  ensure_registry
  local tmp="$REGISTRY.tmp.$$"
  awk -F '\t' -v key="$name" '$1 != key' "$REGISTRY" > "$tmp"
  printf '%s\t%s\n' "$name" "$path" >> "$tmp"
  mv "$tmp" "$REGISTRY"
  chmod 600 "$REGISTRY" 2>/dev/null || true
  ok "Registered $name -> $path"
}

list_projects() {
  if [[ ! -s "$REGISTRY" ]]; then
    info "No projects registered yet."
    info "Register the current repository with: bash scripts/workspace.sh register"
    return 0
  fi
  printf '%-24s %s\n' "PROJECT" "PATH"
  printf '%-24s %s\n' "------------------------" "----"
  while IFS=$'\t' read -r name path; do
    [[ -n "${name:-}" ]] || continue
    printf '%-24s %s\n' "$name" "$path"
  done < "$REGISTRY"
}

show_status() {
  local path="$1"
  local name
  name="$(project_name_for_path "$path")"
  printf '\n=== %s ===\n' "$name"
  git -C "$path" status --short --branch
  local branch
  branch="$(git -C "$path" branch --show-current 2>/dev/null || true)"
  [[ -n "$branch" ]] || branch="(detached HEAD)"
  printf 'Branch: %s\n' "$branch"
  printf 'Origin: '
  git -C "$path" remote get-url origin 2>/dev/null || printf '(not configured)\n'
  printf 'Latest: '
  git -C "$path" log -1 --format='%h %s' 2>/dev/null || printf '(no commits)\n'
}

for_each_project() {
  local action="$1"
  local selected="${2:-}"
  if [[ -n "$selected" ]]; then
    local path
    path="$(resolve_project "$selected")" || return 1
    "$action" "$path"
    return
  fi
  [[ -s "$REGISTRY" ]] || die "No registered projects. Run: bash scripts/workspace.sh register <name> <path>"
  while IFS=$'\t' read -r name path; do
    [[ -n "${name:-}" && -n "${path:-}" ]] || continue
    [[ -d "$path" ]] || { warn "$name: path missing ($path)"; continue; }
    "$action" "$path"
  done < "$REGISTRY"
}

sync_project() {
  local path="$1"
  local branch upstream
  [[ -z "$(git -C "$path" status --porcelain)" ]] || die "Dirty working tree in $path. Commit or stash changes first."
  git -C "$path" remote get-url origin >/dev/null 2>&1 || die "No origin remote in $path."
  branch="$(git -C "$path" branch --show-current)"
  [[ -n "$branch" ]] || die "Detached HEAD in $path; checkout a branch first."
  upstream="$(git -C "$path" rev-parse --abbrev-ref '@{upstream}' 2>/dev/null || true)"
  [[ -n "$upstream" ]] || die "No upstream configured for $branch in $path. Set it explicitly before sync."
  info "Fetching $path"
  git -C "$path" fetch --prune
  info "Fast-forwarding from $upstream"
  git -C "$path" pull --ff-only
  info "Pushing $branch without force"
  git -C "$path" push
  ok "Synchronized $path"
}

backup_project() {
  local path="$1"
  if [[ -f "$path/scripts/backup.sh" ]]; then
    info "Running backup.sh in $path"
    (cd "$path" && bash scripts/backup.sh)
  elif [[ -f "$path/scripts/backup.ps1" ]] && command -v pwsh >/dev/null 2>&1; then
    info "Running backup.ps1 in $path"
    pwsh -NoProfile -File "$path/scripts/backup.ps1"
  else
    die "No supported backup script found in $path (expected scripts/backup.sh or PowerShell with pwsh)."
  fi
}

doctor_project() {
  local path="$1"
  printf '\n=== Doctor: %s ===\n' "$(project_name_for_path "$path")"
  local failed=0
  for cmd in git ssh; do
    if command -v "$cmd" >/dev/null 2>&1; then ok "$cmd: $(command -v "$cmd")"; else warn "$cmd: missing"; failed=1; fi
  done
  if git -C "$path" remote get-url origin >/dev/null 2>&1; then
    ok "origin: $(git -C "$path" remote get-url origin)"
  else
    warn "origin remote is not configured"; failed=1
  fi
  if [[ -z "$(git -C "$path" status --porcelain)" ]]; then ok "working tree clean"; else warn "working tree has uncommitted changes"; fi
  if git -C "$path" rev-parse --abbrev-ref '@{upstream}' >/dev/null 2>&1; then
    ok "upstream configured"
  else
    warn "current branch has no upstream"
  fi
  if [[ -n "${SSH_AUTH_SOCK:-}" ]] && [[ -S "$SSH_AUTH_SOCK" ]]; then
    ok "SSH agent socket available"
  else
    warn "SSH agent socket not available in this shell"
  fi
  return "$failed"
}

create_release() {
  local version="${1:-}"
  local path branch tag
  path="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Run release from inside a Git repository."
  [[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$ ]] || die "Version must be SemVer, for example 1.2.3 or 1.2.3-rc.1."
  tag="v$version"
  [[ -z "$(git status --porcelain)" ]] || die "Working tree must be clean before release."
  git remote get-url origin >/dev/null 2>&1 || die "Origin remote is not configured."
  if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then die "Tag already exists: $tag"; fi
  branch="$(git branch --show-current)"
  [[ -n "$branch" ]] || die "Cannot release from detached HEAD."
  git tag -a "$tag" -m "Release $tag"
  if ! git push origin "refs/tags/$tag"; then
    warn "Push failed. Local tag $tag was retained; inspect before retrying."
    exit 1
  fi
  ok "Created and pushed release tag $tag from $branch"
}

main() {
  local command="${1:-help}"
  shift || true
  case "$command" in
    help|-h|--help) usage ;;
    register) register_project "${1:-}" "${2:-.}" ;;
    list) list_projects ;;
    status) if [[ -n "${1:-}" ]]; then local selected_path; selected_path="$(resolve_project "$1")" || exit 1; show_status "$selected_path"; else for_each_project show_status; fi ;;
    sync) for_each_project sync_project "${1:-}" ;;
    backup) for_each_project backup_project "${1:-}" ;;
    doctor) for_each_project doctor_project "${1:-}" ;;
    release) create_release "${1:-}" ;;
    *) usage >&2; die "Unknown command: $command" ;;
  esac
}

main "$@"
