"""Explicit provider routing. No silent cloud fallback or surprise API charges."""
from __future__ import annotations

from .providers.base import ProviderError
from .providers.local import LocalProvider
from .providers.openai import OpenAIProvider
from .providers.gemini import GeminiProvider


PROVIDERS = {"local": LocalProvider, "openai": OpenAIProvider, "gemini": GeminiProvider}


def generate(provider_name: str, messages: list[dict[str, str]], config: dict) -> str:
    if provider_name not in PROVIDERS:
        raise ProviderError(f"Unknown provider '{provider_name}'. Choose: {', '.join(PROVIDERS)}")
    provider_config = config.get(provider_name, {})
    timeout = config.get("chat", {}).get("timeout_seconds", 90)
    return PROVIDERS[provider_name]().generate(messages, provider_config, timeout)
