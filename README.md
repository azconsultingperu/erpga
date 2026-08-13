# EduCore ERP - Gestión académica (SaaS multi-tenant)

Aplicación para instituciones educativas: admisión, matrículas, académico,
evaluación, asistencia, tesorería, biblioteca, reportes y comunicación en un
solo sistema. Sigue Clean Architecture, DDD y SOLID.

## Principios de diseño

- **Clean Architecture**: capas Presentation, Application, Domain e Infrastructure separadas.
- **Multi-tenant**: aislamiento lógico de datos por institución.
- **Seguridad**: JWT + refresh tokens, RBAC, rate limiting, auditoría, hashing Bcrypt.
- **Escalable**: PostgreSQL + Redis + almacenamiento S3-compatible.
- **Mantenible**: código tipado, DTOs (Pydantic), repositorios y servicios desacoplados.

## Fases de desarrollo

| Fase | Contenido | Estado |
|------|-----------|--------|
| 1    | Fundación, Multi-Tenancy, Seguridad, Frontend Shell | ✅ Completada |
| 2    | Configuración (sedes, carreras, especialidades, programas, periodos, semestres, ciclos, aulas, turnos, modalidades, tipos de matrícula, parámetros) | ✅ Completada |
| 3    | Personas (registro + estudiantes/docentes/administrativos/padres/egresados), Admisión (inscripciones, evaluaciones, resultados, documentos), Matrículas (tipos, carga académica, QR) | ✅ Completada |
| 4    | Académico (cursos, mallas, competencias, resultados, secciones, horarios), Evaluaciones (evaluaciones, notas, actas), Asistencia (estudiantes, docentes, justificaciones) | ✅ Completada |
| 5    | Tesorería (cajas, conceptos, pensiones, pagos, descuentos, becas, moras, comprobantes), Biblioteca (libros, inventario, préstamos, multas), Reportes (reportes, indicadores), Comunicación (plantillas, correos, SMS, push, WhatsApp) | ✅ Completada |
| 6    | Endurecimiento de producción: migración inicial Alembic, pruebas automatizadas (auth, aislamiento multi-tenant, RBAC) y CI | ✅ Completada |
| 7    | Lógica de negocio: promedio ponderado/consolidado de notas, mora automática/saldo/cierre de caja, préstamo/multa de biblioteca (servicios de dominio + endpoints + tests) | ✅ Completada |
| 8    | Frontend: integración de cálculos (Consolidado de notas, Generar mora, Prestar/Devolver) en `academic.html` y `operations.html` vía motor genérico | ✅ Completada |
| 9    | Frontend: combos dependientes del tenant (campos `fkey` con selects dinámicos por nombre en vez de IDs) en Académico y Operaciones | ✅ Completada |
| 10   | Frontend: resolver IDs→nombres en tablas y Consolidado (caché de FK, sin cambios de backend) | ✅ Completada |
| 11   | Cálculos financieros/reportes: saldo real de pensión (descuentos+becas+moras), cierre de caja detallado por método, indicadores/KPIs del tenant (servicios + endpoints + UI + tests) | ✅ Completada |
| 12   | Panel de control (dashboard): endpoint `/reports/dashboard` con KPIs, estado de pensiones, promedio por sección, recaudación 6 meses y movimientos; `index.html` conectado a datos reales (Chart.js) | ✅ Completada |
| 13   | Exportación genérica de datos (CSV/JSON) en el CRUD: ruta `GET /{modulo}/{entidad}/export` con permiso `export` y aislamiento multi-tenant; botones "Exportar CSV/JSON" en la toolbar del frontend | ✅ Completada |
| 14   | Búsqueda y filtrado genérico en el CRUD: `?q=` en el listado (campos de texto, tenant-scoped) + input de búsqueda en la toolbar del frontend | ✅ Completada |
| 15   | Ordenamiento por columna en el CRUD: `?sort=&order=asc|desc` en el listado + cabeceras clicables en el frontend (toggle asc/desc) | ✅ Completada |
| 16   | Paginación en el listado genérico: `?page=&page_size=` con metadata (total/páginas) en `ApiResponse.meta` + paginador (Anterior/Siguiente) en el frontend | ✅ Completada |
| 17   | Empaquetado y despliegue: API base relativa `/api` en el frontend (funciona detrás de Nginx sin CORS), `.dockerignore`, guía `docs/deployment.md` (Docker Compose + Nginx). El middleware de seguridad (CORS, cabeceras, rate-limit) ya estaba presente | ✅ Completada |
| 18   | Comunicación real: `CommunicationService` con proveedor mock + endpoints `POST /{correo|sms|whatsapp|push}/{id}/enviar` (marca estado enviado / fecha). UI: acción "Enviar" en cada canal | ✅ Completada |
| 19   | Pulido final: `Makefile` (install/test/run/docker-* /migrate/lint), `CHANGELOG.md`, y validación de `docker compose config` (sin errores) | ✅ Completada |
| 20   | Cierre de la Fase 1: flujo MFA (2FA/TOTP) completo (setup/enable/disable + login en dos pasos), vista Seguridad en el frontend, y verificación estricta del tenant del token frente al de la request (403 si no coincide; 404 si el tenant no existe) | ✅ Completada |
| 21   | Fase 2 - Ciclo de vida de la cuenta: recuperación de contraseña real (token expirable en Redis + proveedor mock + revocación de sesiones), gestión de sesiones activas (listar, revocar una, cerrar otras) y UI en login/Seguridad | ✅ Completada |
| 22   | Fase 3 - Auditoría: registro de eventos de seguridad y cambios de datos (auth + CRUD), consulta con filtros (usuario/acción/entidad/fechas) y paginación, exportación CSV/JSON y vista en Seguridad | ✅ Completada |

