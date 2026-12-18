"""Motor de automatización (FASE 10)."""

from .engine import (
    AUTONOMY_LEVELS,
    create_automation,
    is_killed,
    list_automations,
    process_queue,
    set_kill_switch,
    tick,
    toggle_automation,
)

__all__ = [
    "AUTONOMY_LEVELS",
    "create_automation",
    "is_killed",
    "list_automations",
    "process_queue",
    "set_kill_switch",
    "tick",
    "toggle_automation",
]