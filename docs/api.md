# API REST: EduCore ERP

Base URL: `/api` · Formato: JSON · Auth: `Authorization: Bearer <access_token>`
Tenant: cabecera `X-Tenant-Subdomain` (o subdominio en Host).

## Autenticación
| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | /auth/login | Login → access + refresh token (o `mfa_required` si 2FA activo) |
| POST | /auth/mfa/setup | Generar secreto TOTP (autenticado) |
| POST | /auth/mfa/enable | Activar 2FA confirmando un código TOTP |
| POST | /auth/mfa/verify | Segundo paso del login: mfa_token + código → tokens |
| POST | /auth/mfa/disable | Desactivar 2FA (exige código TOTP válido) |
| POST | /auth/refresh | Renovar access token (revoca el refresh usado) |
| POST | /auth/logout | Revocar refresh token |
| GET | /auth/sessions | Listar sesiones activas (autenticado) |
| DELETE | /auth/sessions/{jti} | Revocar una sesión |
| POST | /auth/sessions/revoke-others | Cerrar todas salvo la actual (`keep_jti`) |
| POST | /auth/recover | Solicitar recuperación (token expirable en Redis) |
| POST | /auth/recover/confirm | Confirmar nueva contraseña (revoca todas las sesiones) |

**Login request**
```json
{ "username": "admin", "password": "Admin123!", "tenant_subdomain": "demo" }
```
**Respuesta**
```json
{ "success": true, "message": "Inicio de sesión exitoso",
  "data": { "access_token": "...", "refresh_token": "...", "token_type": "bearer", "expires_in": 900 } }
```

## Auditoría
| Método | Ruta | Permiso | Descripción |
|--------|------|---------|-------------|
| GET | /audit | security:view | Consultar el log con filtros y paginación |
| GET | /audit/export | security:export | Exportar el log a CSV o JSON (`?format=csv\|json`) |

**Parámetros de `GET /audit`** (todos opcionales):
- `q`: búsqueda libre en acción/entidad/user-agent
- `user_id`: filtrar por usuario
- `action`: acción exacta (ej. `auth.login`, `config.create`)
- `entity`: entidad (ej. `Alumno`, `Seccion`)
- `fecha_desde` / `fecha_hasta`: rango de fechas (YYYY-MM-DD)
- `sort` + `order` (`asc`/`desc`, por defecto `desc` por `created_at`)
- `page` + `page_size` (≤200) para paginar

**Ejemplo**
```
GET /api/audit?action=auth.login&fecha_desde=2026-08-01&page=1&page_size=50
GET /api/audit/export?format=csv&entity=Seccion
```

## Tenants (onboarding SaaS)
| Método | Ruta | Permiso |
|--------|------|---------|
| POST | /tenants | público (crea institución + admin) |

## Usuarios
| Método | Ruta | Permiso |
|--------|------|---------|
| GET | /users/me | autenticado |
| GET | /users | people:view |
| POST | /users | people:create |
| GET | /users/{id} | people:view |
| PUT | /users/{id} | people:edit |

## RBAC
| Método | Ruta | Permiso |
|--------|------|---------|
| GET | /rbac/permissions | security:view |
| GET | /rbac/roles | security:view |
| POST | /rbac/roles | security:create |
| PUT | /rbac/roles/{id} | security:edit |

## Códigos de permiso
Formato `modulo:accion`. Módulos: security, config, people, admission,
enrollment, academic, evaluation, attendance, treasury, library, reports,
communication. Acciones: view, create, edit, delete, export. Comodines: `*:*`,
`modulo:*`.

## Configuración (catálogo estructural)
Todas las rutas requieren permiso `config:view/create/edit/delete` y la cabecera
de tenant. El CRUD es genérico para 12 entidades:

| Método | Ruta | Descripción |
|--------|------|-------------|
| GET/POST | /config/sedes | Sedas |
| GET/POST | /config/carreras | Carreras |
| GET/POST | /config/especialidades | Especialidades |
| GET/POST | /config/programas | Programas |
| GET/POST | /config/periodos | Periodos académicos |
| GET/POST | /config/semestres | Semestres |
| GET/POST | /config/ciclos | Ciclos |
| GET/POST | /config/aulas | Aulas |
| GET/POST | /config/turnos | Turnos |
| GET/POST | /config/modalidades | Modalidades |
| GET/POST | /config/tipos-matricula | Tipos de matrícula |
| GET/POST | /config/parametros | Parámetros generales |

Cada una admite `GET /config/{entidad}/{id}`, `PUT /config/{entidad}/{id}` y
`DELETE /config/{entidad}/{id}`. Al crear una institución se siembran turnos,
modalidades, tipos de matrícula, ciclos, sede central y periodo del año actual.

Frontend: `config.html` (pestañas + CRUD genérico por entidad).

## Personas (módulo `people`)
| Método | Ruta | Descripción |
|--------|------|-------------|
| GET/POST | /people/personas | Registro universal (tipo: estudiante/docente/administrativo/padre/egresado) |
| GET/POST | /people/estudiantes | Estudiantes (extensión 1:1) |
| GET/POST | /people/docentes | Docentes |
| GET/POST | /people/administrativos | Administrativos |
| GET/POST | /people/padres | Padres / Apoderados |
| GET/POST | /people/egresados | Egresados |

