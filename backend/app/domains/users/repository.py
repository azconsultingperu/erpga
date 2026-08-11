from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domains.users.models import User
from app.common.repository import BaseRepository


class UserRepository(BaseRepository):
    model = User

    def __init__(self, db: Session):
        super().__init__(db)

    def get_by_username(self, username: str, tenant_id: int) -> Optional[User]:
        return self.db.execute(
            select(User).where(User.tenant_id == tenant_id, User.username == username)
        ).scalar_one_or_none()

    def get_by_email(self, email: str, tenant_id: int) -> Optional[User]:
        return self.db.execute(
            select(User).where(User.tenant_id == tenant_id, User.email == email)
        ).scalar_one_or_none()

    def register_failed_login(self, user: User) -> None:
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=15)
        self.db.flush()

    def reset_failed_login(self, user: User) -> None:
        user.failed_login_attempts = 0
        user.locked_until = None
        self.db.flush()
