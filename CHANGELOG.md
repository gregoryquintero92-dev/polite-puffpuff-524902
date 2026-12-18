# Changelog

## [0.16.1] — Timestamps UTC compatibles con PostgreSQL

- Convierte las marcas de tiempo generadas por YAZ a UTC sin zona horaria al persistir en columnas `TIMESTAMP WITHOUT TIME ZONE` ya existentes.
- Aplica a registros, importación de catálogo y actualización de filtros; no requiere alterar el esquema de la base.
- Configura SQLAlchemy con `hide_parameters=True` para evitar imprimir valores enlazados en parámetros SQL y añade una prueba de regresión.
- Verificación local: 47 pruebas backend, Ruff, Black, compileall, build Vite y E2E Chromium con SQLite persistente pasan; el flujo local valida registro e inicio de sesión.
- La validación final contra el PostgreSQL de Render queda pendiente de subir y desplegar esta corrección.

## [0.16.0] — Vista previa gratuita en Render

- Añade Dockerfile multi-stage para compilar Vite y servir frontend/API desde FastAPI en el mismo origen.
- Añade `.dockerignore` para no enviar `.env`, claves, bases de datos, `node_modules` ni datos locales al build.
- Añade Blueprint `render.yaml` con servicio web y PostgreSQL gratuitos para evaluación, comprobación `/api/health` y despliegue manual.
- El endpoint de salud acepta GET y HEAD para monitores externos como UptimeRobot.
- Normaliza URLs `postgres://`/`postgresql://` a `postgresql+asyncpg://` para SQLAlchemy.
- Documenta límites de Render Free: suspensión por inactividad y base de datos con vencimiento; no se ha creado ni publicado un servicio.
- Build real de imagen Docker y deploy remoto quedan pendientes: Docker no está instalado en este entorno y el repositorio remoto necesita el código fuente completo.

## [0.15.0] — Base OAuth de vendedor Mercado Libre

- Añade Authorization Code OAuth en backend con `state` aleatorio, hash persistido, expiración y uso único.
- Intercambia el código en servidor, verifica `/users/me`, cifra Access/Refresh Tokens y añade endpoint de renovación rotativa.
- Añade estado de configuración y botón OAuth en Conexiones; queda deshabilitado hasta que el backend tenga credenciales y Redirect URI HTTPS.
- No publica ni modifica ítems todavía. PKCE debe permanecer desactivado hasta implementar ese soporte; webhooks y tópicos siguen sin configurar.
- Verificación local de esta fase: backend 41 pruebas, Ruff/Black/compileall y build Vite pasan; E2E Chromium local valida login, navegación y estado OAuth no configurado.
- La autorización real de Mercado Libre queda pendiente de credenciales, aprobación de la app y despliegue HTTPS.

## [0.14.0] — Guía integrada de uso

- Añade la sección “Cómo funciona” a la navegación y una guía en español del flujo de dropshipping.
- Explica la fórmula y los datos faltantes del escenario económico, el formato/límites del CSV y el estado real de las integraciones.
- Distingue los módulos de afiliados heredados, la búsqueda de demostración y las pantallas que aún muestran “Módulo preparado”.

## [0.13.0] — Dropshipping mascotas Chile (primera adaptación)

- Conserva la aplicación y añade catálogo CSV/manual para productos de perros y gatos.
- Añade comparación de publicaciones de Mercado Libre Chile (MLC) en solo lectura.
- Añade cálculo de escenario de margen que no calcula ganancias si faltan costos esenciales.
- Identifica explícitamente la fuente de demostración antigua y corrige el mensaje que la llamaba “datos reales”.
- Elimina credenciales y usuarios predeterminados de los scripts de preparación en la copia adaptada.
- Dropi API directa queda pendiente de confirmar acceso/documentación de la cuenta.
- Pruebas de catálogo por usuario y comparación con datos MLC simulados; 36 pruebas backend pasan.
- Frontend compilado con Vite 6.4.6; auditoría npm sin vulnerabilidades conocidas en el lockfile.
- Dependencias `greenlet` y `bcrypt` fijadas para la instalación reproducible con SQLAlchemy async y Passlib.
- Añadido `run_yaz.py` y lanzador Windows de primer uso: prepara el entorno, conserva `.env`, valida `/api/health` y abre la app servida en un solo puerto.
- El paquete distribuible incluye el frontend compilado; no requiere Node para el uso local normal.