## Stack

- **Backend**: Python 3.11-3.14 · FastAPI 0.115.6 · Uvicorn 0.34.0 · SQLAlchemy 2.0.36 · Alembic 1.14.0 · Pydantic 2.10.4 + pydantic-settings 2.7.1 · PyJWT 2.10.1 + python-jose 3.3.0 · Passlib/Bcrypt · SlowAPI 0.1.9
  - _Python de referencia_: la imagen Docker usa `python:3.13-slim`; CI corre en 3.11; desarrollado y probado localmente en 3.14. El pin `psycopg[binary]==3.2.12` incluye wheels para las tres versiones (no requiere compiladores).
- **Datos**: PostgreSQL 16 (`postgres:16-alpine`) · Redis 7 (`redis:7-alpine`) · almacenamiento S3-compatible vía boto3 1.35.99
- **Frontend**: HTML5 · CSS3 · JavaScript (ES2026) · Font Awesome 6.5.2 · animate.css 4.1.1 · Chart.js 4.4.3 · SweetAlert2 11
  - _Sin dependencias de build_: JS/HTML/CSS servidos estáticamente por Nginx; librerías vía CDN.
- **DevOps**: Docker Compose v2 · Nginx 1.27 (`nginx:1.27-alpine`) · GitHub Actions (CI)

## Puesta en marcha rápida (Docker)

La vía recomendada y validada es Docker Compose: levanta PostgreSQL, Redis,
backend (FastAPI/Uvicorn) y Nginx (sirve el SPA y proxea `/api`).

1. **Requisitos previos**: Docker Engine 24+ y Docker Compose v2.
2. **Clonar el repositorio** y entrar en la carpeta raíz (donde está `docker-compose.yml`).
3. **Configurar el entorno**:

   Copia `.env.example` a `.env` y edítalo (al menos cambia `SECRET_KEY`):

   Linux / macOS:
   ```bash
   cp .env.example .env
   ```

   Windows (PowerShell):
   ```powershell
   Copy-Item .env.example .env
   ```

4. **Levantar la pila**:

   ```bash
   docker compose up --build -d
   ```

   En el primer arranque, `init_db()` crea el esquema (modo desarrollo) y
   siembra el tenant `demo` con sus roles, catálogos base y el usuario admin.

