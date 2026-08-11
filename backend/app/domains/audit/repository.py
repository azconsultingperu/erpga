from __future__ import annotations

from typing import Optional

from sqlalchemy.orm import Session

from app.domains.audit.models import AuditLog
from app.common.repository import BaseRepository


class AuditRepository(BaseRepository):
    model = AuditLog

    def __init__(self, db: Session):
        super().__init__(db)

    def log(
        self,
        *,
        user_id: Optional[int],
        action: str,
        entity: Optional[str] = None,
        entity_id: Optional[int] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        metadata_json: Optional[str] = None,
    ) -> AuditLog:
        entry = AuditLog(
            user_id=user_id,
            action=action,
            entity=entity,
            entity_id=entity_id,
            ip_address=ip_address,
            user_agent=user_agent,
            metadata_json=metadata_json,
        )
        return self.add(entry)
