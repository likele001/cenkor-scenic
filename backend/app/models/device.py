from datetime import date
from decimal import Decimal

from sqlalchemy import BigInteger, Date, ForeignKey, String, Text
from sqlalchemy.dialects.mysql import DECIMAL
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Device(Base, TimestampMixin):
    __tablename__ = "device"

    name: Mapped[str] = mapped_column(String(256), nullable=False)
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    model: Mapped[str | None] = mapped_column(String(128), nullable=True)
    location: Mapped[str | None] = mapped_column(String(512), nullable=True)
    install_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    inspect_due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    maintain_vendor: Mapped[str | None] = mapped_column(String(256), nullable=True)
    contact: Mapped[str | None] = mapped_column(String(64), nullable=True)
    owner_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="in_use")


class DevicePlan(Base, TimestampMixin):
    __tablename__ = "device_plan"

    device_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("device.id"), nullable=False)
    cycle_type: Mapped[str] = mapped_column(String(32), nullable=False)
    next_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    enabled: Mapped[bool] = mapped_column(default=True)


class DeviceRecord(Base, TimestampMixin):
    __tablename__ = "device_record"

    device_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("device.id"), nullable=False)
    plan_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("device_plan.id"), nullable=True)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    content: Mapped[str | None] = mapped_column(Text, nullable=True)
    executor: Mapped[str | None] = mapped_column(String(128), nullable=True)
    cost: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 2), nullable=True)
    record_date: Mapped[date | None] = mapped_column(Date, nullable=True)
