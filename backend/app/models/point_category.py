from sqlalchemy import BigInteger, Boolean, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class PointCategory(Base, TimestampMixin):
    __tablename__ = "point_category"

    name: Mapped[str] = mapped_column(String(128), nullable=False)
    icon: Mapped[str | None] = mapped_column(String(256), nullable=True)
    sort: Mapped[int] = mapped_column(BigInteger, default=0)
    is_builtin: Mapped[bool] = mapped_column(Boolean, default=False)
