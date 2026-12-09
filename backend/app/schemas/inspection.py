from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class InspectionSubmit(BaseModel):
    point_id: int
    result: str = Field(..., pattern="^(normal|hazard)$")
    remark: Optional[str] = None
    lng: Optional[Decimal] = None
    lat: Optional[Decimal] = None
    gps_valid: bool = True
    file_ids: list[str] = []


class InspectionOut(BaseModel):
    id: int
    point_id: int
    point_name: Optional[str] = None
    user_id: int
    result: str
    remark: Optional[str] = None
    lng: Optional[Decimal] = None
    lat: Optional[Decimal] = None
    gps_valid: bool
    created_at: datetime
    photos: list[str] = []

    class Config:
        from_attributes = True


class InspectionListOut(BaseModel):
    total: int
    list: list[InspectionOut]


class FileUploadOut(BaseModel):
    file_id: str
    url: str
