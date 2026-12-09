from sqlalchemy import BigInteger, Table, Column
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin

sys_user_role = Table(
    "sys_user_role",
    Base.metadata,
    Column("user_id", BigInteger, primary_key=True),
    Column("role_id", BigInteger, primary_key=True),
)

sys_role_permission = Table(
    "sys_role_permission",
    Base.metadata,
    Column("role_id", BigInteger, primary_key=True),
    Column("permission_id", BigInteger, primary_key=True),
)
