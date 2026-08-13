"""Conexión a PostgreSQL y gestión de sesiones.

SQLAlchemy 2.x con `psycopg` (pool de conexiones) y una sesión por request
(Unit of Work). El engine usa `pool_pre_ping` para descartar conexiones muertas.
"""
from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,
    pool_size=20,
    max_overflow=40,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    """Dependency de FastAPI que entrega una sesión por request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
