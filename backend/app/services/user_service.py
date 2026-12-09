from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.core.security import hash_password
from app.models.operation_log import SysOperationLog
from app.models.user import SysUser
from app.models.user_role import sys_user_role
from app.schemas.user import UserCreate, UserListOut, UserOut, UserResetPassword, UserUpdate


def create_user(db: Session, data: UserCreate, operator_id: int | None = None) -> SysUser:
    existing = db.query(SysUser).filter(SysUser.username == data.username).first()
    if existing:
        raise ValidationException("Username already exists")

    user = SysUser(
        username=data.username,
        password_hash=hash_password(data.password),
        real_name=data.real_name,
        phone=data.phone,
        status=data.status,
    )
    db.add(user)
    db.flush()
    db.add(SysOperationLog(
        user_id=operator_id, module="user", action="create",
        target_type="user", target_id=user.id,
        after_json={"username": user.username, "real_name": user.real_name},
    ))
    db.commit()
    db.refresh(user)
    return user


def update_user(db: Session, user_id: int, data: UserUpdate, operator_id: int | None = None) -> SysUser:
    user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.deleted_at.is_(None)).first()
    if not user:
        raise NotFoundException("User not found")

    before = {"real_name": user.real_name, "phone": user.phone, "status": user.status}
    if data.real_name is not None:
        user.real_name = data.real_name
    if data.phone is not None:
        user.phone = data.phone
    if data.status is not None:
        user.status = data.status
    after = {"real_name": user.real_name, "phone": user.phone, "status": user.status}

    db.add(SysOperationLog(
        user_id=operator_id, module="user", action="update",
        target_type="user", target_id=user_id,
        before_json=before, after_json=after,
    ))
    db.commit()
    db.refresh(user)
    return user


def delete_user(db: Session, user_id: int, operator_id: int | None = None) -> None:
    user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.deleted_at.is_(None)).first()
    if not user:
        raise NotFoundException("User not found")
    if user.is_builtin:
        raise ValidationException("Cannot delete built-in user")

    user.deleted_at = db.query(SysUser).filter(SysUser.id == user_id).first().deleted_at
    from datetime import datetime, timezone
    user.deleted_at = datetime.now(timezone.utc)
    db.add(SysOperationLog(
        user_id=operator_id, module="user", action="delete",
        target_type="user", target_id=user_id,
    ))
    db.commit()


def reset_password(db: Session, user_id: int, data: UserResetPassword, operator_id: int | None = None) -> None:
    user = db.query(SysUser).filter(SysUser.id == user_id, SysUser.deleted_at.is_(None)).first()
    if not user:
        raise NotFoundException("User not found")

    user.password_hash = hash_password(data.new_password)
    db.add(SysOperationLog(
        user_id=operator_id, module="user", action="reset_password",
        target_type="user", target_id=user_id,
    ))
    db.commit()


def list_users(db: Session, page: int = 1, size: int = 20, keyword: str | None = None) -> UserListOut:
    q = db.query(SysUser).filter(SysUser.deleted_at.is_(None))
    if keyword:
        q = q.filter(
            (SysUser.username.contains(keyword)) |
            (SysUser.real_name.contains(keyword)) |
            (SysUser.phone.contains(keyword))
        )
    total = q.count()
    users = q.order_by(SysUser.id.desc()).offset((page - 1) * size).limit(size).all()
    return UserListOut(total=total, list=[UserOut.model_validate(u) for u in users])


def authenticate(db: Session, username: str, password: str) -> SysUser:
    user = db.query(SysUser).filter(SysUser.username == username, SysUser.deleted_at.is_(None)).first()
    if not user:
        raise ValidationException("Invalid username or password")
    from app.core.security import verify_password
    if not verify_password(password, user.password_hash):
        raise ValidationException("Invalid username or password")
    if user.status != 1:
        raise ValidationException("User is disabled")
    return user
