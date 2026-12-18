# Integraciones — YAZ AFFILIATE AI

Cada conector declara capacidades **reales**. Ninguna plataforma se marca como
"conectada" hasta comprobar autenticación real.

## Estado actual

| Plataforma | Estado real |
|---|---|
| Mercado Libre | Búsqueda pública MLC activa. Ruta OAuth Authorization Code + refresh implementada en backend; requiere credenciales y un callback HTTPS desplegado. Crear/editar publicaciones aún no está implementado. |
| Instagram Reels | No conectado; publicación mediante API oficial aún pendiente. |
| Facebook Pages | No conectado; publicación mediante Video API aún pendiente. |
| Dropi | Catálogo manual/CSV disponible. La conexión directa depende de obtener y verificar la documentación y credenciales oficiales aplicables a la cuenta. |
| Runway | Generación de video aún no conectada. |

## OAuth de Mercado Libre

- Inicio autenticado: `GET /api/oauth/mercadolibre/authorize`.
- Callback: `GET /api/oauth/mercadolibre/callback`.
- Renovación rotativa: `POST /api/oauth/mercadolibre/refresh`.
- Variables privadas: `MERCADOLIBRE_APP_ID`, `MERCADOLIBRE_CLIENT_SECRET` y `MERCADOLIBRE_REDIRECT_URI`.
- El callback usa `state` aleatorio, de un solo uso y con expiración; intercambia el código en el servidor, valida `/users/me` y guarda tokens cifrados. Nunca se devuelven tokens al navegador.
- El Redirect URI debe ser la URL HTTPS pública exacta del callback una vez que el backend esté desplegado. No registrar una URL inventada ni la portada estática de Netlify.
- La versión actual no implementa PKCE: debe permanecer desactivado en DevCenter. Si se activa, hay que implementar `code_challenge`/`code_verifier` antes de autorizar.
- Mercado Libre indica que una app pendiente de revisión todavía no puede emitir tokens; la autorización real requiere que la app esté habilitada.
- Para publicar ítems se requerirá que la aplicación tenga autorización funcional de escritura para publicaciones y sincronización; la función de publicación todavía no está habilitada.

## Publicación automática objetivo

El alcance acordado es Mercado Libre + Instagram Reels + una Página de Facebook, con catálogo de Dropi por API oficial cuando se confirme el acceso y CSV/manual como respaldo. El modo futuro será automático solo después de pasar reglas configurables de stock, margen, datos requeridos, derechos de material y prevención de duplicados. La generación de video y las publicaciones sociales siguen pendientes de implementar y probar con credenciales reales.

## IA

- Ollama local (`qwen2.5:1.5b`).
- Ranuras de respaldo OpenAI-compatibles / Cloudflare (ver `.env.example`).