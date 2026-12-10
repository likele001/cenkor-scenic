import json
import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.config import SysConfig
from app.models.ext_entity_meta import ExtLicense
from app.schemas.system_setting import (
    ExtensionOut, InspectionRuleOut, InspectionRuleUpdate,
    ScenicInfoOut, ScenicInfoUpdate, StorageConfigOut, StorageConfigUpdate,
    SystemVersionOut,
)

logger = logging.getLogger(__name__)


def _get_config(db: Session, group: str, key: str, default=None):
    row = db.query(SysConfig).filter(SysConfig.group == group, SysConfig.key == key).first()
    if row and row.value_json is not None:
        return row.value_json
    return default


def _set_config(db: Session, group: str, key: str, value, description: str = None):
    row = db.query(SysConfig).filter(SysConfig.group == group, SysConfig.key == key).first()
    if row:
        row.value_json = value
        if description:
            row.description = description
    else:
        row = SysConfig(group=group, key=key, value_json=value, description=description)
        db.add(row)
    db.commit()


# --- Scenic Info ---

def get_scenic_info(db: Session) -> ScenicInfoOut:
    return ScenicInfoOut(
        scenic_name=_get_config(db, "scenic", "name", settings.APP_NAME),
        address=_get_config(db, "scenic", "address", ""),
        leader=_get_config(db, "scenic", "leader", ""),
        phone=_get_config(db, "scenic", "phone", ""),
        logo_file_id=_get_config(db, "scenic", "logo_file_id", None),
    )


def update_scenic_info(db: Session, data: ScenicInfoUpdate) -> ScenicInfoOut:
    if data.scenic_name is not None:
        _set_config(db, "scenic", "name", data.scenic_name, "景区名称")
    if data.address is not None:
        _set_config(db, "scenic", "address", data.address, "景区地址")
    if data.leader is not None:
        _set_config(db, "scenic", "leader", data.leader, "负责人")
    if data.phone is not None:
        _set_config(db, "scenic", "phone", data.phone, "联系电话")
    if data.logo_file_id is not None:
        _set_config(db, "scenic", "logo_file_id", data.logo_file_id, "Logo文件ID")
    return get_scenic_info(db)


# --- Inspection Rules ---

def get_inspection_rules(db: Session) -> InspectionRuleOut:
    return InspectionRuleOut(
        gps_enabled=_get_config(db, "inspection_rule", "gps_enabled", True),
        gps_radius_meters=_get_config(db, "inspection_rule", "gps_radius_meters", 50),
        photo_required=_get_config(db, "inspection_rule", "photo_required", True),
        inspection_cycle_days=_get_config(db, "inspection_rule", "inspection_cycle_days", 7),
        work_order_deadline_hours=_get_config(db, "inspection_rule", "work_order_deadline_hours", 24),
        device_expiring_alert_days=_get_config(db, "inspection_rule", "device_expiring_alert_days", 15),
    )


def update_inspection_rules(db: Session, data: InspectionRuleUpdate) -> InspectionRuleOut:
    if data.gps_enabled is not None:
        _set_config(db, "inspection_rule", "gps_enabled", data.gps_enabled, "GPS校验开关")
    if data.gps_radius_meters is not None:
        _set_config(db, "inspection_rule", "gps_radius_meters", data.gps_radius_meters, "GPS半径(米)")
    if data.photo_required is not None:
        _set_config(db, "inspection_rule", "photo_required", data.photo_required, "照片必传")
    if data.inspection_cycle_days is not None:
        _set_config(db, "inspection_rule", "inspection_cycle_days", data.inspection_cycle_days, "巡检周期(天)")
    if data.work_order_deadline_hours is not None:
        _set_config(db, "inspection_rule", "work_order_deadline_hours", data.work_order_deadline_hours, "工单时限(小时)")
    if data.device_expiring_alert_days is not None:
        _set_config(db, "inspection_rule", "device_expiring_alert_days", data.device_expiring_alert_days, "设备到期预警(天)")
    return get_inspection_rules(db)


# --- Storage Config ---

def get_storage_config(db: Session) -> StorageConfigOut:
    return StorageConfigOut(
        storage_type=_get_config(db, "storage", "type", settings.STORAGE_TYPE),
        s3_endpoint=_get_config(db, "storage", "s3_endpoint", settings.STORAGE_S3_ENDPOINT),
        s3_bucket=_get_config(db, "storage", "s3_bucket", settings.STORAGE_S3_BUCKET),
        backup_enabled=_get_config(db, "storage", "backup_enabled", True),
        backup_keep_days=_get_config(db, "storage", "backup_keep_days", 30),
    )


def update_storage_config(db: Session, data: StorageConfigUpdate) -> StorageConfigOut:
    if data.storage_type is not None:
        _set_config(db, "storage", "type", data.storage_type, "存储类型")
    if data.s3_endpoint is not None:
        _set_config(db, "storage", "s3_endpoint", data.s3_endpoint, "S3 Endpoint")
    if data.s3_bucket is not None:
        _set_config(db, "storage", "s3_bucket", data.s3_bucket, "S3 Bucket")
    if data.backup_enabled is not None:
        _set_config(db, "storage", "backup_enabled", data.backup_enabled, "备份开关")
    if data.backup_keep_days is not None:
        _set_config(db, "storage", "backup_keep_days", data.backup_keep_days, "备份保留天数")
    return get_storage_config(db)


# --- Extensions ---

def list_extensions(db: Session) -> list[ExtensionOut]:
    licenses = db.query(ExtLicense).all()
    result = []
    for lic in licenses:
        result.append(ExtensionOut(
            ext_id=lic.ext_id,
            customer=lic.customer,
            expire_at=lic.expire_at,
            status=lic.status,
            enabled=lic.status == "active",
        ))
    return result


def toggle_extension(db: Session, ext_id: str, enabled: bool) -> ExtensionOut:
    lic = db.query(ExtLicense).filter(ExtLicense.ext_id == ext_id).first()
    if not lic:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Extension not found")
    lic.status = "active" if enabled else "disabled"
    db.commit()
    db.refresh(lic)
    return ExtensionOut(
        ext_id=lic.ext_id, customer=lic.customer,
        expire_at=lic.expire_at, status=lic.status, enabled=enabled,
    )


# --- Version Info ---

def get_version_info(db: Session) -> SystemVersionOut:
    db_version = "1"
    from sqlalchemy import text
    try:
        result = db.execute(text("SELECT VERSION() as v")).first()
        if result:
            db_version = str(result[0])
    except Exception:
        pass

    return SystemVersionOut(
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        db_version=db_version,
        upgrade_available=False,
        upgrade_message="当前为最新版本",
    )
