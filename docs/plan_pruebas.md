# Plan de Pruebas — EduCore ERP (Fase 1)

## 1. Pruebas de seguridad (QA + Ciberseguridad)
- [ ] Login con credenciales válidas retorna tokens.
- [ ] Login con contraseña incorrecta incrementa intentos y bloquea tras 5.
- [ ] Access token expira en 15 min; refresh renueva correctamente.
- [ ] Refresh revocado (logout) no permite renovar.
- [ ] Rate limiting: >120 req/min devuelve 429.
- [ ] Cabeceras de seguridad presentes (CSP, HSTS, X-Frame-Options).
- [ ] SQL injection mitigada por SQLAlchemy (parametrización).
- [ ] XSS: CSP + escape de salida en frontend.

## 2. Pruebas de Multi-Tenancy
- [ ] Usuario de `demo` no ve datos de otro tenant.
- [ ] `tenant_id` se aplica en todas las queries scoped (repo).
- [ ] Crear institución vía `/tenants` siembra roles y admin.

## 3. Pruebas funcionales
- [ ] CRUD de usuarios con validaciones (email, longitud password).
- [ ] Asignación de roles y permisos efectiva en endpoints protegidos.
- [ ] `GET /users/me` refleja perfil y roles.

## 4. Pruebas de rendimiento
- [ ] Índices en `tenant_id`, `email`, `subdomain`, `code`.
- [ ] Paginación en listados (preparado en `common/pagination.py`).
- [ ] Cache de lecturas frecuentes en Redis.

## 5. Pruebas de UI/UX
- [ ] Modo claro/oscuro persiste en localStorage.
- [ ] Responsive en móvil/tablet/desktop.
- [ ] Tiempos de carga < 1.5s (lazy loading de gráficos).

## 6. Automatización propuesta
- Pytest para API (auth, rbac, tenant isolation).
- Playwright para flujos de UI.
- CI: lint (ruff/flake8), type-check (mypy), pruebas en PR.
