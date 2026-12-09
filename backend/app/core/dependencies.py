from typing import Optional

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.exceptions import ForbiddenException, ValidationException
from app.core.security import decode_access_token
from app.models.user import SysUser


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> SysUser:
    if not authorization or not authorization.startswith("Bearer "):
        raise ForbiddenException("Missing or invalid token")
    token = authorization.split(" ", 1)[1]
    try:
        payload = decode_access_token(token)
    except ValueError:
        raise ForbiddenException("Invalid or expired token")

    user_id = payload.get("sub")
    if not user_id:
        raise ForbiddenException("Invalid token payload")

    user = db.query(SysUser).filter(SysUser.id == int(user_id), SysUser.deleted_at.is_(None)).first()
    if not user:
        raise ForbiddenException("User not found")
    if user.status != 1:
        raise ForbiddenException("User is disabled")
    return user
