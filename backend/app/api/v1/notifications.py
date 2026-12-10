from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.notification import (
    NotificationListOut, NotificationOut, NotificationSummary,
)
from app.services.notification_service import (
    create_notification, delete_notification, get_summary, list_notifications,
    mark_all_read, mark_read,
)

router = APIRouter(tags=["notifications"])


@router.get("/notifications", response_model=NotificationListOut)
async def get_notifications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    is_read: bool | None = None,
    type: str | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_notifications(db, user.id, page, size, is_read, type)


@router.get("/notifications/summary", response_model=NotificationSummary)
async def get_notif_summary(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_summary(db, user.id)


@router.post("/notifications/{notification_id}/read")
async def read_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    mark_read(db, notification_id, user.id)
    return {"code": 0, "msg": "ok"}


@router.post("/notifications/read-all")
async def read_all(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    count = mark_all_read(db, user.id)
    return {"code": 0, "msg": "ok", "data": {"updated": count}}


@router.delete("/notifications/{notification_id}")
async def delete_notif(
    notification_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    delete_notification(db, notification_id, user.id)
    return {"code": 0, "msg": "ok"}
