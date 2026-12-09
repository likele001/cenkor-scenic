from sqlalchemy import BigInteger, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class Hazard(Base, TimestampMixin):
    __tablename__ = "hazard"

    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    point_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("point.id"), nullable=False)
    inspection_id: Mapped[int | None] = mapped_column(BigInteger, ForeignKey("inspection.id"), nullable=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    risk_level: Mapped[str] = mapped_column(String(32), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    reporter_id: Mapped[int] = mapped_column(BigInteger, nullable=False)
