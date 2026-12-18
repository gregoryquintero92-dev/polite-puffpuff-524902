# Seguridad — YAZ adaptada

## Medidas conservadas

- Contraseñas guardadas como hash bcrypt.
- Sesiones locales mediante JWT.
- Credenciales de afiliados guardadas cifradas en la base local.
- Consultas de comparación de mascotas en solo lectura.
- Importación CSV limitada a datos de catálogo; no requiere claves Dropi.
- No se incluye un `.env` real, bases de datos, registros ni credenciales de proveedor en esta copia.

## Antes de usar cuentas reales

- Confirma que los archivos `backend/scripts/seed_default.py` y `fix_and_seed.py` con claves no estén en tu copia de trabajo original ni en un paquete de distribución. Se excluyeron de esta adaptación.
- Si las credenciales que aparecían en esos archivos siguen activas, rótalas en los paneles oficiales.
- No pegues Client Secret, Access Token, AuthToken, contraseñas ni datos de pago en el chat o en el CSV.
- Nunca uses valores de `.env.production.example` como claves reales; configura secretos únicos en el servidor.
- Usa HTTPS, orígenes CORS restringidos, renovación/revocación de tokens y limitación de solicitudes antes de publicar el backend en internet.

## Límites conocidos

- Esta adaptación es un MVP local, no una plataforma revisada para producción.
- Las claves de sesión locales se guardan en el directorio de datos de la aplicación.
- El JWT del frontend se conserva en `localStorage`; para un despliegue público conviene migrar a cookies seguras HttpOnly y reforzar protección XSS/CSRF.
- La conexión directa con Dropi no está configurada; el importador CSV no necesita credenciales.
