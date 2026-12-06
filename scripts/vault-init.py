#!/usr/bin/env python3
"""Create a passphrase-encrypted age vault without writing plaintext secrets to disk."""
from __future__ import annotations

import argparse
import getpass
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOWED_KEYS = ("OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY")
DEFAULT_VAULT = Path.home() / ".local" / "share" / "open-cli-termux" / "vault.age"


def _reject_symlink_components(path: Path) -> None:
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise ValueError(f"Refusing symlink path component: {current}")


def _prepare_parent(vault: Path) -> None:
    repo_root = Path(__file__).resolve().parents[1]
    if vault.resolve().is_relative_to(repo_root):
        raise ValueError("Vault must be stored outside the Git repository")
    parent = vault.parent
    _reject_symlink_components(parent)
    if not parent.exists():
        if vault == DEFAULT_VAULT:
            parent.mkdir(parents=True, mode=0o700, exist_ok=True)
            os.chmod(parent, 0o700)
        else:
            raise ValueError("Custom vault parent must already exist with private permissions")
    if not parent.is_dir():
        raise ValueError("Vault parent is not a directory")
    if parent.stat().st_mode & 0o077:
        raise ValueError("Vault parent permissions must be 0700 or stricter")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Create an encrypted local API-key vault. Secrets are never accepted as command-line arguments."
    )
    parser.parse_args(argv)

    vault = Path(os.environ.get("OPEN_CLI_VAULT", str(DEFAULT_VAULT))).expanduser()
    try:
        _reject_symlink_components(vault)
        if shutil.which("age") is None:
            print("[ERROR] age is not installed. Install it with: pkg install age", file=sys.stderr)
            return 2
        if vault.exists():
            print("[ERROR] Vault already exists; refusing to overwrite.", file=sys.stderr)
            return 2
        _prepare_parent(vault)

        values: dict[str, str] = {}
        print("Enter provider API keys. Input is hidden; leave unused providers blank.")
        for name in ALLOWED_KEYS:
            value = getpass.getpass(f"{name}: ")
            if value and not value.isspace():
                values[name] = value
        if not values:
            print("[ERROR] No API keys supplied; vault not created.", file=sys.stderr)
            return 2

        payload = json.dumps(values, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
        with tempfile.TemporaryDirectory(prefix=".vault-init-", dir=vault.parent) as tmp:
            encrypted = Path(tmp) / "vault.age"
            old_umask = os.umask(0o077)
            try:
                subprocess.run(
                    ["age", "--encrypt", "--passphrase", "--output", str(encrypted)],
                    input=payload,
                    check=True,
                )
            finally:
                os.umask(old_umask)
            os.chmod(encrypted, 0o600)
            # Hard-link creation is atomic and fails rather than overwriting an existing path.
            os.link(encrypted, vault)
            os.chmod(vault, 0o600)

        print("[OK] Encrypted vault created.")
        print("[NOTE] The passphrase cannot be recovered; keep a separate offline recovery plan.")
        return 0
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"[ERROR] Vault creation failed: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\n[ABORTED] No vault was created.", file=sys.stderr)
        return 130
    finally:
        # Python cannot guarantee zeroization of immutable strings/bytes.
        if "values" in locals():
            values.clear()
        if "payload" in locals():
            payload = b""


if __name__ == "__main__":
    raise SystemExit(main())
