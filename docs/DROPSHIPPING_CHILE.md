# YAZ · Dropshipping para Chile

## Qué hace este primer módulo

- Importa un catálogo de proveedor desde CSV (también permite escribir un producto a mano).
- Guarda cada ficha por usuario en la base local de YAZ.
- Busca publicaciones comparables en Mercado Libre Chile (sitio MLC), en modo de solo lectura.
- Calcula un escenario de margen usando el costo del proveedor y los costos que la persona ingresa.
- Muestra la fuente, la fecha de consulta y los datos que faltan.

## Qué no hace todavía

- No se conecta directamente a la cuenta Dropi. No se inventan endpoints ni se supone que la API está habilitada para una cuenta. La importación CSV es el camino inicial.
- No automatiza pedidos, pagos ni publicaciones.
- No declara productos “ganadores” ni promete ventas.
- No interpreta precios de catálogo de demostración como precios chilenos.

Cuando Dropi confirme el acceso API y entregue la documentación aplicable a la cuenta, el adaptador CSV se puede reemplazar o complementar con esa conexión oficial.

## Plantilla de catálogo CSV

La aplicación entiende estos encabezados:

`name,category,supplier_cost_clp,supplier_shipping_clp,stock,dispatch_days,source_url,supplier`

- `name`: nombre del producto.
- `category`: `perros` o `gatos`.
- `supplier_cost_clp`: costo unitario en pesos chilenos.
- `supplier_shipping_clp`: despacho en CLP; puede quedar vacío si se desconoce. Sin este dato no se calcula margen.
- `stock`, `dispatch_days`, `source_url`, `supplier`: opcionales.

Se pueden usar equivalentes comunes en español, por ejemplo `nombre`, `categoria`, `costo`, `envio`, `dias_despacho` y `url`.

## Cómo leer el margen

El cálculo usa:

`precio de escenario - costo proveedor - despacho - cargos porcentuales ingresados - reserva ingresada - publicidad ingresada`

Si no escribes precio de venta, el módulo usa la mediana de las publicaciones MLC como **escenario de referencia**, no como recomendación. La mediana no prueba demanda ni garantiza que el producto se venda. Impuestos, costos, comisiones, devoluciones, despacho y condiciones deben verificarse con datos reales antes de publicar.

## Seguridad

- No guardar Client Secret, Access Token o contraseña en el frontend, CSV o chat.
- No se incluyen las carpetas `.venv`, `node_modules`, bases de datos, registros ni archivos `.env` reales en la copia distribuible.
- Las claves locales se configuran solo en el backend. Las credenciales de ejemplo son marcadores y no sirven para conectarse.
