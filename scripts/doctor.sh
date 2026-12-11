#!/data/data/com.termux/files/usr/bin/bash
set -u

for c in git ssh python node npm gh; do
  if command -v "$c" >/dev/null 2>&1; then
    echo "[OK] $c"
  else
    echo "[MISSING] $c"
  fi
done

echo "SSH fingerprint:"
pubkey="$HOME/.ssh/id_ed25519.pub"
if command -v ssh-keygen >/dev/null 2>&1 && [[ -f "$pubkey" ]]; then
  ssh-keygen -lf "$pubkey" || echo "[WARN] Could not read the public key."
else
  echo "[INFO] No Ed25519 public key found at $pubkey"
fi
