from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.mysql import DECIMAL
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Inspection(Base, TimestampMixin):
    __tablename__ = "inspection"

    point_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("point.id"), nullable=False)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    result: Mapped[str] = mapped_column(String(32), nullable=False)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)
    lng: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 7), nullable=True)
    lat: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 7), nullable=True)
    gps_valid: Mapped[bool] = mapped_column(Boolean, default=True)


class InspectionPhoto(Base, TimestampMixin):
    __tablename__ = "inspection_photo"

    inspection_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("inspection.id"), nullable=False)
    file_id: Mapped[str] = mapped_column(String(64), nullable=False)
    sort: Mapped[int] = mapped_column(BigInteger, default=0)
