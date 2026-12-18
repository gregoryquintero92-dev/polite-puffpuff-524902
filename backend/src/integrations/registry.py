"""Registro honesto de conectores y capacidades disponibles."""

from dataclasses import dataclass, field


@dataclass
class Capabilities:
    api: bool | str
    oauth: bool | str
    webhooks: bool | str
    read_products: str
    create_links: str
    metrics: str
    geo: str
    approval_required: bool
    status: str = "not_connected"
    notes: str = ""


@dataclass
class Connector:
    key: str
    display_name: str
    caps: Capabilities
    docs: str = ""
    extra: dict = field(default_factory=dict)


REGISTRY: dict[str, Connector] = {
    "dropi": Connector(
        key="dropi",
        display_name="Dropi Chile (catálogo)",
        docs="https://dropi.co/cl/",
        caps=Capabilities(
            api=False,
            oauth="por confirmar para esta cuenta",
            webhooks=False,
            read_products="importación CSV disponible",
            create_links="no aplica",
            metrics="pendiente",
            geo="CL",
            approval_required=True,
            status="manual_import",
            notes="La conexión directa no está configurada; no se inventan endpoints ni resultados. Importa el catálogo CSV del proveedor.",
        ),
    ),
    "hotmart": Connector(
        key="hotmart",
        display_name="Hotmart (afiliados)",
        docs="https://developers.hotmart.com/",
        caps=Capabilities(
            api=True,
            oauth=True,
            webhooks="pendiente",
            read_products="pendiente",
            create_links="pendiente",
            metrics="pendiente",
            geo="CL",
            approval_required=True,
            notes="En esta versión solo se comprueban credenciales; catálogo y enlaces no están implementados.",
        ),
    ),
    "mercadolibre": Connector(
        key="mercadolibre",
        display_name="Mercado Libre Chile (publicaciones)",
        docs="https://developers.mercadolibre.cl/",
        caps=Capabilities(
            api=True,
            oauth="Authorization Code + refresh token (requiere configuración HTTPS)",
            webhooks=False,
            read_products="búsqueda pública MLC",
            create_links="pendiente",
            metrics="algunas publicaciones informan ventas; no siempre",
            geo="CL",
            approval_required=True,
            notes="OAuth de vendedor implementado en backend; publicar/editar ítems aún no está implementado. La búsqueda pública de competencia no usa el token guardado.",
        ),
    ),
    "amazon": Connector(
        key="amazon",
        display_name="Amazon Associates",
        docs="https://affiliate-program.amazon.com/",
        caps=Capabilities(
            api="por verificar",
            oauth="por verificar",
            webhooks=False,
            read_products="por verificar",
            create_links="por verificar",
            metrics="por verificar",
            geo="por verificar",
            approval_required=True,
            notes="Conector heredado; validar disponibilidad y permisos antes de usar.",
        ),
    ),
    "impact": Connector(
        key="impact",
        display_name="Impact (afiliados)",
        docs="https://impact.com/",
        caps=Capabilities(
            api=True,
            oauth="por verificar",
            webhooks="por verificar",
            read_products="campañas, no catálogo de SKUs",
            create_links="enlaces de seguimiento",
            metrics="por verificar",
            geo="CL",
            approval_required=True,
            notes="La integración heredada se usa para campañas/enlaces; no para comparar precios de proveedores.",
        ),
    ),
}


def get_connector(key: str) -> Connector | None:
    return REGISTRY.get(key)


def list_capabilities() -> list[dict]:
    out = []
    for connector in REGISTRY.values():
        caps = connector.caps
        out.append(
            {
                "key": connector.key,
                "display_name": connector.display_name,
                "docs": connector.docs,
                "api": caps.api,
                "oauth": caps.oauth,
                "webhooks": caps.webhooks,
                "read_products": caps.read_products,
                "create_links": caps.create_links,
                "metrics": caps.metrics,
                "geo": caps.geo,
                "approval_required": caps.approval_required,
                "status": caps.status,
                "notes": caps.notes,
            }
        )
    return out


__all__ = ["REGISTRY", "Connector", "Capabilities", "get_connector", "list_capabilities"]
