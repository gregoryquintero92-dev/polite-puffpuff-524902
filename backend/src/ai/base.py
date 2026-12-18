"""Interfaz común de proveedor de IA."""

from typing import Protocol


class AIProvider(Protocol):
    name: str

    async def chat(self, system: str, user: str) -> str:
        ...


def get_provider() -> AIProvider:
    from ..core.config import get_settings
    from .ollama_provider import OllamaProvider

    settings = get_settings()
    if settings.ai_provider == "ollama":
        return OllamaProvider(settings.ollama_host, settings.ollama_model)
    return OllamaProvider(settings.ollama_host, settings.ollama_model)