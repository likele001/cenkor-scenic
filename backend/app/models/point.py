from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy.dialects.mysql import DECIMAL
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Point(Base, TimestampMixin):
    __tablename__ = "point"

    category_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("point_category.id"), nullable=False)
    org_unit_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("org_unit.id"), nullable=True)
    name: Mapped[str] = mapped_column(String(256), nullable=False)
    address: Mapped[str | None] = mapped_column(String(512), nullable=True)
    lng: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 7), nullable=True)
    lat: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 7), nullable=True)
    cycle_type: Mapped[str] = mapped_column(String(32), default="daily")
    cycle_value: Mapped[str | None] = mapped_column(String(64), nullable=True)
    risk_level: Mapped[str] = mapped_column(String(32), default="general")
    owner_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    qr_token: Mapped[str] = mapped_column(String(128), unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="active")
