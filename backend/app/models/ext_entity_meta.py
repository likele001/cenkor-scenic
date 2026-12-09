from datetime import datetime

from sqlalchemy import BigInteger, DateTime, String
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin


class ExtEntityMeta(Base, TimestampMixin):
    __tablename__ = "ext_entity_meta"

    entity_type: Mapped[str] = mapped_column(String(64), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(64), nullable=False)
    ext_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class ExtLicense(Base, TimestampMixin):
    __tablename__ = "ext_license"

    ext_id: Mapped[str] = mapped_column(String(64), nullable=False)
    customer: Mapped[str | None] = mapped_column(String(256), nullable=True)
    expire_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    fingerprint: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="active")
