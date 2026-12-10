from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field


class HazardCreate(BaseModel):
    point_id: int
    inspection_id: Optional[int] = None
    category: str = Field(..., min_length=1, max_length=64)
    risk_level: str = Field(..., pattern="^(general|major|critical)$")
    description: str = Field(..., min_length=5)
    file_ids: list[str] = []


class HazardOut(BaseModel):
    id: int
    code: str
    point_id: int
    point_name: Optional[str] = None
    inspection_id: Optional[int] = None
    category: str
    risk_level: str
    description: str
    reporter_id: int
    created_at: datetime
    work_order_code: Optional[str] = None

    class Config:
        from_attributes = True


class HazardListOut(BaseModel):
    total: int
    list: list[HazardOut]


class DispatchRequest(BaseModel):
    assignee_ids: list[int]
    deadline_hours: int = Field(24, ge=1, le=720)
    remark: Optional[str] = None


class RepairRequest(BaseModel):
    solution: Optional[str] = None
    materials: Optional[str] = None
    cost: Optional[Decimal] = None
    remark: Optional[str] = None
    file_ids: list[str] = []


class ReviewRequest(BaseModel):
    passed: bool = True
    remark: Optional[str] = None


class WorkOrderOut(BaseModel):
    id: int
    code: str
    hazard_id: int
    point_id: int
    status: str
    assignee_ids: Optional[list[int]] = None
    deadline: Optional[datetime] = None
    closed_at: Optional[datetime] = None
    overdue_flag: bool
    hazard: Optional[HazardOut] = None
    repair: Optional[dict] = None

    class Config:
        from_attributes = True


class WorkOrderListOut(BaseModel):
    total: int
    list: list[WorkOrderOut]


class WorkOrderLogOut(BaseModel):
    id: int
    order_id: int
    from_status: Optional[str] = None
    to_status: str
    operator_id: int
    remark: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
