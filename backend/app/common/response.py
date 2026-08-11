"""DTOs / esquemas de respuesta estándar (envelope consistente).

Justificación: un sobre de respuesta uniforme facilita el consumo por el
frontend y reduce acoplamiento (cumple contrato API estable).
"""
from __future__ import annotations

from pydantic import BaseModel
from typing import Generic, List, Optional, TypeVar

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    items: List[T]
    total: int
    page: int
    size: int
    pages: int


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str
    data: Optional[T] = None
    meta: Optional[dict] = None


class ErrorResponse(BaseModel):
    success: bool = False
    code: str
    message: str
    detail: Optional[str] = None
