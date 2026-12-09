from datetime import datetime
from decimal import Decimal

from sqlalchemy import BigInteger, DateTime, ForeignKey, String, Text
from sqlalchemy.dialects.mysql import DECIMAL
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class WorkOrder(Base, TimestampMixin):
    __tablename__ = "work_order"

    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    hazard_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("hazard.id"), nullable=False)
    point_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("point.id"), nullable=False)
    status: Mapped[str] = mapped_column(String(32), default="pending")
    assignee_ids: Mapped[str | None] = mapped_column(Text, nullable=True)
    deadline: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    closed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    overdue_flag: Mapped[bool] = mapped_column(default=False)


class WorkOrderLog(Base, TimestampMixin):
    __tablename__ = "work_order_log"

    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("work_order.id"), nullable=False)
    from_status: Mapped[str | None] = mapped_column(String(32), nullable=True)
    to_status: Mapped[str] = mapped_column(String(32), nullable=False)
    operator_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)


class WorkOrderRepair(Base, TimestampMixin):
    __tablename__ = "work_order_repair"

    order_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("work_order.id"), nullable=False)
    solution: Mapped[str | None] = mapped_column(Text, nullable=True)
    materials: Mapped[str | None] = mapped_column(Text, nullable=True)
    cost: Mapped[Decimal | None] = mapped_column(DECIMAL(10, 2), nullable=True)
    remark: Mapped[str | None] = mapped_column(Text, nullable=True)
    finish_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
