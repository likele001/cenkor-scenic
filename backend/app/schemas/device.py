from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class DeviceCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=256)
    type: str = Field(..., min_length=1, max_length=64)
    code: str = Field(..., min_length=1, max_length=64)
    model: Optional[str] = None
    location: Optional[str] = None
    install_date: Optional[date] = None
    inspect_due_date: Optional[date] = None
    maintain_vendor: Optional[str] = None
    contact: Optional[str] = None
    owner_id: Optional[int] = None
    status: str = "in_use"


class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    type: Optional[str] = None
    model: Optional[str] = None
    location: Optional[str] = None
    install_date: Optional[date] = None
    inspect_due_date: Optional[date] = None
    maintain_vendor: Optional[str] = None
    contact: Optional[str] = None
    owner_id: Optional[int] = None
    status: Optional[str] = None


class DeviceOut(BaseModel):
    id: int
    name: str
    type: str
    code: str
    model: Optional[str] = None
    location: Optional[str] = None
    install_date: Optional[date] = None
    inspect_due_date: Optional[date] = None
    maintain_vendor: Optional[str] = None
    contact: Optional[str] = None
    owner_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    is_expiring: bool = False
    days_until_due: Optional[int] = None

    class Config:
        from_attributes = True


class DeviceListOut(BaseModel):
    total: int
    list: list[DeviceOut]


class DevicePlanCreate(BaseModel):
    device_id: int
    cycle_type: str = Field(..., pattern="^(monthly|quarterly|semiannual|annual|custom)$")
    next_date: Optional[date] = None
    enabled: bool = True


class DevicePlanOut(BaseModel):
    id: int
    device_id: int
    cycle_type: str
    next_date: Optional[date] = None
    enabled: bool
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceRecordCreate(BaseModel):
    device_id: int
    plan_id: Optional[int] = None
    type: str = Field(..., pattern="^(daily|annual|repair)$")
    content: Optional[str] = None
    executor: Optional[str] = None
    cost: Optional[Decimal] = None
    record_date: Optional[date] = None
    file_ids: list[str] = []


class DeviceRecordOut(BaseModel):
    id: int
    device_id: int
    plan_id: Optional[int] = None
    type: str
    content: Optional[str] = None
    executor: Optional[str] = None
    cost: Optional[Decimal] = None
    record_date: Optional[date] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DeviceRecordListOut(BaseModel):
    total: int
    list: list[DeviceRecordOut]


class ExpiringDeviceOut(BaseModel):
    id: int
    name: str
    type: str
    code: str
    inspect_due_date: Optional[date] = None
    status: str
    days_until_due: Optional[int] = None

    class Config:
        from_attributes = True
