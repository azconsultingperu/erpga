from __future__ import annotations

from datetime import datetime
from typing import List

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class PermissionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    module: str
    description: str | None


class RoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    tenant_id: int
    name: str
    code: str
    is_system: bool
    is_active: bool
    permissions: List[PermissionOut] = []


class RoleCreate(BaseModel):
    name: str
    code: str
    permission_codes: List[str] = []


class RoleUpdate(BaseModel):
    name: str | None = None
    is_active: bool | None = None
    permission_codes: List[str] | None = None
