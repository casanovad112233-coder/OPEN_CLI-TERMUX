#!/data/data/com.termux/files/usr/bin/bash
set -u
for c in git ssh python node npm gh; do
  command -v "$c" >/dev/null 2>&1 &&
    echo "[OK] $c" || echo "[MISSING] $c"
done
echo "SSH fingerprint:"
ssh-keygen -lf "$HOME/.ssh/id_ed25519.pub"
