#!/usr/bin/env python3
"""Unlock an age vault in memory and launch one command with allowlisted API keys."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

ALLOWED_KEYS = {"OPENAI_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY"}
DEFAULT_VAULT = Path.home() / ".local" / "share" / "open-cli-termux" / "vault.age"
SAFE_ENV_KEYS = {
    "HOME", "PATH", "PREFIX", "TMPDIR", "TMP", "TEMP", "TERM", "LANG",
    "LC_ALL", "COLORTERM", "LD_LIBRARY_PATH", "LD_PRELOAD",
    "ANDROID_ROOT", "ANDROID_DATA", "EXTERNAL_STORAGE",
}


def _reject_symlink_components(path: Path) -> None:
    current = Path(path.anchor)
    for part in path.parts[1:]:
        current = current / part
        if current.is_symlink():
            raise ValueError("vault path contains a symlink component")


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("vault contains duplicate JSON keys")
        result[key] = value
    return result


def _load_vault(vault: Path, age: str) -> dict[str, str]:
    _reject_symlink_components(vault)
    repo_root = Path(__file__).resolve().parents[1]
    if vault.resolve().is_relative_to(repo_root):
        raise ValueError("Vault must be stored outside the Git repository")
    if vault.is_symlink() or not vault.is_file():
        raise ValueError("vault is missing, not a regular file, or is a symlink")
    parent_info = vault.parent.stat()
    if not stat.S_ISDIR(parent_info.st_mode) or stat.S_IMODE(parent_info.st_mode) & 0o077:
        raise ValueError("vault parent directory permissions must be 0700 or stricter")
    info = vault.stat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("vault must be a regular file")
    if hasattr(os, "getuid") and info.st_uid != os.getuid():
        raise ValueError("vault is not owned by the current user")
    if stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError("vault permissions are too broad; set mode 0600")

    result = subprocess.run([age, "--decrypt", str(vault)], stdout=subprocess.PIPE, check=True)
    data = json.loads(result.stdout.decode("utf-8"), object_pairs_hook=_unique_object)
    if not isinstance(data, dict) or not data:
        raise ValueError("vault must contain a non-empty JSON object")
    if set(data) - ALLOWED_KEYS:
        raise ValueError("vault contains unsupported variable names")
    if any(not isinstance(value, str) or not value for value in data.values()):
        raise ValueError("vault values must be non-empty strings")
    return data  # type: ignore[return-value]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run one command with API keys decrypted from the local age vault."
    )
    parser.add_argument("command", nargs=argparse.REMAINDER, help="command and its arguments")
    args = parser.parse_args(argv)
    if not args.command:
        parser.error("a command is required")

    age = shutil.which("age")
    if age is None:
        print("[ERROR] age is not installed. Install it with: pkg install age", file=sys.stderr)
        return 2

    vault = Path(os.environ.get("OPEN_CLI_VAULT", str(DEFAULT_VAULT))).expanduser()
    try:
        data = _load_vault(vault, age)
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"[ERROR] Could not unlock or validate vault: {exc}", file=sys.stderr)
        return 1

    # Do not pass arbitrary inherited variables (which may contain unrelated secrets)
    # to the child. Keep only the small runtime set needed by Termux and common CLIs.
    env = {key: value for key, value in os.environ.items() if key in SAFE_ENV_KEYS}
    env.update(data)
    data.clear()
    try:
        os.execvpe(args.command[0], args.command, env)
    except OSError as exc:
        env.clear()
        print(f"[ERROR] Could not execute command: {exc}", file=sys.stderr)
        return 127


if __name__ == "__main__":
    raise SystemExit(main())
