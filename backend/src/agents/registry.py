"""Base y registro de los 10 agentes especializados."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentSpec:
    key: str
    display_name: str
    responsibility: str
    uses_llm: bool = True
    extra: dict = field(default_factory=dict)


AGENTS: dict[str, AgentSpec] = {
    "trend_intelligence": AgentSpec(
        "trend_intelligence",
        "Trend Intelligence",
        "Detecta tendencias comerciales (emergente/consolidada/saturada/pasajera).",
    ),
    "affiliate_discovery": AgentSpec(
        "affiliate_discovery",
        "Affiliate Discovery",
        "Encuentra productos con programa de afiliación real y enlaces válidos.",
    ),
    "product_intelligence": AgentSpec(
        "product_intelligence",
        "Product Intelligence",
        "Evalúa rentabilidad potencial con scoring explicable.",
        uses_llm=False,
    ),
    "market_strategy": AgentSpec(
        "market_strategy",
        "Market Strategy",
        "Decide cómo comercializar cada producto (público, canal, calendario).",
    ),
    "creative_studio": AgentSpec(
        "creative_studio",
        "Creative Studio",
        "Produce material promocional (títulos, descripciones, guiones).",
    ),
    "publishing_engine": AgentSpec(
        "publishing_engine",
        "Publishing Engine",
        "Distribuye contenido por canales autorizados (asistido o API oficial).",
        uses_llm=False,
    ),
    "conversion_tracker": AgentSpec(
        "conversion_tracker",
        "Conversion Tracker",
        "Registra clics, conversiones y comisiones atribuidas.",
        uses_llm=False,
    ),
    "revenue_optimizer": AgentSpec(
        "revenue_optimizer",
        "Revenue Optimizer",
        "Detecta campañas rentables/deficientes y propone mejoras.",
    ),
    "compliance_guardian": AgentSpec(
        "compliance_guardian",
        "Compliance Guardian",
        "Verifica reglas de afiliación, divulgación y derechos; bloquea infracciones.",
        uses_llm=False,
    ),
    "financial_intelligence": AgentSpec(
        "financial_intelligence",
        "Financial Intelligence",
        "Separa comisiones estimadas/pendientes/aprobadas/pagadas y gastos.",
        uses_llm=False,
    ),
}


def get_agent(key: str) -> AgentSpec | None:
    return AGENTS.get(key)


def list_agents() -> list[dict[str, Any]]:
    return [
        {
            "key": a.key,
            "display_name": a.display_name,
            "responsibility": a.responsibility,
            "uses_llm": a.uses_llm,
        }
        for a in AGENTS.values()
    ]


__all__ = ["AGENTS", "AgentSpec", "get_agent", "list_agents"]