## [0.12.0] — FASE 12

- Preparación de despliegue local (lanzador .bat) y online (gunicorn+nginx+PostgreSQL).
- `.env.production.example` y `docs/DEPLOYMENT.md`.
- Verificación final: 26 tests en verde, frontend compila, backend arranca.

## [0.11.0] — FASE 11

- Pruebas integrales: flujo completo, aislamiento multiusuario, deduplicación.
- Tests: 26 en verde.

## [0.10.0] — FASE 10

- Motor de automatización: 3 modos, kill switch persistente, cola idempotente.
- API `/automation` (crear/listar/toggle/run-once/kill-switch).
- Ninguna ruta de pago existe (no se puede gastar dinero).
- Tests: 23 en verde.

## [0.9.0] — FASE 9

- Analítica: separa comisiones estimadas/pendientes/aprobadas/pagadas y gastos.
- API `/analytics/summary`.
- Tests: 20 en verde.

## [0.8.0] — FASE 8

- Publishing Engine: modo asistido (paquete texto+enlace) siempre disponible.
- API `/publish/prepare`, `/publish`, `/publish/{id}` (marcar estado).
- Nunca simula publicación automática sin API oficial verificada.
- Tests: 19 en verde.

## [0.7.0] — FASE 7

- Creative Studio: plantillas por plataforma, LLM opcional con fallback.
- Divulgación de afiliación e identificación de contenido generado por IA.
- API `/creative/generate` y `/creative`.
- Tests: 18 en verde.

## [0.6.0] — FASE 6

- Registro de 10 agentes especializados.
- API `/agents` y `/agents/{key}/run` con traza real (auditoría + tarea).
- Uso de LLM con fallback determinista si Ollama no está disponible.
- Tests: 17 en verde.

## [0.5.0] — FASE 5

- Scoring determinista y explicable (pesos 25/20/20/15/10/10).
- Clasificación de tendencias (emergente/consolidada/saturada/pasajera).
- API `/research/run` y `/research/products` (datos de prueba etiquetados).
- Tests: 14 en verde.

## [0.4.0] — FASE 4

- Registro de conectores con ficha de capacidades reales (hotmart, mercadolibre,
  amazon, impact).
- API `/integrations/capabilities` y `/integrations/{platform}/status`.
- Ninguna plataforma se marca "conectada" sin autenticación real.
- Tests: 11 en verde.

## [0.3.0] — FASE 3

- Interfaz principal: layout con barra lateral y 20 secciones.
- Dashboard con datos reales; Conexiones con cuentas reales (cifradas).
- Resto de secciones con estados honestos (sin cifras ficticias).
- Autenticación persistente (localStorage) y cierre de sesión.

## [0.2.0] — FASE 2

- Esquema de BD completo (campaigns, creatives, posts, clicks, commissions,
  expenses, automations, approvals) + deduplicación de conversiones.
- Cifrado de credenciales en reposo (Fernet derivado de SECRET_KEY).
- Roles y permisos (owner/admin/member) + dependencia `require_role`.
- API de cuentas conectadas (crear/listar/eliminar) con credenciales cifradas.
- Tests: 8 en verde (incluye cifrado y roles).

## [0.1.0] — FASE 1

- Estructura del monorepo (backend FastAPI + frontend React/TS/Vite).
- Backend: config, logging, seguridad (JWT + bcrypt), auditoría.
- Base de datos async (SQLAlchemy + SQLite) con modelos base multiusuario.
- API: health, auth (register/login/me), dashboard/summary.
- Frontend: tema Luxury Dark Gold, login + dashboard con datos reales.
- Tests: 3 en verde (health, registro/me, login inválido).
- Documentación base.