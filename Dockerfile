# Build the Vite/React frontend with the same Node major used by the project.
FROM node:20-bookworm-slim AS frontend-build
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Run FastAPI and serve the compiled frontend from the same origin.
FROM python:3.13-slim-bookworm AS app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app/backend

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt \
    && groupadd --system yaz \
    && useradd --system --gid yaz --home-dir /app yaz \
    && mkdir -p /app/backend/data \
    && chown -R yaz:yaz /app/backend

COPY --chown=yaz:yaz backend/src ./src
COPY --from=frontend-build --chown=yaz:yaz /build/frontend/dist /app/frontend/dist

USER yaz
EXPOSE 10000

# Render injects PORT. A single worker avoids duplicate in-process schedulers.
# Access logs are disabled so OAuth callback query strings are not written to logs.
CMD ["sh", "-c", "uvicorn src.main:app --host 0.0.0.0 --port ${PORT:-10000} --workers 1 --no-access-log"]
