"""API de agentes: listado y ejecución con traza real."""

import json
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..agents import get_agent, list_agents
from ..ai.base import get_provider
from ..core.audit import record
from ..db.session import get_session
from ..models.orm import AuditEvent, Task
from .auth import CurrentUser

router = APIRouter(prefix="/agents", tags=["agents"])


@router.get("")
async def agents() -> dict:
    return {"agents": list_agents()}


@router.post("/{key}/run")
async def run(
    key: str,
    user: CurrentUser,
    session: Annotated[AsyncSession, Depends(get_session)],
    payload: dict[str, Any] | None = None,
) -> dict:
    spec = get_agent(key)
    if not spec:
        raise HTTPException(status_code=404, detail="Agente desconocido.")

    output: dict[str, Any] = {"agent": key, "responsibility": spec.responsibility}
    llm_note = ""
    if spec.uses_llm:
        try:
            provider = get_provider()
            system = f"Eres {spec.display_name}. {spec.responsibility} Responde en JSON."
            user_msg = json.dumps(payload or {}, ensure_ascii=False)
            text = await provider.chat(system, user_msg)
            output["llm"] = text
        except Exception as exc:  # Ollama no disponible u otro error
            llm_note = f"LLM no disponible: {exc}. Se devuelve salida determinista."
            output["llm"] = None
    else:
        output["llm"] = None

    # Traza real: auditoría + tarea en cola.
    session.add(
        AuditEvent(user_id=user.id, action=f"agent.run.{key}", detail=llm_note)
    )
    session.add(Task(user_id=user.id, kind=f"agent:{key}", payload=json.dumps(payload or {})))
    await session.commit()
    record("agent.run", user.id, {"agent": key, "llm_note": llm_note})

    output["llm_note"] = llm_note
    output["traced"] = True
    return output