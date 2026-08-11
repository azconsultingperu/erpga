"""Excepciones de dominio y de aplicación con códigos estandarizados.

Justificación: excepciones tipadas permiten mapear a códigos HTTP coherentes
y respuestas JSON uniformes para el frontend y consumidores de la API.
"""
from __future__ import annotations


class EduCoreError(Exception):
    status_code: int = 400
    code: str = "BUSINESS_ERROR"

    def __init__(self, message: str, *, detail: str | None = None):
        self.message = message
        self.detail = detail
        super().__init__(message)


class NotFoundError(EduCoreError):
    status_code = 404
    code = "NOT_FOUND"


class UnauthorizedError(EduCoreError):
    status_code = 401
    code = "UNAUTHORIZED"


class ForbiddenError(EduCoreError):
    status_code = 403
    code = "FORBIDDEN"


class ConflictError(EduCoreError):
    status_code = 409
    code = "CONFLICT"


class ValidationError(EduCoreError):
    status_code = 422
    code = "VALIDATION_ERROR"


class TenantNotFoundError(EduCoreError):
    status_code = 404
    code = "TENANT_NOT_FOUND"
