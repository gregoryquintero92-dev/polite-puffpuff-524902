"""Conectores comerciales (FASE 4)."""

from .registry import (
    REGISTRY,
    Capabilities,
    Connector,
    get_connector,
    list_capabilities,
)

__all__ = [
    "REGISTRY",
    "Connector",
    "Capabilities",
    "get_connector",
    "list_capabilities",
]