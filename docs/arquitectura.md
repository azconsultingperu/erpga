# Arquitectura Técnica: EduCore ERP

## Capas (Clean Architecture)
```
Presentation (FastAPI routers / Frontend SPA)
        ▲
Application (Services, DTOs/Pydantic, Casos de uso)
        ▲
Domain (Entidades, Reglas, RBAC, TenantScopedMixin)
        ▲
Infrastructure (SQLAlchemy, PostgreSQL, Redis, S3)
```

Principios aplicados:
- **SOLID**: responsabilidades separadas (Repository, Service, Router).
- **Repository Pattern**: `BaseRepository` aísla la persistencia.
- **Dependency Injection**: FastAPI `Depends` para sesiones, tenant, usuario.
- **DTO Pattern**: esquemas Pydantic de entrada/salida.
- **RBAC**: roles → permisos por módulo:acción.

## Multi-Tenancy
- Cada institución = `tenants` (raíz). Subdominio resuelve el tenant.
- Entidades con datos usan `TenantScopedMixin` → columna `tenant_id`.
- `BaseRepository` inyecta `WHERE tenant_id = :ctx` automáticamente => **sin
  contaminación de datos**.
- `current_tenant_id` (contextvar) se fija por request vía dependencia `get_tenant`.

## Seguridad
- Contraseñas: Bcrypt (passlib). JWT HS256 (access 15 min, refresh 30 días en Redis).
- Cabeceras: CSP, HSTS, X-Frame-Options, nosniff.
- Rate limiting por IP con Redis. Bloqueo por 5 intentos fallidos (15 min).
- Auditoría: `audit_logs` por acción crítica.

## Stack
- Backend: Python 3.13, FastAPI, SQLAlchemy 2.x, Alembic, Pydantic v2.
- Datos: PostgreSQL 16, Redis 7.
- Frontend: HTML5/CSS3/JS ES2026, Font Awesome 6.5.2, animate.css 4.1.1, Chart.js 4.4.3, SweetAlert2 11.
- DevOps: Docker Compose, Nginx, PWA.

## Diagrama de componentes (texto)
```
Browser (PWA) ──HTTPS──> Nginx ──> FastAPI
                                ├─ Auth / Tenants / Users / RBAC
                                ├─ SQLAlchemy ──> PostgreSQL
                                ├─ Redis (cache, rate-limit, refresh)
                                └─ S3-compatible (R2) para archivos
```

## Modelo de datos
- **Fase 1**: `tenants`, `users`, `roles`, `permissions`, `role_permissions`,
  `user_roles`, `audit_logs`.
- **Fase 2 (Configuración)**: `sedes`, `carreras`, `especialidades`, `programas`,
  `periodos`, `semestres`, `ciclos`, `aulas`, `turnos`, `modalidades`,
  `tipos_matricula`, `parametros_generales`. Todas tenant-scoped con índices y
  restricciones de unicidad por institución.
- **Fase 4 (Académico/Evaluaciones/Asistencia)**: `cursos`, `mallas`,
  `malla_detalle`, `competencias`, `resultados_aprendizaje`, `secciones`,
  `horarios`, `evaluaciones`, `notas`, `actas`, `asistencia_estudiantes`,
   `asistencia_docentes`, `justificaciones`.
- **Fase 5 (Tesorería/Biblioteca/Reportes/Comunicación)**: `cajas`, `conceptos`,
  `pensiones`, `pagos`, `descuentos`, `becas`, `moras`, `comprobantes`,
  `libros`, `inventario_biblioteca`, `prestamos`, `multas`, `reportes`,
  `indicadores`, `plantillas`, `correos`, `sms`, `notificaciones_push`,
  `mensajes_whatsapp`.
- **Fase 3 (Personas/Admisión/Matrículas)**: `personas` (registro universal con
  `tipo`), `estudiantes`, `docentes`, `administrativos`, `padres`, `egresados`
  (extensiones 1:1), `inscripciones`, `admision_evaluaciones`, `admision_resultados`,
  `documentos`, `matriculas` (estado: nueva/renovación/reserva/traslado/retiro/reingreso,
  `codigo_qr` autogenerado), `carga_academica`.

### Patrón CRUD genérico
`build_crud_router` genera listar/crear/obtener/actualizar/eliminar para cualquier
entidad tenant-scoped, aplicando RBAC (`config:view/create/edit/delete`) y evitando
repetición (DRY). Así se agregan entidades de catálogo nuevas en minutos.
