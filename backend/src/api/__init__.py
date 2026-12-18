"""API — routers por dominio."""

from .accounts import router as accounts_router
from .agents import router as agents_router
from .analytics import router as analytics_router
from .auth import router as auth_router
from .automation import router as automation_router
from .creative import router as creative_router
from .dashboard import router as dashboard_router
from .filter import router as filter_router
from .health import router as health_router
from .integrations import router as integrations_router
from .oauth import router as oauth_router
from .publish import router as publish_router
from .research import router as research_router

__all__ = [
    "accounts_router",
    "agents_router",
    "analytics_router",
    "auth_router",
    "automation_router",
    "creative_router",
    "dashboard_router",
    "filter_router",
    "health_router",
    "integrations_router",
    "oauth_router",
    "publish_router",
    "research_router",
]