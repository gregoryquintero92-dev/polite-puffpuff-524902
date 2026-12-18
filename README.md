# YAZ AFFILIATE AI · Dropshipping de mascotas en Chile

Esta es una copia de trabajo adaptada del proyecto YAZ. Conserva el inicio de sesión y los módulos existentes de afiliados, conexiones, bandeja, filtro, creatividad y publicaciones asistidas, y añade un módulo inicial para comparar productos de perros y gatos. La app incluye la sección **Cómo funciona** con una guía del flujo, el cálculo económico y las limitaciones de cada módulo.

## Qué está disponible

- **Cómo funciona:** guía integrada para seguir el flujo, interpretar las estimaciones, preparar el CSV y distinguir los módulos reales de los heredados o preparados.
- **Dropshipping Chile:** carga un producto manualmente o importa un catálogo CSV; busca publicaciones comparables en Mercado Libre Chile (MLC); muestra datos disponibles y calcula un escenario de margen con los costos que ingresas.
- **Afiliados heredados:** se mantienen las pantallas y conexiones existentes de Hotmart, Temu/Impact y otras plataformas. Sus funciones de afiliados no equivalen a abastecimiento de Dropi.
- **Modo prudente:** no hace pedidos, pagos ni publicaciones automáticas desde el nuevo módulo. Las pruebas de ejemplo se etiquetan como demostración.

## Límites conocidos

- La API directa de Dropi **no está conectada** en esta versión porque falta confirmar el acceso y documentación aplicables a tu cuenta. Mientras tanto, importa el catálogo CSV.
- La búsqueda de Mercado Libre es de solo lectura y puede no devolver todos los campos. No demuestra demanda ni garantiza ventas.
- Se añadió la ruta backend de OAuth para vendedores, pero todavía requiere credenciales privadas y un callback HTTPS público; crear/editar publicaciones no está implementado aún.
- La mediana de precios MLC es una referencia de publicaciones, no una recomendación de precio. El margen solo sirve como escenario y depende de los costos que ingreses.
- Algunas secciones antiguas del panel todavía son pantallas preparadas o módulos de afiliados, no funcionalidades completas de dropshipping.

## Abrir la app local

### Windows — inicio con doble clic

1. **Extrae el ZIP completo** a una carpeta normal (no ejecutes los archivos desde la vista previa del ZIP).
2. Instala Python 3.10 o superior si aún no lo tienes. La primera ejecución necesita internet para instalar las dependencias del backend. Node.js no hace falta para abrir el paquete compilado.
3. Haz doble clic en `Iniciar YAZ AFFILIATE AI.bat`. El lanzador crea el entorno Python, instala dependencias si faltan, conserva tu `backend/.env` si ya existe, inicia la API y abre `http://127.0.0.1:8000` cuando responde.
4. Crea tu cuenta en la pantalla de acceso. No hay usuario ni contraseña predeterminados.

No abras `frontend/index.html` con doble clic: esta app necesita ejecutarse mediante el servidor. Deja abierta la ventana del servidor mientras usas YAZ; ciérrala para detenerla. Si no inicia, conserva la salida de esa ventana. El puerto local es `8000`.

### Linux/macOS — inicio local

Desde la carpeta raíz extraída, ejecuta `python3 run_yaz.py`. El lanzador prepara el entorno y las dependencias que falten, conserva cualquier `backend/.env` existente, inicia el servidor y trata de abrir el navegador. Si no se abre automáticamente, visita `http://127.0.0.1:8000`. Para detenerlo, pulsa `Ctrl+C` en la terminal.

El ZIP incluye `frontend/dist` para servir la interfaz junto a la API con FastAPI. El lanzador no necesita Node para el uso normal.

### Desarrollo del frontend

Para modificar la interfaz, instala Node.js 20+ y npm; desde `frontend`, ejecuta `npm ci` y `npm run build`. Para modo desarrollo abre además el backend en el puerto 8000 y ejecuta `npm run dev -- --host 127.0.0.1`; Vite abre la interfaz en `http://localhost:5174` y reenvía `/api` al backend.

## Vista previa gratuita en Render

El proyecto incluye `Dockerfile`, `.dockerignore` y `render.yaml` para una **prueba gratuita** que sirve frontend y backend juntos con PostgreSQL. El servicio web y la base de datos Free ya fueron creados en Render; la última comprobación pública previa a este parche respondió `status: ok` en `/api/health`. El servicio gratuito puede dormir y la base de datos gratuita vence a los 30 días; úsalo solo con datos de prueba. Los detalles están en `docs/DEPLOYMENT.md`. Esta corrección de timestamps todavía debe subirse y desplegarse para verificarla contra el PostgreSQL remoto.

## Pruebas

Backend:

```bash
cd backend
python -m pytest -q
```

Frontend:

```bash
cd frontend
npm ci
npm run build
```

## Estado de verificación más reciente

- Backend en Python 3.13: Ruff, Black, `compileall` y `pytest -q` → 47 pruebas pasaron; exit code 0.
- Frontend: `npm run build` → exit code 0.
- E2E local con Chromium, FastAPI y SQLite persistente: registro, inicio de sesión, `/api/auth/me`, recarga del Dashboard, GET/HEAD `/api/health`, importación del catálogo y creación/actualización de filtros; sin errores de consola, página, red ni HTTP.
- Persistencia local verificada: `created_at`, `imported_at` y `updated_at` se almacenan como UTC sin zona, compatibles con las columnas PostgreSQL `TIMESTAMP WITHOUT TIME ZONE` existentes.
- La configuración SQLAlchemy usa `hide_parameters=True` para no incluir valores enlazados (por ejemplo, emails o hashes) en el log de parámetros; hay prueba de regresión.
- El traceback de Render identificó el desajuste de timezone con `asyncpg`. El arreglo local está probado en SQLite, pero aún requiere commit y redeploy; no se ha probado contra el PostgreSQL remoto: `VERIFICACIÓN REAL PENDIENTE`.
- Este entorno no tiene servidor PostgreSQL ni Docker; no se probaron conexiones reales con proveedores externos ni Mercado Libre, Dropi, Instagram o Facebook.
- El archivo `.bat` de Windows tampoco se pudo ejecutar físicamente en Windows aquí.

## Seguridad

- No subas `.env` real, bases de datos, registros, tokens ni claves.
- Usa `.env.example` como plantilla y conserva las claves reales solo en tu entorno local/backend.
- Para compartir o distribuir el proyecto, excluye `.venv`, `node_modules`, `dist`, archivos `.db` y registros.
- Para ver el formato del catálogo, usa `frontend/public/dropi_catalog_template.csv`.

Más información: `docs/DROPSHIPPING_CHILE.md`, `docs/INTEGRATIONS.md`, `docs/ARCHITECTURE.md` y `docs/SECURITY.md`.