5. **Acceder**:
   - Aplicación: http://localhost
   - Documentación API (Swagger): http://localhost/docs
   - API directa: http://localhost:8000
   - Login demo: `admin` / `Admin123!` (institución `demo`)

## Usuarios por defecto

| Usuario | Contraseña | Institución (tenant) | Rol | Email |
|---------|-----------|----------------------|-----|-------|
| `admin` | `Admin123!` | `demo` | administrador (`*:*`) | `admin@demo.educore.pe` |

> Siembra definida en `backend/app/seed/init.py`: crea la institución
> "Institución Demo EduCore" (RUC `20123456789`, plan `enterprise`) con un
> único usuario superusuario. No existen otros usuarios semilla. El 2FA está
> desactivado por defecto; se activa desde la vista **Seguridad** del panel.

## Autenticación en dos pasos (MFA/TOTP)

El sistema incluye 2FA vía TOTP (RFC 6238, compatible con Google Authenticator
y apps similares):

- `POST /api/auth/mfa/setup`: genera un secreto y su URI `otpauth://` (requiere token).
- `POST /api/auth/mfa/enable`: confirma el secreto con un código y activa el 2FA.
- `POST /api/auth/mfa/disable`: desactiva el 2FA (exige un código válido).
- Login en dos pasos: si el usuario tiene 2FA activo, `POST /api/auth/login`
  responde `mfa_required: true` + `mfa_token`, y `POST /api/auth/mfa/verify`
  cambia ese token + código por los tokens finales. El frontend guía al
  usuario por `mfa.html`.

## Seguridad multi-tenant

Además del aislamiento por `tenant_id` y el filtro global del repositorio,
`get_current_user` valida que el `tid` del JWT coincida con el tenant resuelto
por la request (`X-Tenant-Subdomain`/Host): si no coinciden responde `403`, y
si el tenant no existe el middleware devuelve `404` JSON (sin filtrar a 500).

## Ejecución local (sin Docker)

> El config (`backend/app/core/config.py`) lee variables de entorno con
> `pydantic-settings` y carga `env_file=".env"` relativo al directorio de
> trabajo. `SECRET_KEY` y `DATABASE_URL` son obligatorias (fail-fast).

1. **Requisitos previos**: Python 3.11-3.14 y Git.
2. **Clonar el repositorio** y entrar en `backend/`.
3. **Crear y activar el entorno virtual**:

   Linux / macOS:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

   Windows (PowerShell):
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   Windows (CMD):
   ```cmd
   python -m venv venv
   venv\Scripts\activate.bat
   ```

4. **Configurar el entorno**: exporta las variables obligatorias o crea
   `backend/.env` (el config la busca relativa al CWD). Como mínimo:

   ```bash
   export SECRET_KEY="un-secreto-largo-aleatorio"
   export DATABASE_URL="postgresql+psycopg://educore:educore123@localhost:5432/educore"
   export REDIS_URL="redis://localhost:6379/0"
   ```

   (En Windows PowerShell usa `$env:SECRET_KEY="..."`, `$env:DATABASE_URL="..."`, etc.)

5. **Instalar dependencias**:

   ```bash
   pip install -r requirements.txt -r requirements-dev.txt
   ```

6. **Ejecutar** (requiere PostgreSQL y Redis accesibles desde `DATABASE_URL`/`REDIS_URL`):

   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

   Atajos equivalentes en el `Makefile`: `make install-dev`, `make run`, `make test`.

## Variables de entorno

