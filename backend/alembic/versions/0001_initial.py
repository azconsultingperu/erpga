"""baseline inicial de EduCore ERP

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-13

Este es el baseline de producción: crea el esquema completo (63 tablas
tenant-scoped) a partir de los modelos declarados en SQLAlchemy. Las
siguientes migraciones deben generarse con
`alembic revision --autogenerate -m "..."` y versionarse en este directorio.
"""

import sqlalchemy as sa
from alembic import op

from app.infrastructure.db.base import Base

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)


def downgrade() -> None:
    bind = op.get_bind()
    Base.metadata.drop_all(bind=bind)
