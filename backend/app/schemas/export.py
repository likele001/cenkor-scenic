from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel


class ExportRequest(BaseModel):
    type: str  # inspection | hazard | work_order | device
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    point_category_id: Optional[int] = None
    risk_level: Optional[str] = None
    order_status: Optional[str] = None
    assignee_id: Optional[int] = None


class ExportTaskOut(BaseModel):
    id: int
    type: str
    status: str
    file_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