| Variable | Obligatoria | Descripción |
| --- | --- | --- |
| `SECRET_KEY` | sí | Secreto de firma JWT (fail-fast si falta) |
| `DATABASE_URL` | sí | URL de conexión PostgreSQL (`postgresql+psycopg://…`) |
| `ENVIRONMENT` | no | `development` / `production` / `test` (default `development`) |
| `REDIS_URL` | no | URL de Redis (default `redis://localhost:6379/0`) |
| `JWT_ALGORITHM` | no | Algoritmo JWT (default `HS256`) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | no | Expiración del access token (default `15`) |
| `REFRESH_TOKEN_EXPIRE_DAYS` | no | Expiración del refresh token (default `30`) |
| `BACKEND_CORS_ORIGINS` | no | Lista JSON de orígenes CORS (default `["http://localhost:8000"]`; **formato JSON obligatorio**) |
| `DEFAULT_STORAGE_BUCKET` | no | Bucket S3-compatible por defecto (default `educore`) |
| `STORAGE_ENDPOINT` / `STORAGE_KEY` / `STORAGE_SECRET` / `STORAGE_REGION` | no | Configuración del almacenamiento S3-compatible (R2/AWS) |
| `RATE_LIMIT_PER_MINUTE` | no | Límite de peticiones/minuto (default `120`) |

En Docker Compose, `POSTGRES_USER`, `POSTGRES_PASSWORD` y `POSTGRES_DB` se
inyectan desde `.env` para levantar el contenedor de PostgreSQL (defaults
`educore` / `educore123` / `educore`).

## Migraciones y esquema

- En desarrollo, el esquema se crea automáticamente con `Base.metadata.create_all` en `init_db()`.
- En producción se versiona con Alembic. El baseline inicial está en
  `backend/alembic/versions/0001_initial.py`.

  ```bash
  docker compose exec backend alembic upgrade head
  ```

  Para generar una migración nueva (dentro de `backend/`, con el venv activo):

  ```bash
  alembic revision --autogenerate -m "cambio"
  alembic upgrade head
  ```

## Pruebas y CI

Suite de **58 pruebas** (pytest 8.3.4 + httpx) en `backend/tests/`. Usan SQLite
en archivo y Redis tolerante a fallos, por lo que **no requieren dependencias
externas**. Cubren: autenticación/JWT, bloqueo por intentos fallidos,
aislamiento multi-tenant (crítico), RBAC, flujo MFA/TOTP con token de segundo
paso de un solo uso y validación estricta de tenant, recuperación de contraseña
y sesiones activas, auditoría (consulta con filtros y exportación), búsqueda/
orden/paginación, tesorería, biblioteca, evaluación, reportes y comunicación.

```bash
# Desde backend/ (con venv activado y deps de desarrollo instaladas)
pytest -q
```

El CI (`.github/workflows/ci.yml`) ejecuta compile check + tests en Ubuntu,
Python 3.11, con `SECRET_KEY`, `DATABASE_URL=sqlite:///./test_educore.db` y
`REDIS_URL` de prueba.

## Troubleshooting

| Error | Causa | Solución |
| --- | --- | --- |
| `pydantic_core._pydantic_core.ValidationError: secret_key Field required` | `SECRET_KEY` no está en el entorno ni en `.env` del CWD | Exportar la variable o crear `backend/.env` a partir de `.env.example` |
| `database_url Field required` | `DATABASE_URL` no está definida | Ídem anterior; verificar el CWD desde el que se lanza Uvicorn |
| `ModuleNotFoundError: No module named 'app'` | El comando se ejecuta fuera de `backend/` | Ejecutar desde `backend/` (Uvicorn importa `app.main:app`) |
| `ModuleNotFoundError: No module named 'psycopg'` | venv no activado o deps no instaladas | `pip install -r requirements.txt` y activar el venv antes |
| `docker compose: command not found` | Docker Compose v2 no instalado | Instalar Docker Engine 24+ / Docker Desktop con Compose v2 |
| Login devuelve `401` | Credenciales o tenant incorrectos | Usar `admin` / `Admin123!` / tenant `demo` |
| El frontend no carga datos | API base relativa `/api` exige pasar por Nginx o definir CORS | Acceder por http://localhost (Nginx) o ajustar `BACKEND_CORS_ORIGINS` |

## Documentación adicional

Ver `docs/`: `analisis.md`, `arquitectura.md`, `api.md`, `plan_pruebas.md`,
`manual_usuario.md` y `deployment.md`. Atajos de desarrollo en el `Makefile`;
historial de cambios en `CHANGELOG.md`.

> **Estructura del repositorio:** consultar [STRUCTURE.md](STRUCTURE.md).
