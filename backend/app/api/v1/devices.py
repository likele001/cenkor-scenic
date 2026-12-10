from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, get_db
from app.models.user import SysUser
from app.schemas.device import (
    DeviceCreate, DeviceListOut, DeviceOut, DevicePlanCreate, DevicePlanOut,
    DeviceRecordCreate, DeviceRecordListOut, DeviceRecordOut, DeviceUpdate,
    ExpiringDeviceOut,
)
from app.services.device_service import (
    create_device, create_plan, create_record, delete_device, delete_plan,
    get_device, get_device_out, get_device_records, get_expiring_devices, list_devices, list_plans, list_records,
    update_device,
)

router = APIRouter(tags=["devices"])


# --- Device CRUD ---

@router.post("/devices", response_model=DeviceOut)
async def add_device(
    data: DeviceCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_device(db, data)


@router.get("/devices", response_model=DeviceListOut)
async def get_devices(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    device_type: str | None = None,
    status: str | None = None,
    keyword: str | None = None,
    expiring: bool | None = None,
    alert_days: int = Query(15, ge=1, le=365),
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_devices(db, page, size, device_type, status, keyword, expiring, alert_days)


@router.get("/devices/expiring", response_model=list[ExpiringDeviceOut])
async def get_expiring(
    alert_days: int = Query(15, ge=1, le=365),
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_expiring_devices(db, alert_days)


@router.get("/devices/{device_id}", response_model=DeviceOut)
async def get_device_detail(
    device_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_device_out(db, device_id)


@router.put("/devices/{device_id}", response_model=DeviceOut)
async def update_device_detail(
    device_id: int,
    data: DeviceUpdate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return update_device(db, device_id, data)


@router.delete("/devices/{device_id}")
async def delete_device_detail(
    device_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    delete_device(db, device_id)
    return {"code": 0, "msg": "ok"}


# --- Device Plans ---

@router.post("/device-plans", response_model=DevicePlanOut)
async def add_plan(
    data: DevicePlanCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_plan(db, data)


@router.get("/device-plans", response_model=list[DevicePlanOut])
async def get_plans(
    device_id: int | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_plans(db, device_id)


@router.delete("/device-plans/{plan_id}")
async def delete_plan_detail(
    plan_id: int,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    delete_plan(db, plan_id)
    return {"code": 0, "msg": "ok"}


# --- Device Records ---

@router.post("/device-records", response_model=DeviceRecordOut)
async def add_record(
    data: DeviceRecordCreate,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return create_record(db, data, user.id)


@router.get("/device-records", response_model=DeviceRecordListOut)
async def get_records(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    device_id: int | None = None,
    record_type: str | None = None,
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return list_records(db, page, size, device_id, record_type)


@router.get("/devices/{device_id}/records", response_model=DeviceRecordListOut)
async def get_device_record_detail(
    device_id: int,
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: SysUser = Depends(get_current_user),
):
    return get_device_records(db, device_id, page, size)
