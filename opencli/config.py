"""Non-secret AI configuration loading for OPEN_CLI-TERMUX."""
from __future__ import annotations

import os
import tomllib
from pathlib import Path


def config_path() -> Path:
    root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "open-cli" / "ai.toml"


def default_config() -> str:
    return '''# OPEN_CLI-TERMUX AI configuration. No API keys belong in this file.\n[chat]\ndefault_provider = "local"\ntimeout_seconds = 90\n\n[local]\n# llama.cpp server OpenAI-compatible API base URL\nbase_url = "http://127.0.0.1:8080/v1"\nmodel = ""\n\n[openai]\n# Set OPENAI_API_KEY in the Termux environment.\nbase_url = "https://api.openai.com/v1"\nmodel = ""\n\n[gemini]\n# Set GEMINI_API_KEY in the Termux environment.\nmodel = ""\n'''


def init_config(path: Path | None = None) -> Path:
    target = path or config_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        target.parent.chmod(0o700)
    except OSError:
        pass
    if target.exists():
        raise FileExistsError(f"Configuration already exists: {target}")
    fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(default_config())
    return target


def load_config(path: Path | None = None) -> dict:
    target = path or config_path()
    if not target.exists():
        raise FileNotFoundError(f"AI config not found. Run: python -m opencli init (expected {target})")
    with target.open("rb") as handle:
        data = tomllib.load(handle)
    for section in ("chat", "local", "openai", "gemini"):
        if not isinstance(data.get(section, {}), dict):
            raise ValueError(f"Invalid configuration section: [{section}]")
    timeout = data.get("chat", {}).get("timeout_seconds", 90)
    if not isinstance(timeout, int) or not 5 <= timeout <= 300:
        raise ValueError("chat.timeout_seconds must be an integer between 5 and 300")
    return data
