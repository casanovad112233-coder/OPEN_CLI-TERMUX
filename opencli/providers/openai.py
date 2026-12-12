"""OpenAI Responses API adapter; credentials are read only from environment."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from .base import ProviderError


class OpenAIProvider:
    name = "openai"

    def generate(self, messages: list[dict[str, str]], config: dict, timeout: int) -> str:
        key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not key:
            raise ProviderError("OPENAI_API_KEY is not set in the environment.")
        model = str(config.get("model", "")).strip()
        if not model:
            raise ProviderError("OpenAI model is not configured. Set [openai].model in ai.toml.")
        base = str(config.get("base_url", "https://api.openai.com/v1")).rstrip("/")
        prompt = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in messages)
        body = json.dumps({"model": model, "input": prompt}).encode()
        request = urllib.request.Request(base + "/responses", data=body, headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(1024).decode("utf-8", "replace")
            raise ProviderError(f"OpenAI API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise ProviderError(f"OpenAI API connection failed: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("OpenAI API returned invalid JSON.") from exc
        text = payload.get("output_text")
        if text:
            return str(text).strip()
        chunks = []
        for item in payload.get("output", []):
            for part in item.get("content", []):
                if part.get("type") == "output_text" and part.get("text"):
                    chunks.append(part["text"])
        if not chunks:
            raise ProviderError("OpenAI response contained no output text.")
        return "\n".join(chunks).strip()
