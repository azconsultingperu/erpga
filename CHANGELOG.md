# Changelog: EduCore ERP

Registro de fases del desarrollo. Versión actual: **1.0.0**.

## Fase 3: Auditoría (vista, filtros, exportación), 2026-08-12

### Added
- **Registro real de auditoría** (el modelo `AuditLog` existía pero no se escribía):
  - Eventos de auth en el router: `auth.login`, `auth.login_mfa`,
    `auth.login_failed`, `auth.mfa_verify`, `auth.mfa_enabled`,
    `auth.mfa_disabled`, `auth.refresh`, `auth.logout`, `auth.session_revoked`,
    `auth.sessions_revoked`, `auth.recovery_requested`, `auth.recovery_confirmed`.
  - Eventos de datos en el CRUD genérico (`common/crud.py`): create/update/delete
    de todos los módulos, con campos modificados y metadata de request (IP,
    user-agent).
  - El log es tenant-scoped (misma tabla `audit_logs`, filtrada por tenant).
- **Consulta del log** (`AuditService` + `GET /api/audit`): filtros por búsqueda
  (`q`), usuario (`user_id`), acción, entidad y rango de fechas
  (`fecha_desde`/`fecha_hasta`), con orden y paginación. Permiso `security:view`.
- **Exportación** (`GET /api/audit/export`): CSV o JSON respetando los mismos
  filtros. Permiso `security:export`.
- **Vista en Seguridad** (`index.html` + `app.js`): tabla de eventos con filtros
  (texto, acción, entidad, fechas), paginación y botones "Exportar CSV/JSON".
- `tests/test_audit.py` (8). Suite: **58 pruebas**.

## Fase 2: Ciclo de vida de la cuenta (recuperación + sesiones), 2026-08-12

### Added
- **Recuperación de contraseña real** (reemplaza el stub de desarrollo):
  - `POST /api/auth/recover` genera un token aleatorio con TTL (30 min) en Redis
    y lo entrega por el proveedor de correo mock. Respuesta idéntica exista o no
    el correo (no filtra existencia). En desarrollo el token viaja en la respuesta.
  - `POST /api/auth/recover/confirm` valida el token (de un solo uso), exige una
    contraseña de al menos 8 caracteres, la persiste con bcrypt y revoca **todas**
    las sesiones del usuario.
  - UI en `login.html`: formularios de solicitud y restablecimiento
    (`assets/js/auth.js`).
- **Gestión de sesiones activas**:
  - Índice por usuario en Redis (`session:{user_id}:{jti}`) con metadata
    (IP, user-agent, fecha de inicio) registrada al emitir tokens.
  - `GET /api/auth/sessions` (lista), `DELETE /api/auth/sessions/{jti}` (revocar
    una), `POST /api/auth/sessions/revoke-others` (cerrar todas salvo la actual).
  - Al rotar el refresh token (`/refresh`) se revoca el anterior; al hacer
    logout se revoca el refresh y su índice.
  - Vista en Seguridad (`index.html` + `app.js`): lista de sesiones con botón
    "Revocar" y "Cerrar otras sesiones".
- `config.py`: `recovery_token_expire_minutes=30`.
- `tests/test_recovery.py` (4) y `tests/test_sessions.py` (3). Suite: **50 pruebas**.

### Fixed
- El stub de `/recover` devolvía el token "para pruebas"; ahora es un flujo
  funcional con token expirable y revocación de sesiones al resetear.

## Fase 1: cierre (MFA, vista Seguridad, tenant estricto), 2026-08-12

### Added
- **Flujo MFA/TOTP completo** (RFC 6238, sin dependencias nuevas): helpers
  `generate_mfa_secret`, `_totp_code`, `verify_totp`, `totp_provisioning_uri`
  en `app/core/security.py`.
- Endpoints `POST /api/auth/mfa/{setup,enable,disable,verify}` en el router de
  auth, con métodos `mfa_setup`, `mfa_enable`, `mfa_disable`, `create_mfa_token`
  y `verify_mfa` en `AuthService`.
- **Login en dos pasos**: si el usuario tiene 2FA activo, `/auth/login` responde
  `mfa_required: true` + `mfa_token`; `/auth/mfa/verify` los canjea por los
  tokens finales.
- **Vista Seguridad** en el frontend (`index.html` + `app.js`): gestión de 2FA
  (configurar/confirmar/regenerar) y cierre de sesión. Nueva página `mfa.html`
  para el segundo paso del login.
