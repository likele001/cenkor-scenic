"""add is_super_admin to sys_user

Revision ID: 0002
Revises: 0001
Create Date: 2026-12-09
"""
from alembic import op
import sqlalchemy as sa

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("sys_user", sa.Column("is_super_admin", sa.Boolean(), nullable=False, server_default="0"))


def downgrade():
    op.drop_column("sys_user", "is_super_admin")
