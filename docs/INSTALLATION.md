# Instalación — YAZ AFFILIATE AI

Requisitos: Windows 11, Python 3.12, Node.js 26, npm 11, Git, Ollama (opcional).

## Backend

```powershell
cd D:\Proyectos\yaz-affiliate-ai\backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
# Editar .env: SECRET_KEY, DATABASE_URL, OLLAMA_MODEL
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8000
```

## Frontend

```powershell
cd D:\Proyectos\yaz-affiliate-ai\frontend
npm install
npm run dev
```

Abrir `http://localhost:5174`.

## Verificación

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
```

## Despliegue online (futuro, FASE 12)

- Backend: uvicorn/gunicorn tras proxy inverso (nginx) + PostgreSQL.
- Frontend: build estático (`npm run build`) servido por nginx/CDN.
- Sin Docker en local.