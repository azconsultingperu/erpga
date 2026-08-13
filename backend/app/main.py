"""Punto de entrada de la API (FastAPI).

Ensambla la aplicación: middlewares de seguridad, CORS, manejo de errores,
routers por dominio y arranque de la base de datos semilla.
"""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.common.handlers import register_exception_handlers
from app.middleware.tenant import TenantMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.domains.tenants.router import router as tenants_router
from app.domains.auth.router import router as auth_router
from app.domains.users.router import router as users_router
from app.domains.rbac.router import router as rbac_router
from app.domains.config.router import ROUTERS as config_routers
from app.domains.people.router import ROUTERS as people_routers
from app.domains.admission.router import ROUTERS as admission_routers
from app.domains.enrollment.router import ROUTERS as enrollment_routers
from app.domains.academic.router import ROUTERS as academic_routers
from app.domains.evaluation.router import ROUTERS as evaluation_routers
from app.domains.attendance.router import ROUTERS as attendance_routers
from app.domains.treasury.router import ROUTERS as treasury_routers
from app.domains.library.router import ROUTERS as library_routers
from app.domains.reports.router import ROUTERS as reports_routers
from app.domains.communication.router import ROUTERS as communication_routers
from app.domains.audit.router import router as audit_router
from app.seed.init import init_db

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.project_name,
    version="1.0.0",
    description="EduCore ERP - Gestión académica (SaaS multi-tenant)",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    docs_url="/docs",
    lifespan=lifespan,
)

# CORS para el frontend (PWA / SPA).
# El frontend usa Bearer tokens (sin cookies), por lo que en desarrollo
# permitimos cualquier origen. En producción restringir vía BACKEND_CORS_ORIGINS.
allow_all = (not settings.is_production) or ("*" in settings.backend_cors_origins)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if allow_all else settings.backend_cors_origins,
    allow_credentials=False if allow_all else True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(TenantMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(SecurityHeadersMiddleware)

API_PREFIX = settings.api_prefix
app.include_router(tenants_router, prefix=API_PREFIX)
app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(users_router, prefix=API_PREFIX)
app.include_router(rbac_router, prefix=API_PREFIX)
for _r in config_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/config")
for _r in people_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/people")
for _r in admission_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/admission")
for _r in enrollment_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/enrollment")
for _r in academic_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/academic")
for _r in evaluation_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/evaluation")
for _r in attendance_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/attendance")
for _r in treasury_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/treasury")
for _r in library_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/library")
for _r in reports_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/reports")
for _r in communication_routers:
    app.include_router(_r, prefix=f"{API_PREFIX}/communication")

app.include_router(audit_router, prefix=API_PREFIX)

register_exception_handlers(app)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok", "product": settings.project_name, "version": "1.0.0"}
