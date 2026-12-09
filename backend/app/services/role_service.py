from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.permission import SysPermission
from app.models.role import SysRole
from app.models.user_role import sys_role_permission
from app.schemas.role import RoleCreate, RoleOut, RoleUpdate


def create_role(db: Session, data: RoleCreate) -> SysRole:
    existing = db.query(SysRole).filter(SysRole.code == data.code).first()
    if existing:
        raise ValidationException("Role code already exists")

    role = SysRole(code=data.code, name=data.name)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


def update_role(db: Session, role_id: int, data: RoleUpdate) -> SysRole:
    role = db.query(SysRole).filter(SysRole.id == role_id).first()
    if not role:
        raise NotFoundException("Role not found")
    if data.name is not None:
        role.name = data.name
    db.commit()
    db.refresh(role)
    return role


def delete_role(db: Session, role_id: int) -> None:
    role = db.query(SysRole).filter(SysRole.id == role_id).first()
    if not role:
        raise NotFoundException("Role not found")
    if role.is_builtin:
        raise ValidationException("Cannot delete built-in role")
    db.delete(role)
    db.commit()


def list_roles(db: Session) -> list[RoleOut]:
    roles = db.query(SysRole).order_by(SysRole.id).all()
    result = []
    for r in roles:
        perms = db.execute(
            select(SysPermission.code)
            .join(sys_role_permission, sys_role_permission.c.permission_id == SysPermission.id)
            .where(sys_role_permission.c.role_id == r.id)
        ).scalars().all()
        result.append(RoleOut(
            id=r.id, code=r.code, name=r.name, is_builtin=r.is_builtin,
            permissions=list(perms),
        ))
    return result


def assign_permissions(db: Session, role_id: int, permission_codes: list[str]) -> None:
    role = db.query(SysRole).filter(SysRole.id == role_id).first()
    if not role:
        raise NotFoundException("Role not found")

    db.execute(sys_role_permission.delete().where(sys_role_permission.c.role_id == role_id))
    perms = db.query(SysPermission).filter(SysPermission.code.in_(permission_codes)).all()
    for p in perms:
        db.execute(sys_role_permission.insert().values(role_id=role_id, permission_id=p.id))
    db.commit()