Cada una con `GET/PUT/DELETE /people/{entidad}/{id}`.

## Admisión (módulo `admission`)
| Método | Ruta |
|--------|------|
| GET/POST | /admission/inscripciones |
| GET/POST | /admission/evaluaciones |
| GET/POST | /admission/resultados |
| GET/POST | /admission/documentos |

## Matrículas (módulo `enrollment`)
| Método | Ruta |
|--------|------|
| GET/POST | /enrollment/matriculas (estado: nueva/renovacion/reserva/traslado/retiro/reingreso; `codigo_qr` autogenerado) |
| GET/POST | /enrollment/carga-academica |

Todos requieren la cabecera `X-Tenant-Subdomain` y token con el permiso
correspondiente (`people:*` / `admission:*` / `enrollment:*`).

Frontend: `modules.html` (pestañas Personas/Admisión/Matrículas).

## Tesorería, Biblioteca, Reportes, Comunicación
Todas requieren token + cabecera de tenant y el permiso del módulo
(`treasury:*` / `library:*` / `reports:*` / `communication:*`).

| Módulo | Rutas (bajo `/api/<modulo>`) |
|--------|------|
| Tesorería | `/cajas`, `/conceptos`, `/pensiones`, `/pagos`, `/descuentos`, `/becas`, `/moras`, `/comprobantes` |
| Biblioteca | `/libros`, `/inventario`, `/prestamos`, `/multas` |
| Reportes | `/reportes`, `/indicadores` |
| Comunicación | `/plantillas`, `/correos`, `/sms`, `/push`, `/whatsapp` |

El módulo de Comunicación también expone envío (proveedor mock en desarrollo):
`POST /api/communication/correos/{id}/enviar`, `POST /api/communication/sms/{id}/enviar`,
`POST /api/communication/whatsapp/{id}/enviar`, `POST /api/communication/push/{id}/enviar`
(marcan el registro como `enviado` y registran `fecha_envio`). El frontend tiene la
acción "Enviar" por fila en cada canal.

Cada ruta admite `GET/POST`, `GET/PUT/DELETE /{id}`.

### Exportación genérica
Todo CRUD genérico expone `GET /api/{modulo}/{entidad}/export?format=csv|json`
(protegido por el permiso `export` del módulo). Devuelve los registros del tenant
en CSV o JSON (descarga adjunta). El frontend muestra botones "Exportar CSV/JSON"
en la barra de herramientas de cada entidad.

### Búsqueda genérica
El listado de cualquier entidad acepta `?q=texto` para filtrar por coincidencia
(en minúsculas) en sus campos de tipo texto, dentro del tenant. El frontend tiene
un input "Buscar…" en la barra de herramientas que dispara este filtro.

### Ordenamiento
El listado acepta `?sort=columna&order=asc|desc` para ordenar por cualquier
columna de la entidad. En el frontend, al hacer clic en una cabecera se alterna
entre ascendente y descendente.

### Paginación
El listado acepta `?page=&page_size=` (ambos obligatorios para paginar). La
respuesta incluye `meta = {total, page, page_size, pages}`. Si no se envían,
devuelve todos los registros (`meta: null`). El frontend muestra un paginador
(Anterior/Siguiente) cuando hay metadata.

Frontend: `operations.html` (pestañas por entidad).

## Cálculos de dominio (endpoints de negocio)
Requieren token + cabecera de tenant y el permiso correspondiente.

| Módulo | Ruta | Descripción |
|--------|------|-------------|
| Evaluación | `GET /api/evaluation/consolidado?seccion_id=` | Promedio ponderado por estudiante de la sección |
| Tesorería | `POST /api/treasury/pensiones/{id}/generar-mora` | Genera mora si la pensión está vencida (no duplica) |
| Tesorería | `GET /api/treasury/cajas/{id}/cierre?fecha=` | Total de pagos de la caja en la fecha |
| Biblioteca | `POST /api/library/prestar` | Registra préstamo (desc. disponibles, fija devolución) |
| Biblioteca | `POST /api/library/prestamos/{id}/devolver` | Devuelve y calcula multa por retraso |
| Tesorería | `GET /api/treasury/pensiones/{id}/saldo` | Saldo real: monto − pagado − descuentos − becas + moras (nunca negativo) |
| Tesorería | `GET /api/treasury/cajas/{id}/cierre-detallado?fecha=` | Cierre con desglose por método de pago |
| Reportes | `GET /api/reports/kpi` | KPIs del tenant: pensiones vencidas, libros prestados, promedio general, % asistencia |
| Reportes | `GET /api/reports/dashboard` | Panel: KPIs + estado de pensiones + promedio por sección + recaudación 6 meses + movimientos recientes |

## Resumen de tablas
Fases 1-5: **63 tablas** tenant-scoped (rumbo al objetivo de >80 con
hardening de producción: índices compuestos, triggers, vistas de reportes y
tablas de auditoría extendida).


## Ejemplo con curl
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" -H "X-Tenant-Subdomain: demo" \
  -d '{"username":"admin","password":"Admin123!","tenant_subdomain":"demo"}'
```
