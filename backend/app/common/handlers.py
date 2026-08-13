"""Manejadores de excepciones globales.

Traducen errores de dominio a respuestas JSON uniformes y registran los
errores inesperados para observabilidad.
"""
from __future__ import annotations

import logging

from fastapi import Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.exceptions import EduCoreError
from app.common.response import ErrorResponse

logger = logging.getLogger("educore")


def register_exception_handlers(app) -> None:
    @app.exception_handler(EduCoreError)
    async def handle_business(_: Request, exc: EduCoreError):
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(code=exc.code, message=exc.message, detail=exc.detail).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation(_: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=ErrorResponse(
                code="VALIDATION_ERROR",
                message="Datos de entrada inválidos",
                detail=str(exc.errors()),
            ).model_dump(),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected(_: Request, exc: Exception):
        logger.exception("Error no controlado: %s", exc)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponse(
                code="INTERNAL_ERROR", message="Error interno del servidor"
            ).model_dump(),
        )
