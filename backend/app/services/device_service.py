from datetime import date, datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException, ValidationException
from app.models.device import Device, DevicePlan, DeviceRecord
from app.models.user import SysUser
from app.schemas.device import (
    DeviceCreate, DeviceListOut, DeviceOut, DevicePlanCreate,
    DevicePlanOut, DeviceRecordCreate, DeviceRecordListOut, DeviceRecordOut,
    DeviceUpdate, ExpiringDeviceOut,
)

DEVICE_TYPES = ("观光车", "游船", "竹筏", "滑道", "游乐设施", "消防器材", "电梯", "其他")
DEVICE_STATUSES = ("in_use", "stopped", "scrapped")
CYCLE_MAP = {"monthly": 30, "quarterly": 90, "semiannual": 180, "annual": 365}


def _gen_code(db: Session, prefix: str) -> str:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")
    full_prefix = f"{prefix}-{today}-"
    last = db.query(func.max(Device.code)).filter(Device.code.like(f"{full_prefix}%")).scalar()
    seq = int(last.rsplit("-", 1)[1]) + 1 if last else 1
    return f"{full_prefix}{seq:04d}"


def create_device(db: Session, data: DeviceCreate) -> DeviceOut:
    existing = db.query(Device).filter(Device.code == data.code).first()
    if existing:
        raise ValidationException(f"Device code '{data.code}' already exists")

    device = Device(
        name=data.name,
        type=data.type,
        code=data.code,
        model=data.model,
        location=data.location,
        install_date=data.install_date,
        inspect_due_date=data.inspect_due_date,
        maintain_vendor=data.maintain_vendor,
        contact=data.contact,
        owner_id=data.owner_id,
        status=data.status,
    )
    db.add(device)
    db.commit()
    db.refresh(device)
    return get_device_out(db, device.id)


def update_device(db: Session, device_id: int, data: DeviceUpdate) -> DeviceOut:
    device = db.query(Device).filter(Device.id == device_id, Device.deleted_at.is_(None)).first()
    if not device:
        raise NotFoundException("Device not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(device, key, value)
    db.commit()
    db.refresh(device)
    return get_device_out(db, device_id)


def delete_device(db: Session, device_id: int) -> None:
    device = db.query(Device).filter(Device.id == device_id, Device.deleted_at.is_(None)).first()
    if not device:
        raise NotFoundException("Device not found")
    device.deleted_at = datetime.now(timezone.utc)
    db.commit()


def get_device(db: Session, device_id: int) -> Device:
    device = db.query(Device).filter(Device.id == device_id, Device.deleted_at.is_(None)).first()
    if not device:
        raise NotFoundException("Device not found")
    return device


def get_device_out(db: Session, device_id: int, alert_days: int = 15) -> DeviceOut:
    device = get_device(db, device_id)
    out = DeviceOut.model_validate(device)
    due = device.inspect_due_date
    if due and device.status == "in_use":
        delta = (due - date.today()).days
        out.days_until_due = delta
        out.is_expiring = delta <= alert_days
    return out


def list_devices(
    db: Session, page: int = 1, size: int = 20,
    device_type: str | None = None, status: str | None = None,
    keyword: str | None = None, expiring: bool | None = None,
    alert_days: int = 15,
) -> DeviceListOut:
    q = db.query(Device).filter(Device.deleted_at.is_(None))
    if device_type:
        q = q.filter(Device.type == device_type)
    if status:
        q = q.filter(Device.status == status)
    if keyword:
        q = q.filter(
            Device.name.contains(keyword) | Device.code.contains(keyword) |
            Device.model.contains(keyword) | Device.location.contains(keyword)
        )
    total = q.count()
    devices = q.order_by(Device.created_at.desc()).offset((page - 1) * size).limit(size).all()

    today = date.today()
    result = []
    for d in devices:
        out = DeviceOut.model_validate(d)
        # expiry check
        due = d.inspect_due_date
        if due and d.status == "in_use":
            delta = (due - today).days
            out.days_until_due = delta
            out.is_expiring = delta <= alert_days
        result.append(out)

    if expiring is not None:
        result = [r for r in result if r.is_expiring == expiring]

    return DeviceListOut(total=total, list=result)


def get_expiring_devices(db: Session, alert_days: int = 15) -> list[ExpiringDeviceOut]:
    today = date.today()
    cutoff = today + timedelta(days=alert_days)
    devices = db.query(Device).filter(
        Device.deleted_at.is_(None),
        Device.status == "in_use",
        Device.inspect_due_date.isnot(None),
        Device.inspect_due_date <= cutoff,
    ).order_by(Device.inspect_due_date.asc()).all()

    result = []
    for d in devices:
        delta = (d.inspect_due_date - today).days
        out = ExpiringDeviceOut.model_validate(d)
        out.days_until_due = delta
        result.append(out)
    return result


# --- Device Plans ---

def create_plan(db: Session, data: DevicePlanCreate) -> DevicePlan:
    device = db.query(Device).filter(Device.id == data.device_id).first()
    if not device:
        raise NotFoundException("Device not found")

    plan = DevicePlan(
        device_id=data.device_id,
        cycle_type=data.cycle_type,
        next_date=data.next_date,
        enabled=data.enabled,
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


def list_plans(db: Session, device_id: int | None = None) -> list[DevicePlanOut]:
    q = db.query(DevicePlan)
    if device_id is not None:
        q = q.filter(DevicePlan.device_id == device_id)
    plans = q.order_by(DevicePlan.created_at.desc()).all()
    return [DevicePlanOut.model_validate(p) for p in plans]


def delete_plan(db: Session, plan_id: int) -> None:
    plan = db.query(DevicePlan).filter(DevicePlan.id == plan_id).first()
    if not plan:
        raise NotFoundException("Plan not found")
    db.delete(plan)
    db.commit()


# --- Device Records ---

def create_record(db: Session, data: DeviceRecordCreate, user_id: int = 0) -> DeviceRecord:
    device = db.query(Device).filter(Device.id == data.device_id, Device.deleted_at.is_(None)).first()
    if not device:
        raise NotFoundException("Device not found")

    record = DeviceRecord(
        device_id=data.device_id,
        plan_id=data.plan_id,
        type=data.type,
        content=data.content,
        executor=data.executor,
        cost=data.cost,
        record_date=data.record_date or date.today(),
    )
    db.add(record)

    # advance plan next_date if linked
    if data.plan_id:
        plan = db.query(DevicePlan).filter(DevicePlan.id == data.plan_id).first()
        if plan and plan.enabled:
            days = CYCLE_MAP.get(plan.cycle_type, 30)
            plan.next_date = (plan.next_date or date.today()) + timedelta(days=days)
            db.add(plan)

    db.commit()
    db.refresh(record)
    return record


def list_records(
    db: Session, page: int = 1, size: int = 20,
    device_id: int | None = None, record_type: str | None = None,
) -> DeviceRecordListOut:
    q = db.query(DeviceRecord)
    if device_id is not None:
        q = q.filter(DeviceRecord.device_id == device_id)
    if record_type:
        q = q.filter(DeviceRecord.type == record_type)
    total = q.count()
    records = q.order_by(DeviceRecord.record_date.desc(), DeviceRecord.created_at.desc()).offset((page - 1) * size).limit(size).all()
    return DeviceRecordListOut(total=total, list=[DeviceRecordOut.model_validate(r) for r in records])


def get_device_records(db: Session, device_id: int, page: int = 1, size: int = 20) -> DeviceRecordListOut:
    return list_records(db, page, size, device_id=device_id)
