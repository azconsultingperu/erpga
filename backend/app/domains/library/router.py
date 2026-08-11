"""Router del módulo Biblioteca (CRUD genérico + préstamo/devolución, módulo `library`)."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.common.crud import build_crud_router
from app.core.deps import RequirePermission, get_tenant
from app.core.exceptions import NotFoundError
from app.domains.library import models, schemas
from app.domains.library.service import LibraryService
from app.infrastructure.db.session import get_db
from app.common.response import ApiResponse

crud_routers = [
    build_crud_router(models.Libro, schemas.LibroCreate, schemas.LibroUpdate, schemas.LibroOut, "/libros", "Libro", "library"),
    build_crud_router(models.Inventario, schemas.InventarioCreate, schemas.InventarioUpdate, schemas.InventarioOut, "/inventario", "Inventario", "library"),
    build_crud_router(models.Prestamo, schemas.PrestamoCreate, schemas.PrestamoUpdate, schemas.PrestamoOut, "/prestamos", "Préstamo", "library"),
    build_crud_router(models.Multa, schemas.MultaCreate, schemas.MultaUpdate, schemas.MultaOut, "/multas", "Multa", "library"),
]

calc_router = APIRouter(tags=["Biblioteca - Préstamos"])


@calc_router.post("/prestar", response_model=ApiResponse[schemas.PrestamoOut], status_code=201)
def prestar(
    payload: schemas.PrestarRequest,
    _: object = Depends(RequirePermission("library:create")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    libro = db.get(models.Libro, payload.libro_id)
    if not libro:
        raise NotFoundError("Libro no encontrado")
    prestamo = LibraryService(db).prestar(libro, payload.estudiante_id, payload.fecha_prestamo)
    db.commit()
    db.refresh(prestamo)
    return ApiResponse(message="Préstamo registrado", data=schemas.PrestamoOut.model_validate(prestamo))


@calc_router.post("/prestamos/{prestamo_id}/devolver", response_model=ApiResponse[dict])
def devolver(
    prestamo_id: int,
    payload: schemas.DevolverRequest | None = None,
    _: object = Depends(RequirePermission("library:edit")),
    db: Session = Depends(get_db),
    _t: int = Depends(get_tenant),
):
    prestamo = db.get(models.Prestamo, prestamo_id)
    if not prestamo:
        raise NotFoundError("Préstamo no encontrado")
    fecha = payload.fecha_devuelto if payload else None
    multa = LibraryService(db).devolver(prestamo, fecha)
    db.commit()
    return ApiResponse[dict](message="Préstamo devuelto", data={"multa": multa})


ROUTERS = crud_routers + [calc_router]
