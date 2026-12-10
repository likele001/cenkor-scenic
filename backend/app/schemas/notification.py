from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class NotificationCreate(BaseModel):
    user_id: int
    type: str
    title: str
    content: Optional[str] = None
    biz_type: Optional[str] = None
    biz_id: Optional[str] = None


class NotificationOut(BaseModel):
    id: int
    user_id: int
    type: str
    title: str
    content: Optional[str] = None
    biz_type: Optional[str] = None
    biz_id: Optional[str] = None
    is_read: bool
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationListOut(BaseModel):
    total: int
    list: list[NotificationOut]


class NotificationSummary(BaseModel):
    total: int
    unread: int
