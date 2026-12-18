# Arquitectura — YAZ Pet Commerce Chile

```text
frontend (React / TypeScript / Vite)
    │ /api (Vite proxy en desarrollo)
    ▼
backend (FastAPI)
    ├─ auth + JWT
    ├─ funciones heredadas de afiliados, creatividad y publicación asistida
    ├─ investigación MLC de solo lectura
    ├─ importador CSV/manual del catálogo proveedor
    └─ cálculo de costos y margen estimado
          │
          ▼
     SQLite local / SQLAlchemy
```

## Dropshipping mascotas

1. El usuario importa un CSV o ingresa una ficha con proveedor, costo, envío, stock y plazo.
2. La API guarda el catálogo asociado al usuario.
3. Al comparar, el backend consulta publicaciones públicas del sitio Mercado Libre Chile (`MLC`).
4. El backend muestra los resultados, fecha/fuente y un escenario económico calculado con costos ingresados.

La capa de proveedor usa CSV/manual mientras se confirma la API de Dropi de la cuenta concreta. No se incluye un endpoint Dropi inventado.

## Módulos heredados

El frontend conserva las secciones existentes de afiliados. La búsqueda antigua puede recurrir a DummyJSON para demo; la interfaz lo etiqueta explícitamente. Ese conjunto no se usa como competencia chilena en el módulo de dropshipping.
