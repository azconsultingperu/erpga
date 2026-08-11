# Documento de Análisis — EduCore ERP

## 1. Contexto y problema
Las instituciones educativas (colegios, institutos, CETPRO, academias, universidades)
gestionan procesos fragmentados en hojas de cálculo o sistemas legacy poco
escalables. No existe una solución SaaS multi-tenant moderna, segura y
comercializable en español orientada al mercado peruano/latino.

## 2. Objetivo
ERP Académico SaaS Multi-Tenant, modular, que cubre el ciclo completo:
admisión → matrícula → académico → evaluación → asistencia → tesorería →
certificados, con reporting y comunicación integrados.

## 3. Actores (tipos de usuario)
Super Admin, Administrador, Director, Subdirector, Secretaria Académica,
Tesorería, Coordinador, Docente, Tutor, Estudiante, Padre, Invitado.
Todos bajo RBAC.

## 4. Requisitos funcionales (resumen por módulo)
- **Seguridad**: login JWT, refresh, 2FA, recuperación, RBAC, auditoría, bloqueo.
- **Configuración**: institución, sedes, carreras, periodos, turnos, parámetros.
- **Personas**: estudiantes, docentes, administrativos, padres, egresados.
- **Admisión / Matrículas / Académico / Evaluaciones / Asistencia / Tesorería /
  Biblioteca / Reportes / Comunicación** (ver enunciado).

## 5. Requisitos no funcionales
- Escalabilidad: miles de usuarios concurrentes (multi-tenant + Redis + índices).
- Seguridad: HTTPS, JWT, RBAC, rate limiting, auditoría, hashing Bcrypt.
- Mantenibilidad: Clean Architecture, SOLID, DDD, pruebas.
- Rendimiento: lazy loading, paginación, cache, compresión.
- Disponibilidad: Docker, Nginx, réplicas de PostgreSQL y Redis.

## 6. Riesgos y mitigaciones
| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| Fuga de datos entre tenants | Crítico | `tenant_id` + filtro global en repositorio + validación de JWT |
| Cuellos de BD | Alto | Índices, pool, cache Redis, paginación |
| Fuerza bruta | Alto | Rate limiting + bloqueo por intentos + Bcrypt |
| Deuda técnica | Medio | Arquitectura por capas, pruebas, lint |

## 7. Decisiones arquitectónicas (ADR)
- **Multi-tenant**: Shared DB / Shared Schema con `tenant_id` + RLS-ready.
  Alternativa documentada: esquema por tenant para aislamiento máximo.
- **Monolito modular** (FastAPI) en vez de microservicios: menor complejidad
  operativa inicial; preparado para extraer módulos como servicios.
- **JWT + Redis refresh**: stateless access, refresh revocable.
