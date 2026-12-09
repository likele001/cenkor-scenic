from sqlalchemy import BigInteger, String
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class FileObject(Base, TimestampMixin):
    __tablename__ = "file_object"

    biz_type: Mapped[str | None] = mapped_column(String(64), nullable=True)
    biz_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    storage: Mapped[str] = mapped_column(String(32), default="local")
    path: Mapped[str] = mapped_column(String(512), nullable=False)
    url: Mapped[str | None] = mapped_column(String(1024), nullable=True)
    size: Mapped[int | None] = mapped_column(BIGINT, nullable=True)
    mime: Mapped[str | None] = mapped_column(String(128), nullable=True)
    sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
