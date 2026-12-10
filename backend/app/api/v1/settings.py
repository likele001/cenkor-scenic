from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.system_setting import (
    ExtensionOut, InspectionRuleOut, InspectionRuleUpdate,
    ScenicInfoOut, ScenicInfoUpdate, StorageConfigOut, StorageConfigUpdate,
    SystemVersionOut,
)
from app.services.system_setting_service import (
    get_inspection_rules, get_scenic_info, get_storage_config, get_version_info,
    list_extensions, toggle_extension, update_inspection_rules,
    update_scenic_info, update_storage_config,
)

router = APIRouter(tags=["system-settings"])


@router.get("/settings/scenic-info", response_model=ScenicInfoOut)
async def get_scenic(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_scenic_info(db)


@router.put("/settings/scenic-info", response_model=ScenicInfoOut)
async def update_scenic(
    data: ScenicInfoUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_scenic_info(db, data)


@router.get("/settings/inspection-rules", response_model=InspectionRuleOut)
async def get_rules(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_inspection_rules(db)


@router.put("/settings/inspection-rules", response_model=InspectionRuleOut)
async def update_rules(
    data: InspectionRuleUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_inspection_rules(db, data)


@router.get("/settings/storage", response_model=StorageConfigOut)
async def get_storage(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_storage_config(db)


@router.put("/settings/storage", response_model=StorageConfigOut)
async def update_storage(
    data: StorageConfigUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_storage_config(db, data)


@router.get("/extensions", response_model=list[ExtensionOut])
async def get_extensions(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_extensions(db)


@router.post("/extensions/{ext_id}/toggle", response_model=ExtensionOut)
async def toggle_ext(
    ext_id: str,
    enabled: bool,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return toggle_extension(db, ext_id, enabled)


@router.get("/system/version", response_model=SystemVersionOut)
async def get_version(
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_version_info(db)
