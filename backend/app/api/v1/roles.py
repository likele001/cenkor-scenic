from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.core.exceptions import ForbiddenException
from app.models.user import SysUser
from app.schemas.role import RoleCreate, RoleOut, RoleUpdate
from app.services.role_service import (
    assign_permissions, create_role, delete_role, list_roles, update_role,
)

router = APIRouter(prefix="/roles", tags=["roles"])


def _check_admin(user: SysUser):
    if not user.is_super_admin:
        raise ForbiddenException("Admin access required")


@router.get("", response_model=list[RoleOut])
async def get_roles(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return list_roles(db)


@router.post("", response_model=RoleOut)
async def add_role(
    data: RoleCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return create_role(db, data)


@router.put("/{role_id}", response_model=RoleOut)
async def edit_role(
    role_id: int,
    data: RoleUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    return update_role(db, role_id, data)


@router.delete("/{role_id}")
async def remove_role(
    role_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    delete_role(db, role_id)
    return {"code": 0, "msg": "ok"}


@router.put("/{role_id}/permissions")
async def set_permissions(
    role_id: int,
    permission_codes: list[str],
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    _check_admin(user)
    assign_permissions(db, role_id, permission_codes)
    return {"code": 0, "msg": "ok"}
