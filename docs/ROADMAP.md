# Hoja de ruta — YAZ para dropshipping de mascotas en Chile

## Disponible en esta copia

- [x] Conservar la aplicación base de afiliados y su acceso.
- [x] Importar catálogo de proveedor por CSV o ingresar un producto manualmente.
- [x] Guardar el catálogo por usuario en la base local.
- [x] Buscar publicaciones comparables en Mercado Libre Chile (MLC), solo lectura.
- [x] Mostrar fuente y datos faltantes.
- [x] Calcular escenario de costos/margen sin inventar valores cuando falta el despacho.
- [x] Etiquetar datos de demostración como demostración.
- [x] Quitar credenciales y usuario predeterminados de la copia adaptada.

## Pendiente antes de llamarla integración completa

- [ ] Confirmar con Dropi si la cuenta del usuario tiene API REST habilitada y obtener documentación oficial aplicable. Mientras tanto se usa CSV.
- [ ] Ajustar el importador al CSV real que exporta la cuenta Dropi, usando una muestra sin datos personales.
- [ ] Verificar límites, campos y comportamiento actuales de la API MLC con pruebas de lectura controladas.
- [ ] Definir costos reales de la tienda: comisiones, pasarela, devoluciones, impuestos/cargos pertinentes y publicidad.
- [x] Añadir pruebas de integración locales para catálogo por usuario y comparación MLC simulada (sin llamadas externas).
- [ ] Probar lectura en un entorno autorizado de MLC y, si corresponde, Dropi con credenciales propias.
- [ ] Reforzar autenticación/OAuth, renovación y revocación de tokens antes de un despliegue público.

## Decisión de seguridad

La primera versión no publica anuncios, no compra productos y no crea pedidos. Las decisiones comerciales y cualquier acción externa requieren revisión humana.
