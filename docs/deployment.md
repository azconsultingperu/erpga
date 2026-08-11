# Despliegue de EduCore ERP

Guía para levantar el sistema completo (backend FastAPI + frontend estático +
PostgreSQL + Redis) con Docker Compose y Nginx como reverse proxy.

## Requisitos
- Docker Engine 24+ y Docker Compose v2.
- (Opcional) Cuenta S3-compatible (Cloudflare R2 / AWS S3) para archivos.

## 1. Variables de entorno
```bash
cp .env.example .env
# Edita .env y, al menos, cambia:
#   SECRET_KEY=<valor largo y aleatorio>
#   ENVIRONMENT=production   # activa restricción de CORS por BACKEND_CORS_ORIGINS
```

## 2. Levantar la pila
```bash
docker compose up --build -d
```
Esto inicia:
- `postgres` (puerto 5432) con healthcheck.
- `redis` (puerto 6379).
- `backend` (FastAPI/uvicorn en :8000, detrás de Nginx).
- `nginx` (puerto 80) sirviendo el frontend y proxy `/api` → backend.

En el arranque, `init_db()` crea el esquema (modo desarrollo) y siembra el tenant
`demo`, el rol administrador (`*:*`), el usuario `admin`/`Admin123!` y catálogos
base. En producción, en vez de `create_all`, aplica las migraciones Alembic:

```bash
docker compose exec backend alembic upgrade head
```

## 3. Acceder
- Aplicación: http://localhost  (Nginx sirve el SPA y proxea `/api`).
- Docs API: http://localhost/docs
- Login demo: `admin` / `Admin123!` (tenant `demo`).

## 4. Notas de producción
- **HTTPS**: coloca un certificado (TLS) frente a Nginx o usa un terminador TLS
  (ej. Caddy/Traefik). El `nginx/nginx.conf` ya envía `X-Forwarded-*` y tiene
  `gzip` y `client_max_body_size 20M`.
- **CORS**: en `production`, define `BACKEND_CORS_ORIGINS` con el/los orígenes
  reales; el frontend usa una API base relativa (`/api`), por lo que no se
  necesitan orígenes CORS para el SPA servido por el propio Nginx.
- **Secretos**: nunca commitees `.env`. `SECRET_KEY` debe ser de 32+ bytes.
- **Tenants**: el onboarding SaaS crea institución + admin vía `POST /api/tenants`.
- **Almacenamiento**: configura `STORAGE_ENDPOINT/KEY/SECRET` para subir
  documentos (justificaciones, comprobantes, etc.).

## 5. Pruebas
Fuera de Docker, con el entorno virtual activado:
```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest -q
```
Las pruebas usan SQLite y Redis tolerante a fallos, sin dependencias externas.

## 6. Estructura de la pila
```
nginx (80) ── /api/* ──> backend (uvicorn :8000)
           └─ /*      ──> frontend estático (SPA)
postgres :5432   redis :6379   (soporte)
```
