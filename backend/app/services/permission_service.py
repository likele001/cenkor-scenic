from sqlalchemy.orm import Session

from app.models.permission import SysPermission
from app.schemas.permission import PermissionOut


def list_permissions(db: Session) -> list[PermissionOut]:
    perms = db.query(SysPermission).order_by(SysPermission.module, SysPermission.id).all()
    return [PermissionOut.model_validate(p) for p in perms]
