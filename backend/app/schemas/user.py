from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)
    password: str = Field(..., min_length=6, max_length=128)
    real_name: Optional[str] = None
    phone: Optional[str] = None
    status: int = 1


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    phone: Optional[str] = None
    status: Optional[int] = None


class UserResetPassword(BaseModel):
    new_password: str = Field(..., min_length=6, max_length=128)


class UserOut(BaseModel):
    id: int
    username: str
    phone: Optional[str] = None
    real_name: Optional[str] = None
    status: int
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserListOut(BaseModel):
    total: int
    list: list[UserOut]
