#!/data/data/com.termux/files/usr/bin/bash
set -u
for cmd in git ssh python node npm gh; do
  if command -v "$cmd" >/dev/null 2>&1; then
    echo "[OK] $cmd: $(command -v "$cmd")"
  else
    echo "[MISSING] $cmd"
  fi
done
echo "SSH public key:"
[ -f "$HOME/.ssh/id_ed25519.pub" ] && ssh-keygen -lf "$HOME/.ssh/id_ed25519.pub"
