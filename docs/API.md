# API local de YAZ (resumen)

La API FastAPI se sirve bajo `/api`. Las rutas de usuario requieren el token de sesión de YAZ.

## Acceso y módulos heredados

- `POST /api/auth/register` — crear la primera cuenta owner o un usuario adicional.
- `POST /api/auth/login` — iniciar sesión.
- `GET /api/health` — estado del backend.
- `/api/accounts` — guardar/ver/eliminar conexiones de afiliados.
- `/api/research/run`, `/products`, `/inbox`, `/search-live` — funciones heredadas de afiliados/pruebas.

## Dropshipping mascotas Chile

- `GET /api/research/pet-catalog` — lista el catálogo CSV/manual del usuario.
- `POST /api/research/pet-catalog/import` — guarda hasta 500 fichas validadas por solicitud.
- `DELETE /api/research/pet-catalog/{item_id}` — elimina una ficha del usuario autenticado.
- `POST /api/research/pet-compare` — compara una ficha ingresada con una búsqueda pública MLC y calcula un escenario de costos.

Campos de producto: `name`, `category` (`perros` o `gatos`), `supplier`, `supplier_cost_clp`, `supplier_shipping_clp` (puede ser `null` si se desconoce), `stock`, `dispatch_days` y `source_url`.

Comparación: añade `query`, `sale_price_clp` (opcional), `marketplace_fee_pct`, `return_reserve_pct` y `advertising_cost_clp`.

La ficha del proveedor se considera manual/CSV. No hay conexión API directa a Dropi en esta versión. Si MLC no responde, `/pet-compare` no usa DummyJSON ni inventa publicaciones.
