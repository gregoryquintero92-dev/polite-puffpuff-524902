"""Helpers de fecha/hora para las columnas SQL TIMESTAMP WITHOUT TIME ZONE."""

from datetime import datetime, timezone


def utc_now_naive() -> datetime:
    """Devuelve la hora UTC sin tzinfo, compatible con DateTime(timezone=False)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