- **Verificación estricta del tenant**: `get_current_user` valida que el `tid`
  del token coincida con el tenant de la request (403 si no; el middleware
  devuelve 404 JSON si el tenant no existe).
- `tests/test_mfa.py`: 5 pruebas del flujo MFA y del mismatch de tenant.

### Fixed
- `TenantMiddleware` devolvía 500 cuando el subdominio no existía (la excepción
  se lanzaba fuera de los handlers de FastAPI); ahora responde 404 JSON uniforme.
- Errores JWT no se capturaban: `decode_token` usa PyJWT pero `deps.py` y
  `service.py` capturaban `jose.JWTError` (clase distinta), por lo que un token
  malformado o expirado escapaba como 500. Ahora se captura `jwt.PyJWTError` y
  se responde 401.
- **Anti-replay del segundo paso MFA**: el `mfa_token` era reutilizable dentro
  de su ventana de validez; ahora se marca como usado en Redis al consumirse y
  su reutilización responde 401. Añadidas 2 pruebas (`test_mfa_verify_rejects_malformed_token`,
  `test_mfa_token_single_use`). Suite: **43 pruebas**.

## Corrección CI, 2026-08-11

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

## Actualización de documentación, 2026-08-11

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

## Fase 19: Pulido final (Makefile, Changelog, validación Docker)
- `Makefile` con targets `install`, `install-dev`, `test`, `run`, `docker-up`,
  `docker-down`, `docker-build`, `migrate`, `lint`, `fmt`.
- `CHANGELOG.md`.
- Validación de `docker compose config`.

## Fase 18: Comunicación real (envío)
- `CommunicationService` con proveedor mock y endpoints
  `POST /communication/{correos|sms|whatsapp|push}/{id}/enviar`.
- Acción "Enviar" en el frontend por canal.

## Fase 17: Empaquetado y despliegue
- API base relativa `/api` en el frontend (funciona detrás de Nginx sin CORS).
- `backend/.dockerignore`, `docs/deployment.md`. Middleware de seguridad ya presente.

## Fase 16: Paginación genérica
- `?page=&page_size=` en el listado con `ApiResponse.meta` y paginador en el frontend.

## Fase 15: Ordenamiento genérico
- `?sort=&order=asc|desc` en el listado + cabeceras clicables en el frontend.

## Fase 14: Búsqueda genérica
- `?q=` en el listado (campos de texto) + input de búsqueda en el frontend.

## Fase 13: Exportación genérica (CSV/JSON)
- `GET /{modulo}/{entidad}/export` con permiso `export`; botones en el frontend.

## Fase 12: Panel de control (dashboard)
- `GET /reports/dashboard` (KPIs, estado de pensiones, promedio por sección,
  recaudación 6 meses, movimientos). `index.html` con Chart.js en tiempo real.

## Fase 11: Cálculos financieros/reportes
- Saldo real de pensión (descuentos + becas + moras), cierre de caja detallado,
  indicadores/KPIs del tenant.

## Fase 10: Resolución de nombres (FK) en tablas
- Caché de FK en el frontend: las tablas muestran nombres en vez de IDs.

## Fase 9: Combos dependientes del tenant (fkey)
- Campos `fkey` con selects dinámicos por nombre.

## Fase 8: Integración de cálculos en el frontend
- Consolidado de notas, Generar mora, Prestar/Devolver.

## Fase 7: Lógica de negocio (servicios de dominio)
- Promedio/consolidado, mora/saldo/cierre, préstamo/multa + endpoints + tests.

## Fase 6: Endurecimiento de producción
- Migración inicial Alembic, pruebas (auth, aislamiento, RBAC) y CI.

## Fase 5: Tesorería / Biblioteca / Reportes / Comunicación
- 8 + 4 + 2 + 5 tablas y sus CRUD.

## Fase 4: Académico / Evaluaciones / Asistencia
- Cursos, mallas, secciones, horarios, evaluaciones, notas, actas, asistencia.

## Fase 3: Personas / Admisión / Matrículas
- Registro universal, estudiantes/docentes/administrativos/padres/egresados,
  inscripciones, matrículas con QR.

## Fase 2: Configuración (catálogo estructural)
- 12 entidades de catálogo + seed de valores base.

## Fase 1: Fundación, Multi-Tenancy, Seguridad, Frontend Shell
- Arquitectura, `TenantScopedMixin`, JWT+Redis, RBAC, login, shell SPA.

---
Estado: **producto funcional y desplegable**. Validar con
`cp .env.example .env && docker compose up --build` o
`make install-dev && make test`.
