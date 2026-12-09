from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class CategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=128)
    icon: Optional[str] = None
    sort: int = 0


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    icon: Optional[str] = None
    sort: Optional[int] = None


class CategoryOut(BaseModel):
    id: int
    name: str
    icon: Optional[str] = None
    sort: int
    is_builtin: bool

    class Config:
        from_attributes = True


class PointCreate(BaseModel):
    category_id: int
    org_unit_id: Optional[int] = None
    name: str = Field(..., min_length=1, max_length=256)
    address: Optional[str] = None
    lng: Optional[Decimal] = None
    lat: Optional[Decimal] = None
    cycle_type: str = "daily"
    cycle_value: Optional[str] = None
    risk_level: str = "general"
    owner_id: Optional[int] = None


class PointUpdate(BaseModel):
    category_id: Optional[int] = None
    org_unit_id: Optional[int] = None
    name: Optional[str] = None
    address: Optional[str] = None
    lng: Optional[Decimal] = None
    lat: Optional[Decimal] = None
    cycle_type: Optional[str] = None
    cycle_value: Optional[str] = None
    risk_level: Optional[str] = None
    owner_id: Optional[int] = None
    status: Optional[str] = None


class PointOut(BaseModel):
    id: int
    category_id: int
    org_unit_id: Optional[int] = None
    name: str
    address: Optional[str] = None
    lng: Optional[Decimal] = None
    lat: Optional[Decimal] = None
    cycle_type: str
    cycle_value: Optional[str] = None
    risk_level: str
    owner_id: Optional[int] = None
    qr_token: str
    status: str
    category_name: Optional[str] = None
    last_inspected_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PointListOut(BaseModel):
    total: int
    list: list[PointOut]
