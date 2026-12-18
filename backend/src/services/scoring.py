"""Scoring determinista y explicable (no usa LLM)."""

from dataclasses import dataclass

WEIGHTS = {
    "demand": 25,
    "commission": 20,
    "conversion": 20,
    "competition": 15,
    "quality": 10,
    "risk": 10,
}


@dataclass
class ScoreInput:
    demand: float  # 0..1
    commission: float  # 0..1
    conversion: float  # 0..1
    competition: float  # 0..1 (1 = poca competencia)
    quality: float  # 0..1
    risk: float  # 0..1 (1 = bajo riesgo)


def _clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def score_product(inp: ScoreInput) -> dict:
    parts = {
        "demand": _clamp(inp.demand) * WEIGHTS["demand"],
        "commission": _clamp(inp.commission) * WEIGHTS["commission"],
        "conversion": _clamp(inp.conversion) * WEIGHTS["conversion"],
        "competition": _clamp(inp.competition) * WEIGHTS["competition"],
        "quality": _clamp(inp.quality) * WEIGHTS["quality"],
        "risk": _clamp(inp.risk) * WEIGHTS["risk"],
    }
    total = round(sum(parts.values()), 2)
    return {"score": total, "breakdown": {k: round(v, 2) for k, v in parts.items()}}


def classify_trend(growth: float, volume: float) -> str:
    """Clasifica una tendencia a partir de crecimiento y volumen (0..1)."""
    if volume < 0.2:
        return "emerging"
    if growth > 0.5 and volume >= 0.6:
        return "consolidated"
    if growth <= 0.1 and volume >= 0.6:
        return "saturated"
    if growth > 0.3 and volume < 0.4:
        return "fleeting"
    return "consolidated"