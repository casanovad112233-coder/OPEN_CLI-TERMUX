"""Google Gemini generateContent adapter; key is read from environment."""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from .base import ProviderError


class GeminiProvider:
    name = "gemini"

    def generate(self, messages: list[dict[str, str]], config: dict, timeout: int) -> str:
        key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not key:
            raise ProviderError("GEMINI_API_KEY is not set in the environment.")
        model = str(config.get("model", "")).strip()
        if not model:
            raise ProviderError("Gemini model is not configured. Set [gemini].model in ai.toml.")
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages if m["role"] != "system"]
        body = {"contents": contents}
        if system:
            body["systemInstruction"] = {"parts": [{"text": system}]}
        url = "https://generativelanguage.googleapis.com/v1beta/models/" + urllib.parse.quote(model, safe="") + ":generateContent"
        request = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": key}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(1024).decode("utf-8", "replace")
            raise ProviderError(f"Gemini API returned HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise ProviderError(f"Gemini API connection failed: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderError("Gemini API returned invalid JSON.") from exc
        try:
            return "\n".join(part["text"] for part in payload["candidates"][0]["content"]["parts"] if "text" in part).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise ProviderError("Gemini response did not contain candidate text.") from exc
