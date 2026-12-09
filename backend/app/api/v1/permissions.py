from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.permission import PermissionOut
from app.services.permission_service import list_permissions

router = APIRouter(prefix="/permissions", tags=["permissions"])


@router.get("", response_model=list[PermissionOut])
async def get_permissions(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_permissions(db)
