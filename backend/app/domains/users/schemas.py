from __future__ import annotations

from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=60)
    email: EmailStr
    full_name: str = Field(min_length=2, max_length=200)
    password: str = Field(min_length=8, max_length=128)
    role_codes: List[str] = []


class UserUpdate(BaseModel):
    full_name: str | None = None
    email: EmailStr | None = None
    is_active: bool | None = None
    role_codes: List[str] | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tenant_id: int
    username: str
    email: str
    full_name: str
    is_active: bool
    is_superuser: bool
    mfa_enabled: bool


class UserWithRoles(UserOut):
    roles: List[str] = []
