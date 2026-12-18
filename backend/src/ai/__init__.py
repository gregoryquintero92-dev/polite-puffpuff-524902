"""Adaptadores de IA intercambiables (ollama, openai-compatibles)."""

from .base import AIProvider, get_provider

__all__ = ["AIProvider", "get_provider"]