"""Provider interface and normalized errors."""
from __future__ import annotations

from typing import Protocol


class ProviderError(RuntimeError):
    """Raised when an AI provider cannot complete a request."""


class Provider(Protocol):
    name: str

    def generate(self, messages: list[dict[str, str]], config: dict, timeout: int) -> str:
        ...
