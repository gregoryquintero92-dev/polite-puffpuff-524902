"""Investigación prudente de productos para dropshipping en Chile.

La ficha del proveedor llega de una importación CSV o de datos ingresados por
la persona. La comparación de competencia usa únicamente publicaciones MLC;
si Mercado Libre no entrega datos, el servicio no rellena resultados ficticios.
"""

from datetime import datetime, timezone
from statistics import median
from typing import Any

from ..integrations.mercadolibre import search_mercadolibre


def calculate_economics(
    *,
    supplier_cost_clp: float,
    supplier_shipping_clp: float | None,
    sale_price_clp: float | None,
    marketplace_fee_pct: float = 0.0,
    return_reserve_pct: float = 0.0,
    advertising_cost_clp: float = 0.0,
) -> dict[str, Any]:
    """Calcula un escenario con los costos informados, sin inventar los que falten."""
    shipping_known = supplier_shipping_clp is not None
    shipping = float(supplier_shipping_clp) if shipping_known else 0.0
    fixed_costs = float(supplier_cost_clp) + shipping + float(advertising_cost_clp)
    variable_pct = float(marketplace_fee_pct) + float(return_reserve_pct)
    break_even = None
    if shipping_known and variable_pct < 100:
        break_even = round(fixed_costs / (1 - variable_pct / 100))

    sale = float(sale_price_clp) if sale_price_clp is not None and sale_price_clp > 0 else None
    fee = round(sale * float(marketplace_fee_pct) / 100) if sale is not None else None
    reserve = round(sale * float(return_reserve_pct) / 100) if sale is not None else None

    if sale is None:
        total = profit = margin = None
        note = "Ingresa un precio de venta o usa la mediana MLC como escenario de referencia."
    elif not shipping_known:
        total = profit = margin = None
        note = "Falta el costo de despacho del proveedor; no calculo margen ni punto de equilibrio hasta conocerlo."
    else:
        total = fixed_costs + float(fee or 0) + float(reserve or 0)
        profit = sale - total
        margin = profit / sale * 100
        note = "Estimación con los costos ingresados; no incluye cargos o impuestos que no hayas agregado."

    return {
        "sale_price_clp": round(sale) if sale is not None else None,
        "price_basis": "precio_ingresado" if sale is not None else "sin_precio_de_venta",
        "supplier_cost_clp": round(float(supplier_cost_clp)),
        "supplier_shipping_clp": round(shipping) if shipping_known else None,
        "advertising_cost_clp": round(float(advertising_cost_clp)),
        "marketplace_fee_pct": round(float(marketplace_fee_pct), 2),
        "return_reserve_pct": round(float(return_reserve_pct), 2),
        "marketplace_fee_clp": fee,
        "return_reserve_clp": reserve,
        "total_cost_clp": round(total) if total is not None else None,
        "estimated_profit_clp": round(profit) if profit is not None else None,
        "estimated_margin_pct": round(margin, 2) if margin is not None else None,
        "break_even_price_clp": break_even,
        "note": note,
    }


async def compare_pet_product(payload: dict[str, Any], limit: int = 10) -> dict[str, Any]:
    """Busca competencia en Mercado Libre Chile y calcula un escenario de margen."""
    product_name = str(payload.get("name") or payload.get("product_name") or "").strip()
    query = str(payload.get("query") or product_name).strip()
    if not product_name or not query:
        raise ValueError("Escribe el nombre del producto y qué buscar en Mercado Libre.")

    competitors = await search_mercadolibre(query, limit)
    competitors = [item for item in competitors if item.get("url") and item.get("title")]
    clp_prices = []
    for item in competitors:
        try:
            price = float(item.get("price") or 0)
        except (TypeError, ValueError):
            continue
        if item.get("currency_id") == "CLP" and price > 0:
            clp_prices.append(price)
    market_median = round(median(clp_prices)) if clp_prices else None

    user_sale_price = payload.get("sale_price_clp")
    uses_user_price = user_sale_price is not None and float(user_sale_price) > 0
    scenario_price = float(user_sale_price) if uses_user_price else market_median
    economics = calculate_economics(
        supplier_cost_clp=float(payload["supplier_cost_clp"]),
        supplier_shipping_clp=(
            float(payload["supplier_shipping_clp"])
            if payload.get("supplier_shipping_clp") is not None
            else None
        ),
        sale_price_clp=scenario_price,
        marketplace_fee_pct=float(payload.get("marketplace_fee_pct", 0)),
        return_reserve_pct=float(payload.get("return_reserve_pct", 0)),
        advertising_cost_clp=float(payload.get("advertising_cost_clp", 0)),
    )
    if uses_user_price:
        economics["price_basis"] = "precio_ingresado"
    elif market_median is not None:
        economics["price_basis"] = "mediana_competencia_mlc"
        economics["note"] = "La mediana es solo una referencia de publicaciones; no es una recomendación de precio ni garantiza ventas."

    missing_data = []
    if payload.get("supplier_shipping_clp") is None:
        missing_data.append("Costo de despacho del proveedor no informado; no se calcula margen.")
    if payload.get("stock") is None:
        missing_data.append("Stock del proveedor no informado.")
    if payload.get("dispatch_days") is None:
        missing_data.append("Plazo de despacho del proveedor no informado.")
    if not competitors:
        missing_data.append("Mercado Libre no devolvió publicaciones para esta búsqueda.")
    if not clp_prices and competitors:
        missing_data.append("No hubo precios CLP suficientes para calcular la mediana.")

    return {
        "product_name": product_name,
        "category": payload.get("category", "perros"),
        "query": query,
        "supplier": payload.get("supplier", "Dropi"),
        "supplier_stock": payload.get("stock", payload.get("supplier_stock")),
        "dispatch_days": payload.get("dispatch_days"),
        "market_source": "Mercado Libre Chile (MLC)",
        "market_checked_at": datetime.now(timezone.utc).isoformat(),
        "competitor_count": len(competitors),
        "median_competitor_price_clp": market_median,
        "economics": economics,
        "missing_data": missing_data,
        "competitors": competitors[:limit],
        "disclaimer": "La ficha del proveedor se ingresó o importó manualmente; Dropi no está conectado por API en esta versión. Verifica stock, despacho, cargos y condiciones antes de vender.",
    }


__all__ = ["calculate_economics", "compare_pet_product"]
