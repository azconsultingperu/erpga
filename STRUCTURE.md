# Estructura del repositorio — EduCore ERP

Mapa técnico para mantener y desarrollar el proyecto. Cada carpeta y archivo
mencionado existe en el working tree; si algo se mueve, actualiza este documento
junto con el cambio.

```
erp-gestion-academica/
├── backend/                      # API FastAPI (Clean Architecture)
│   ├── app/
│   │   ├── main.py               # Punto de entrada: middlewares, CORS, routers, lifespan (init_db)
│   │   ├── core/                 # Config, security, deps, exceptions
│   │   ├── common/               # CRUD genérico, repositorio, paginación, respuesta, handlers
│   │   ├── middleware/           # Tenant, rate-limit, security-headers (ASGI nativo)
│   │   ├── infrastructure/       # db (session, base) y cache (redis)
│   │   ├── domains/              # 16 dominios (ver tabla)
│   │   ├── seed/                 # init_db + seeds del tenant demo
│   │   └── ...
│   ├── alembic/                  # Migraciones (baseline 0001_initial.py)
│   ├── tests/                    # 36 pruebas pytest (SQLite en archivo)
│   ├── requirements.txt          # Dependencias de producción (pins exactos)
│   ├── requirements-dev.txt      # pytest 8.3.4, httpx 0.28.1
│   ├── alembic.ini
│   ├── pytest.ini
│   └── Dockerfile                # python:3.13-slim (wheels binarios, sin compiladores)
├── frontend/                     # SPA estática servida por Nginx
│   ├── login.html                # Acceso (usa assets/js/auth.js)
│   ├── index.html                # Dashboard + shell (KPIs con Chart.js)
│   ├── config.html               # Módulo Configuración
│   ├── modules.html              # Módulos del sistema
│   ├── academic.html             # Académico / Evaluación / Asistencia
│   ├── operations.html           # Tesorería / Biblioteca / Reporte / Comunicación
│   └── assets/
│       ├── css/styles.css        # Variables de tema (--ec-*) e inicio de sesión bajo --ec-login/--ec-brand
│       └── js/                   # auth, app, crud (motor genérico), config, academic, operations
├── nginx/nginx.conf              # proxy /api → backend:8000, sirve SPA, gzip
├── docs/                         # análisis, arquitectura, api, deployment, manual, plan de pruebas
├── docker-compose.yml            # postgres:16-alpine, redis:7-alpine, backend, nginx:1.27-alpine
├── .env.example                  # Plantilla de variables (cópiala a .env)
├── Makefile                      # Atajos install/test/run/docker-*/migrate/lint/fmt
└── .github/workflows/ci.yml      # compile check + pytest en Ubuntu (Python 3.11)
```

## Backend: dónde se edita cada comportamiento

Cada dominio en `backend/app/domains/<dominio>/` sigue el mismo patrón en capas.
16 dominios: academic, admission, attendance, audit, auth, communication, config,
enrollment, evaluation, library, people, rbac, reports, tenants, treasury, users.

¿Quieres cambiar…? | Edita en
--- | ---
Un endpoint HTTP | `<dominio>/router.py` (definición de rutas y schemas de entrada/salida)
La lógica de negocio | `<dominio>/service.py` (casos de uso del dominio)
El acceso a datos | `<dominio>/repository.py` (consulta a la BD) y `<dominio>/models.py` (tablas SQLAlchemy)
Los DTOs de entrada/salida | `<dominio>/schemas.py` (Pydantic)
El CRUD genérico reutilizado por los dominios | `app/common/crud.py` (`build_crud_router`)
La autenticación / emisión de tokens | `app/domains/auth/service.py` + `app/core/security.py`
Roles y permisos RBAC | `app/domains/rbac/service.py` (seed de permisos y roles)
Resolución del tenant actual | `app/middleware/tenant.py` + `app/core/deps.py` (`current_tenant_id`)
Rate limit / cabeceras de seguridad | `app/middleware/rate_limit.py` / `app/middleware/security_headers.py`
Seeds del tenant demo | `app/seed/init.py` + `app/domains/config/seed.py`
Listados con búsqueda/orden/paginación/export | `app/common/crud.py` (parámetros `q`, `sort`, `page`; ruta `export`)
Configuración del arranque | `app/main.py` (lifespan llama `init_db()` que crea el esquema)

## Frontend: dónde se edita cada vista

¿Quieres cambiar…? | Edita en
--- | ---
El login y su contrato | `login.html` + `assets/js/auth.js` (POST `/api/auth/login`, guarda `ec-*`)
El dashboard / KPIs | `index.html` + `assets/js/app.js` (Chart.js desde `assets/crud.js`)
Las tablas CRUD genéricas | `assets/js/crud.js` (función `initCrud(ENTITIES, initial)`)
Combos dependientes del tenant (fkey) | `assets/js/crud.js` (cache de listas FK por nombre)
Temas claro/oscuro y tokens de diseño | `assets/css/styles.css` (variables `--ec-*` en `[data-theme]`)
Una página concreta | `academic.html`, `config.html`, `modules.html`, `operations.html` + su `assets/js/*.js` homólogo

> Los assets de frontend se sirven estáticamente desde Nginx (~/usr/share/nginx/html)
> y consumen la API con base relativa `/api`; los tokens se guardan en localStorage
> (`ec-access`, `ec-refresh`, `ec-tenant`). El cierre de sesión llama
> `POST /api/auth/logout` con el refresh token.

## Notas de entorno

- El backend lee variables vía `pydantic-settings` (`env_file=".env"` relativo al
  CWD). `SECRET_KEY` y `DATABASE_URL` son obligatorias (fail-fast).
- En pruebas, `conftest.py` fuerza `sqlite:///./test_educore.db` y crea/limpia el
  esquema en la sesión: no requieren PostgreSQL/Redis.
- Los contenedores usan los nombres `educore_postgres`, `educore_redis`,
  `educore_backend`, `educore_nginx` (ver `docker-compose.yml`).