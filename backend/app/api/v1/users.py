from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.exceptions import ForbiddenException
from app.models.user import SysUser
from app.schemas.user import UserCreate, UserListOut, UserOut, UserResetPassword, UserUpdate
from app.services.user_service import (
    create_user, delete_user, list_users, reset_password, update_user,
)

router = APIRouter(prefix="/users", tags=["users"])


def _check_admin(user: SysUser):
    if not user.is_super_admin:
        raise ForbiddenException("Admin access required")


@router.get("", response_model=UserListOut)
async def get_users(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    keyword: str | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return list_users(db, page, size, keyword)


@router.post("", response_model=UserOut)
async def add_user(
    data: UserCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return create_user(db, data, operator_id=user.id)


@router.put("/{user_id}", response_model=UserOut)
async def edit_user(
    user_id: int,
    data: UserUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return update_user(db, user_id, data, operator_id=user.id)


@router.delete("/{user_id}")
async def remove_user(
    user_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    delete_user(db, user_id, operator_id=user.id)
    return {"code": 0, "msg": "ok"}


@router.post("/{user_id}/reset-password")
async def reset_pwd(
    user_id: int,
    data: UserResetPassword,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    reset_password(db, user_id, data, operator_id=user.id)
    return {"code": 0, "msg": "ok"}
