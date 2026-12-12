"""Local llama.cpp server adapter using its OpenAI-compatible endpoint."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from .base import ProviderError


class LocalProvider:
    name = "local"

    def generate(self, messages: list[dict[str, str]], config: dict, timeout: int) -> str:
        base = str(config.get("base_url", "http://127.0.0.1:8080/v1")).rstrip("/")
        model = str(config.get("model", "")).strip()
        if not model:
            raise ProviderError("Local model is not configured. Set [local].model in ai.toml.")
        return _chat_completion(base + "/chat/completions", model, messages, timeout)


def _chat_completion(url: str, model: str, messages: list[dict[str, str]], timeout: int) -> str:
    body = json.dumps({"model": model, "messages": messages, "stream": False}).encode()
    request = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as exc:
        raise ProviderError(f"Local AI server unavailable: {exc}") from exc
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ProviderError("Local AI server returned invalid JSON.") from exc
    try:
        return str(payload["choices"][0]["message"]["content"]).strip()
    except (KeyError, IndexError, TypeError) as exc:
        raise ProviderError("Local AI response did not contain choices[0].message.content.") from exc
