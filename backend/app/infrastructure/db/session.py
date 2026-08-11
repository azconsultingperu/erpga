"""Conexión a PostgreSQL y gestión de sesiones.

Justificación: SQLAlchemy 2.x con `psycopg` (pool de conexiones) y sesiones
por request (pattern Unit of Work). El engine usa pool_pre_ping para evitar
conexiones muertas en entornos cloud.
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
