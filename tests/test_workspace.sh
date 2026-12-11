#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export HOME="$TMP/home"
export XDG_CONFIG_HOME="$TMP/config"
mkdir -p "$HOME/project"
git -C "$HOME/project" init -q
git -C "$HOME/project" config user.name "Workspace Test"
git -C "$HOME/project" config user.email "workspace-test@example.invalid"
printf 'test\n' > "$HOME/project/README.md"
git -C "$HOME/project" add README.md
git -C "$HOME/project" commit -qm "test: initial commit"

bash "$ROOT/scripts/workspace.sh" register sample "$HOME/project" >/dev/null
bash "$ROOT/scripts/workspace.sh" list | grep -q 'sample'
bash "$ROOT/scripts/workspace.sh" status sample >/dev/null
bash "$ROOT/scripts/workspace.sh" doctor sample >/dev/null 2>&1 || true
if bash "$ROOT/scripts/workspace.sh" status missing >/dev/null 2>&1; then
  echo "Expected unknown project lookup to fail." >&2
  exit 1
fi
if bash "$ROOT/scripts/workspace.sh" register 'bad/name' "$HOME/project" >/dev/null 2>&1; then
  echo "Expected invalid project name to fail." >&2
  exit 1
fi
bash "$ROOT/scripts/workspace.sh" register sample "$HOME/project" >/dev/null
[[ "$(wc -l < "$XDG_CONFIG_HOME/open-cli/projects.tsv" | tr -d ' ')" == "1" ]]
echo "Workspace manager smoke tests passed."
