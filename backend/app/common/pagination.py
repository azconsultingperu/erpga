"""Utilidades de paginación (offset/limit con metadata)."""
from __future__ import annotations

from math import ceil
from typing import List, Tuple, TypeVar

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.common.response import Page
from app.infrastructure.db.base import Base

M = TypeVar("M", bound=Base)


def paginate(db: Session, stmt, page: int = 1, size: int = 20) -> Tuple[List, Page]:
    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    pages = ceil(total / size) if size else 1
    rows = db.execute(stmt.limit(size).offset((page - 1) * size)).scalars().all()
    envelope = Page(
        items=list(rows),
        total=total or 0,
        page=page,
        size=size,
        pages=pages,
    )
    return list(rows), envelope
