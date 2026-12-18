# Despliegue de YAZ AFFILIATE AI

## Uso local

La forma recomendada es desde la raíz del proyecto:

```bash
python3 run_yaz.py
```

En Windows, usa `Iniciar YAZ AFFILIATE AI.bat`. El lanzador local sirve el frontend y la API en el mismo origen.

## Vista previa gratuita en Render

La configuración `render.yaml` crea un servicio web Docker y PostgreSQL gratuito. Es **solo una prueba**, no producción:

- El servicio web gratuito puede dormir tras 15 minutos sin tráfico y Render puede reiniciarlo.
- La base de datos PostgreSQL gratuita vence a los 30 días. No guardes datos importantes ni confíes en que permanezca indefinidamente.
- UptimeRobot puede consultar `https://<URL-de-Render>/api/health`; YAZ acepta `GET` y `HEAD` (método HTTP que UptimeRobot usa por defecto). Si tu plan permite una frecuencia menor a 15 minutos, el tráfico podría mantener el servicio activo durante la prueba, pero Render aún puede reiniciarlo y el monitor no evita el vencimiento de la base.
- La automatización programada no es fiable mientras el servicio pueda dormir. El código mantiene `AUTONOMY_MODE=assisted` por seguridad.
- `autoDeploy` está desactivado en el Blueprint: los despliegues se inician manualmente desde Render.

### Antes de conectar Render

El repositorio remoto debe contener **el proyecto completo en su raíz**: `Dockerfile`, `.dockerignore`, `render.yaml`, `backend/` y `frontend/`. Un repositorio que solo tiene `index.html` no puede compilar ni ejecutar YAZ. No subas `backend/.env`, `.env`, bases de datos, tokens ni claves.

### Pasos de la vista previa

1. Sube el proyecto completo a un repositorio GitHub privado o público.
2. En Render, crea un **Blueprint** y conecta ese repositorio. Render leerá `render.yaml`.
3. Revisa que ambos recursos aparezcan como gratuitos antes de aplicar el Blueprint.
4. Cuando termine el despliegue, abre la URL `onrender.com` que Render asigna. La aplicación completa se sirve desde el backend; la página estática de Netlify continúa siendo solo una presentación.
5. Comprueba `https://<URL-de-Render>/api/health`. Si devuelve `status: ok`, el servicio responde.

El Dockerfile compila React/Vite y luego sirve la app junto con FastAPI. El backend enlaza `0.0.0.0` y usa el puerto `PORT` asignado por Render. Las URLs `postgres://` y `postgresql://` de Render se convierten al driver `asyncpg` requerido por SQLAlchemy.

### Callback OAuth, después del despliegue

No configures el Redirect URI antes de tener la URL real de Render. Luego, el formato será:

```text
https://<URL-real-de-Render>/api/oauth/mercadolibre/callback
```

Configura `MERCADOLIBRE_APP_ID`, `MERCADOLIBRE_CLIENT_SECRET` y `MERCADOLIBRE_REDIRECT_URI` en las variables privadas del servicio Render, y registra exactamente el mismo Redirect URI en DevCenter. No pegues el Client Secret en el chat ni lo guardes en GitHub. La app de Mercado Libre debe estar habilitada y PKCE debe permanecer desactivado hasta que YAZ implemente ese soporte.

## Estado de producción

La publicación automática todavía no está lista. Antes de pasar a un plan siempre activo faltan las integraciones de escritura de Mercado Libre, OAuth/publicación de Instagram y Facebook, generación audiovisual y acceso oficial a la API de Dropi. No cambies a recursos pagados hasta validar la vista previa y aprobar el costo por separado.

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
