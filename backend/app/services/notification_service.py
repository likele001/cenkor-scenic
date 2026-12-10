import logging
from datetime import datetime, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.notification import SysNotification
from app.models.user import SysUser
from app.schemas.notification import (
    NotificationCreate, NotificationListOut, NotificationOut, NotificationSummary,
)

logger = logging.getLogger(__name__)


def create_notification(db: Session, data: NotificationCreate) -> SysNotification:
    notif = SysNotification(
        user_id=data.user_id,
        type=data.type,
        title=data.title,
        content=data.content,
        biz_type=data.biz_type,
        biz_id=str(data.biz_id) if data.biz_id else None,
    )
    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


def notify_users(db: Session, user_ids: list[int], type: str, title: str, content: str = None,
                 biz_type: str = None, biz_id: str = None) -> int:
    """Send notification to multiple users. Never raises — notification failures must not block business logic."""
    count = 0
    for uid in user_ids:
        try:
            create_notification(db, NotificationCreate(
                user_id=uid, type=type, title=title, content=content,
                biz_type=biz_type, biz_id=biz_id,
            ))
            count += 1
        except Exception as e:
            logger.warning(f"Notification failed for user {uid}: {e}")
    return count


def list_notifications(
    db: Session, user_id: int, page: int = 1, size: int = 20,
    is_read: bool | None = None, type: str | None = None,
) -> NotificationListOut:
    q = db.query(SysNotification).filter(SysNotification.user_id == user_id)
    if is_read is not None:
        q = q.filter(SysNotification.is_read == is_read)
    if type:
        q = q.filter(SysNotification.type == type)
    total = q.count()
    items = q.order_by(SysNotification.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return NotificationListOut(total=total, list=[NotificationOut.model_validate(n) for n in items])


def get_summary(db: Session, user_id: int) -> NotificationSummary:
    total = db.query(func.count(SysNotification.id)).filter(SysNotification.user_id == user_id).scalar() or 0
    unread = db.query(func.count(SysNotification.id)).filter(
        SysNotification.user_id == user_id, SysNotification.is_read == False
    ).scalar() or 0
    return NotificationSummary(total=total, unread=unread)


def mark_read(db: Session, notification_id: int, user_id: int) -> None:
    notif = db.query(SysNotification).filter(
        SysNotification.id == notification_id, SysNotification.user_id == user_id
    ).first()
    if notif:
        notif.is_read = True
        db.commit()


def mark_all_read(db: Session, user_id: int) -> int:
    updated = db.query(SysNotification).filter(
        SysNotification.user_id == user_id, SysNotification.is_read == False
    ).update({SysNotification.is_read: True})
    db.commit()
    return updated


def delete_notification(db: Session, notification_id: int, user_id: int) -> None:
    notif = db.query(SysNotification).filter(
        SysNotification.id == notification_id, SysNotification.user_id == user_id
    ).first()
    if notif:
        db.delete(notif)
        db.commit()
