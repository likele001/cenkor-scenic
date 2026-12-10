from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ScenicInfoOut(BaseModel):
    scenic_name: str = ""
    address: str = ""
    leader: str = ""
    phone: str = ""
    logo_file_id: Optional[str] = None

    class Config:
        from_attributes = True


class ScenicInfoUpdate(BaseModel):
    scenic_name: Optional[str] = None
    address: Optional[str] = None
    leader: Optional[str] = None
    phone: Optional[str] = None
    logo_file_id: Optional[str] = None


class InspectionRuleOut(BaseModel):
    gps_enabled: bool = True
    gps_radius_meters: int = 50
    photo_required: bool = True
    inspection_cycle_days: int = 7
    work_order_deadline_hours: int = 24
    device_expiring_alert_days: int = 15

    class Config:
        from_attributes = True


class InspectionRuleUpdate(BaseModel):
    gps_enabled: Optional[bool] = None
    gps_radius_meters: Optional[int] = None
    photo_required: Optional[bool] = None
    inspection_cycle_days: Optional[int] = None
    work_order_deadline_hours: Optional[int] = None
    device_expiring_alert_days: Optional[int] = None


class StorageConfigOut(BaseModel):
    storage_type: str = "local"
    s3_endpoint: Optional[str] = None
    s3_bucket: Optional[str] = None
    backup_enabled: bool = True
    backup_keep_days: int = 30

    class Config:
        from_attributes = True


class StorageConfigUpdate(BaseModel):
    storage_type: Optional[str] = None
    s3_endpoint: Optional[str] = None
    s3_bucket: Optional[str] = None
    backup_enabled: Optional[bool] = None
    backup_keep_days: Optional[int] = None


class ExtensionOut(BaseModel):
    ext_id: str
    customer: Optional[str] = None
    expire_at: Optional[datetime] = None
    status: str
    enabled: bool = True

    class Config:
        from_attributes = True


class SystemVersionOut(BaseModel):
    app_name: str
    version: str
    db_version: str
    upgrade_available: bool = False
    upgrade_message: str = ""
