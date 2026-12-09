from typing import Optional

from pydantic import BaseModel, Field


class RoleCreate(BaseModel):
    code: str = Field(..., min_length=2, max_length=64)
    name: str = Field(..., min_length=1, max_length=128)


class RoleUpdate(BaseModel):
    name: Optional[str] = None


class RoleOut(BaseModel):
    id: int
    code: str
    name: str
    is_builtin: bool
    permissions: list[str] = []

    class Config:
        from_attributes = True
