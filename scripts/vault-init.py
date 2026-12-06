#!/usr/bin/env python3
"""Create an age passphrase-encrypted JSON vault without writing plaintext to disk."""
from __future__ import annotations

import getpass
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOWED_KEYS = (
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "ANTHROPIC_API_KEY",
)
DEFAULT_VAULT = Path.home() / ".local" / "share" / "open-cli-termux" / "vault.age"


def main() -> int:
    vault = Path(os.environ.get("OPEN_CLI_VAULT", str(DEFAULT_VAULT))).expanduser()
    if shutil.which("age") is None:
        print("[ERROR] age is not installed. Install it with: pkg install age", file=sys.stderr)
        return 2
    if vault.is_symlink():
        print("[ERROR] Refusing to write through a symlink.", file=sys.stderr)
        return 2
    if vault.exists():
        print(f"[ERROR] Vault already exists: {vault}\nNo overwrite performed.", file=sys.stderr)
        return 2

    values: dict[str, str] = {}
    print("Enter provider API keys. Input is hidden; leave unused providers blank.")
    for name in ALLOWED_KEYS:
        value = getpass.getpass(f"{name}: ").strip()
        if value:
            values[name] = value
    if not values:
        print("[ERROR] No API keys supplied; vault not created.", file=sys.stderr)
        return 2

    payload = json.dumps(values, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    vault.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # The default vault directory is dedicated to this application.
    if vault.parent == DEFAULT_VAULT.parent:
        os.chmod(vault.parent, 0o700)

    try:
        with tempfile.TemporaryDirectory(prefix=".vault-init-", dir=vault.parent) as tmp:
            encrypted = Path(tmp) / "vault.age"
            old_umask = os.umask(0o077)
            try:
                # age obtains the passphrase from the controlling terminal.
                subprocess.run(
                    ["age", "--encrypt", "--passphrase", "--output", str(encrypted)],
                    input=payload,
                    check=True,
                )
            finally:
                os.umask(old_umask)
            os.chmod(encrypted, 0o600)
            # link() gives atomic no-overwrite semantics on the same filesystem.
            os.link(encrypted, vault)
            os.chmod(vault, 0o600)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"[ERROR] Vault creation failed: {exc}", file=sys.stderr)
        return 1
    finally:
        # Drop references to plaintext bytes as soon as practical.
        values.clear()
        payload = b""

    print(f"[OK] Encrypted vault created: {vault}")
    print("[NOTE] The passphrase cannot be recovered. Keep an offline recovery plan.")
    print("[NOTE] The vault is intentionally outside the Git repository.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
