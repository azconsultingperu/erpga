# Changelog — EduCore ERP

Registro de fases del desarrollo. Versión actual: **1.0.0**.

## Corrección CI — 2026-08-11

### Fixed
- `.github/workflows/ci.yml`: actualizadas `actions/checkout` de v4 a **v5** y
  `actions/setup-python` de v5 a **v6** (ambas migran su runtime de Node.js 20 a
  Node.js 24, eliminando el warning de deprecación de Node 20 en los runners).
  Cambio de runtime puro, sin cambios de comportamiento ni de inputs.
- `backend/pytest.ini`: añadido `pythonpath = .` para corregir
  `ModuleNotFoundError: No module named 'app'` al cargar `tests/conftest.py` en
  CI. Con pytest en modo `prepend` y sin `tests/__init__.py`, el directorio
  `backend/` no entraba en `sys.path` al ejecutar `pytest -q` (CWD=backend);
  ahora el rootdir se inserta antes de importar el conftest. Verificado:
  **36 tests pasan** con el comando de CI.

## Actualización de documentación — 2026-08-11

### Added
- `STRUCTURE.md`: mapa técnico del repositorio (dónde se edita cada comportamiento del backend y el frontend).

### Fixed
- `README.md`: la sección Stack listaba librerías de frontend que no se usan
  (Bootstrap 5, ApexCharts, FullCalendar); corregido al stack real verificado en
  el repo (Font Awesome 6.5.2, animate.css 4.1.1, Chart.js 4.4.3, SweetAlert2 11,
  sin dependencias de build).
- `README.md`: versión de Python documentada con el rango real (imagen Docker
  `python:3.13-slim`, CI 3.11, local 3.14) y justificación del pin
  `psycopg[binary]==3.2.12` (wheels para las tres versiones).
- `README.md`: añadida tabla de usuarios por defecto tomada del seed real
  (`backend/app/seed/init.py`); tabla de variables de entorno y sección de
  troubleshooting extraídas de `config.py`, `.env.example` y errores verificados.
- `.env.example` y `.env`: el comentario de `BACKEND_CORS_ORIGINS` decía "lista
  separada por comas"; corregido a "formato JSON obligatorio" (pydantic-settings
  v2 parsea `List[str]` como JSON).

## Fase 19 — Pulido final (Makefile, Changelog, validación Docker)
- `Makefile` con targets `install`, `install-dev`, `test`, `run`, `docker-up`,
  `docker-down`, `docker-build`, `migrate`, `lint`, `fmt`.
- `CHANGELOG.md`.
- Validación de `docker compose config`.

## Fase 18 — Comunicación real (envío)
- `CommunicationService` con proveedor mock y endpoints
  `POST /communication/{correos|sms|whatsapp|push}/{id}/enviar`.
- Acción "Enviar" en el frontend por canal.

## Fase 17 — Empaquetado y despliegue
- API base relativa `/api` en el frontend (funciona detrás de Nginx sin CORS).
- `backend/.dockerignore`, `docs/deployment.md`. Middleware de seguridad ya presente.

## Fase 16 — Paginación genérica
- `?page=&page_size=` en el listado con `ApiResponse.meta` y paginador en el frontend.

## Fase 15 — Ordenamiento genérico
- `?sort=&order=asc|desc` en el listado + cabeceras clicables en el frontend.

## Fase 14 — Búsqueda genérica
- `?q=` en el listado (campos de texto) + input de búsqueda en el frontend.

## Fase 13 — Exportación genérica (CSV/JSON)
- `GET /{modulo}/{entidad}/export` con permiso `export`; botones en el frontend.

## Fase 12 — Panel de control (dashboard)
- `GET /reports/dashboard` (KPIs, estado de pensiones, promedio por sección,
  recaudación 6 meses, movimientos). `index.html` con Chart.js en tiempo real.

## Fase 11 — Cálculos financieros/reportes
- Saldo real de pensión (descuentos + becas + moras), cierre de caja detallado,
  indicadores/KPIs del tenant.

## Fase 10 — Resolución de nombres (FK) en tablas
- Caché de FK en el frontend: las tablas muestran nombres en vez de IDs.

## Fase 9 — Combos dependientes del tenant (fkey)
- Campos `fkey` con selects dinámicos por nombre.

## Fase 8 — Integración de cálculos en el frontend
- Consolidado de notas, Generar mora, Prestar/Devolver.

## Fase 7 — Lógica de negocio (servicios de dominio)
- Promedio/consolidado, mora/saldo/cierre, préstamo/multa + endpoints + tests.

## Fase 6 — Endurecimiento de producción
- Migración inicial Alembic, pruebas (auth, aislamiento, RBAC) y CI.

## Fase 5 — Tesorería / Biblioteca / Reportes / Comunicación
- 8 + 4 + 2 + 5 tablas y sus CRUD.

## Fase 4 — Académico / Evaluaciones / Asistencia
- Cursos, mallas, secciones, horarios, evaluaciones, notas, actas, asistencia.

## Fase 3 — Personas / Admisión / Matrículas
- Registro universal, estudiantes/docentes/administrativos/padres/egresados,
  inscripciones, matrículas con QR.

## Fase 2 — Configuración (catálogo estructural)
- 12 entidades de catálogo + seed de valores base.

## Fase 1 — Fundación, Multi-Tenancy, Seguridad, Frontend Shell
- Arquitectura, `TenantScopedMixin`, JWT+Redis, RBAC, login, shell SPA.

---
Estado: **producto funcional y desplegable**. Validar con
`cp .env.example .env && docker compose up --build` o
`make install-dev && make test`.
