#!/usr/bin/env python3
"""Decrypt an age vault in memory and launch one child process with selected API keys."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ALLOWED_KEYS = {
    "OPENAI_API_KEY",
    "GEMINI_API_KEY",
    "ANTHROPIC_API_KEY",
}
DEFAULT_VAULT = Path.home() / ".local" / "share" / "open-cli-termux" / "vault.age"


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in {"-h", "--help"}:
        print("Usage: python scripts/vault-run.py COMMAND [ARG ...]")
        print("Decrypts the local age vault in memory, then launches COMMAND.")
        return 0 if len(sys.argv) >= 2 else 2

    age = shutil.which("age")
    if age is None:
        print("[ERROR] age is not installed. Install it with: pkg install age", file=sys.stderr)
        return 2

    vault = Path(os.environ.get("OPEN_CLI_VAULT", str(DEFAULT_VAULT))).expanduser()
    if vault.is_symlink() or not vault.is_file():
        print(f"[ERROR] Vault not found or is a symlink: {vault}", file=sys.stderr)
        return 2
    if vault.stat().st_mode & 0o077:
        print("[ERROR] Vault permissions are too broad. Run: chmod 600 ~/.local/share/open-cli-termux/vault.age", file=sys.stderr)
        return 2

    try:
        # age prompts on the controlling terminal; decrypted bytes are captured in memory.
        result = subprocess.run(
            [age, "--decrypt", str(vault)],
            stdout=subprocess.PIPE,
            check=True,
        )
        data = json.loads(result.stdout.decode("utf-8"))
        if not isinstance(data, dict) or not data:
            raise ValueError("vault must contain a non-empty JSON object")
        if set(data) - ALLOWED_KEYS:
            raise ValueError("vault contains unsupported variable names")
        if any(not isinstance(k, str) or not isinstance(v, str) or not v for k, v in data.items()):
            raise ValueError("vault values must be non-empty strings")
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"[ERROR] Could not unlock or validate vault: {exc}", file=sys.stderr)
        return 1

    env = os.environ.copy()
    for name in ALLOWED_KEYS:
        env.pop(name, None)
    env.update(data)
    data.clear()
    # Replace this process so credentials are not retained in an extra Python parent.
    os.execvpe(sys.argv[1], sys.argv[1:], env)
    return 127


if __name__ == "__main__":
    raise SystemExit(main())
