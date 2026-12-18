"""Motor de automatización autónoma.

- 3 modos: assisted | supervised | autonomous.
- Interruptor general de emergencia (kill switch) persistido en archivo.
- Cola ligera (tabla tasks) con idempotencia por estado.
- Ningún agente puede gastar dinero: no existe ruta de pago.
"""

import json
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import get_data_dir
from ..models.orm import Automation, Task
from ..services.research import run_research

AUTONOMY_LEVELS = ["assisted", "supervised", "autonomous"]
KILL_FILE = get_data_dir() / "kill_switch.json"

DEFAULT_CANDIDATES = [
    {
        "platform": "test",
        "title": "Producto ganador (prueba)",
        "demand": 0.9,
        "commission": 0.8,
        "conversion": 0.7,
        "competition": 0.6,
        "quality": 0.8,
        "risk": 0.9,
    }
]


def set_kill_switch(active: bool) -> None:
    KILL_FILE.parent.mkdir(parents=True, exist_ok=True)
    KILL_FILE.write_text(json.dumps({"killed": active}), encoding="utf-8")


def is_killed() -> bool:
    if not KILL_FILE.exists():
        return False
    try:
        return bool(json.loads(KILL_FILE.read_text(encoding="utf-8")).get("killed"))
    except Exception:
        return False


async def create_automation(
    session: AsyncSession, user_id: str, name: str, mode: str, rules: dict[str, Any]
) -> dict:
    if mode not in AUTONOMY_LEVELS:
        mode = "assisted"
    auto = Automation(
        user_id=user_id,
        name=name,
        mode=mode,
        enabled=False,
        rules=json.dumps(rules, ensure_ascii=False),
    )
    session.add(auto)
    await session.commit()
    return {"id": auto.id, "name": auto.name, "mode": auto.mode, "enabled": auto.enabled}


async def list_automations(session: AsyncSession, user_id: str) -> list[dict]:
    rows = await session.scalars(
        select(Automation).where(Automation.user_id == user_id)
    )
    return [
        {"id": a.id, "name": a.name, "mode": a.mode, "enabled": a.enabled}
        for a in rows
    ]


async def toggle_automation(
    session: AsyncSession, user_id: str, auto_id: str, enabled: bool
) -> dict:
    auto = await session.get(Automation, auto_id)
    if not auto or auto.user_id != user_id:
        return {"ok": False, "error": "not_found"}
    if is_killed():
        return {"ok": False, "error": "kill_switch_active"}
    auto.enabled = enabled
    await session.commit()
    return {"ok": True, "id": auto.id, "enabled": auto.enabled}


async def process_queue(
    session: AsyncSession, user_id: str, limit: int = 10
) -> dict:
    """Procesa tareas queued de forma idempotente. No ejecuta pagos."""
    if is_killed():
        return {"processed": 0, "reason": "kill_switch_active"}
    rows = await session.scalars(
        select(Task)
        .where(Task.user_id == user_id, Task.status == "queued")
        .limit(limit)
    )
    processed = 0
    for task in rows:
        task.status = "running"
        task.attempts += 1
        # Aquí se encolarían acciones reales (investigación, creative, etc.).
        task.status = "done"
        processed += 1
    await session.commit()
    return {"processed": processed}


async def tick(session: AsyncSession, user_id: str) -> dict:
    """Revisa automatizaciones habilitadas y ejecuta las que tocan por intervalo.

    Deja productos ganadores con su enlace de afiliado en la bandeja (inbox).
    No publica ni gasta dinero.
    """
    if is_killed():
        return {"ran": 0, "reason": "kill_switch_active"}
    rows = await session.scalars(
        select(Automation).where(
            Automation.user_id == user_id, Automation.enabled.is_(True)
        )
    )
    now = datetime.now(timezone.utc)
    ran = 0
    for auto in rows:
        try:
            rules = json.loads(auto.rules or "{}")
        except Exception:
            rules = {}
        interval = float(rules.get("interval_minutes", 15))
        last = rules.get("_last_run")
        due = True
        if last:
            try:
                last_dt = datetime.fromisoformat(last)
                due = (now - last_dt).total_seconds() >= interval * 60
            except Exception:
                due = True
        if not due:
            continue
        candidates = rules.get("candidates") or DEFAULT_CANDIDATES
        min_score = float(rules.get("min_score", 50))
        await run_research(session, user_id, candidates, min_score)
        rules["_last_run"] = now.isoformat()
        auto.rules = json.dumps(rules, ensure_ascii=False)
        session.add(
            Task(user_id=user_id, kind=f"tick:{auto.id}", payload=json.dumps(rules))
        )
        ran += 1
    await session.commit()
    return {"ran": ran}