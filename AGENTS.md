# PROTOCOLO DE VERIFICACIÓN Y CALIDAD DE INGENIERÍA (OBLIGATORIO)

Lee y cumple estrictamente `AGENTS.md` antes de responder o editar código.

# REGLA GLOBAL DE INGENIERÍA Y VERIFICACIÓN REAL (AGNÓSTICA AL STACK)

Este protocolo aplica a **todos los proyectos**, sin importar el lenguaje, framework o entorno (Python, Node.js, TypeScript, Go, Rust, C++, aplicaciones web, móviles, CLI o escritorio).

---

## 0. AUTODETECCIÓN DEL STACK Y ENTORNO

Antes de escribir o probar código:

1. Inspecciona los archivos raíz del proyecto (`package.json`, `pyproject.toml`, `requirements.txt`, `Cargo.toml`, `go.mod`, `Dockerfile`, `docker-compose.yml`, `Makefile`, scripts de arranque) para identificar el lenguaje, gestor de paquetes, servidor/entrypoint y framework de pruebas ya instalados.
2. Usa **el mismo runtime, versión y gestor de paquetes** que el usuario usará en su máquina (no inventes entornos paralelos incompatibles).

---

## 1. PRINCIPIO DE VERIFICACIÓN REAL (CERO SIMULACIONES EN ENTREGA)

- **Prohibido validar una entrega usando únicamente mocks, stubs o bases de datos falsas en memoria.**
- Los mocks solo se permiten en pruebas unitarias rápidas para aislar lógica pura. Todo flujo que toque disco, red, base de datos, interfaz gráfica, procesos del sistema o APIs **debe probarse contra el componente real en ejecución**.
- **Nunca reportes "N pruebas en verde" si no ejecutaste el runner real en este turno** y verificaste un código de salida `0` (`exit code 0`).

---

## 2. PARIDAD CON EL USO FÍSICO DEL USUARIO

Antes de declarar cualquier tarea completada:

1. **Arranque real desde cero:** Inicia la aplicación exactamente como la iniciará el usuario (mismo comando de inicio, mismas variables de entorno `.env`, mismos puertos, permisos y rutas de archivos).
2. **Pruebas End-to-End (E2E) sobre el sistema levantado:**
   - **Si es Web / Frontend:** Abre un navegador real automatizado (ej. Playwright/Cypress/Selenium) y verifica renderizado visible, clics reales, navegación, persistencia tras recargar página y **cero errores en consola (`console.error`) o fallos de red (HTTP 4xx/5xx inesperados)**.
   - **Si es API / Backend:** Haz peticiones HTTP/gRPC/WebSocket reales al servidor levantado y verifica el estado final guardado en la base de datos o sistema de archivos real.
   - **Si es CLI / Script / Desktop:** Ejecuta el binario o comando real con argumentos reales, verifica los archivos generados en disco y comprueba `stdout`, `stderr` y el código de salida.
3. **Pruebas de casos límite (Edge Cases) obligatorias:**
   - Entradas vacías, nulas o corruptas.
   - Archivos pesados o volúmenes altos de datos.
   - Rutas con espacios o caracteres especiales, archivos ya existentes (sobrescritura) y falta de permisos.
   - Acciones repetidas rápidamente (doble clic, ejecuciones consecutivas, reintentos).

---

## 3. INTEGRIDAD ESTRICTA DE LAS PRUEBAS

- **Prohibido alterar pruebas para maquillar errores.** Si una prueba falla, el defecto está en la aplicación hasta demostrar lo contrario. Solo actualiza una prueba si cambió explícitamente la especificación funcional.
- **Prohibido escribir aserciones vacías o superficiales** (ej. comprobar solo que no lanzó excepción o que devolvió `200 OK` sin inspeccionar los datos reales producidos). Cada prueba debe verificar el resultado tangible esperado.

---

## 4. SECUENCIA OBLIGATORIA DE EJECUCIÓN

No te saltes ni inviertas estos pasos en ninguna entrega:

1. **Construir / Modificar** el código necesario.
2. **Ejecutar** la suite completa de pruebas (unitarias + integración + E2E real).
3. **Auditar logs y procesos:** Revisa la salida completa del servidor, base de datos o consola buscando advertencias ocultas, fugas de memoria, procesos colgados o puertos bloqueados (y limpia procesos residuales al terminar).
4. **Prueba de humo final (Smoke Test humano):** Ejecuta el flujo principal completo tal como lo hará el usuario final y confirma que el resultado físico es utilizable.

---

## 5. REPORTE DE EVIDENCIA OBLIGATORIO

Toda entrega debe cerrar con este bloque verificable:

- **Stack y comando de arranque detectado:** `[comando exacto]`
- **Comando de pruebas ejecutado:** `[comando literal en terminal]`
- **Salida real de pruebas:** `[conteo exacto: X ejecutadas, X pasadas, 0 fallidas — exit code 0]`
- **Flujos reales verificados sin mocks:** `[lista concreta de acciones probadas contra el sistema real]`
- **Limitaciones físicas (si existen):** `[qué no pudo ejecutarse por falta de hardware, credenciales o servicios externos]`

---

## 6. PROTOCOLO ANTE BLOQUEOS (SIN ALUCINAR ÉXITO)

- Si no puedes levantar el entorno real (ej. falta un servicio, una API key, permisos de sistema o una dependencia no instalada), **detente inmediatamente**.
- **Nunca simules ni asumas que las pruebas pasarían.** Indica qué falta exactamente, deja el comando listo para correr y marca el estado como `VERIFICACIÓN REAL PENDIENTE`.

---

## REGLA ADICIONAL DEL USUARIO

Antes de empezar cualquier proyecto, busca en GitHub variantes de lo que queremos construir para inspirarte o identificar mejoras.
