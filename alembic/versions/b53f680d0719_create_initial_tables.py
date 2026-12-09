"""create initial tables

Revision ID: b53f680d0719
Revises:
Create Date: 2025-09-16 15:00:26.503970
"""

from alembic import op
from models import Base


revision = "b53f680d0719"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    Base.metadata.create_all(bind=op.get_bind())


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
