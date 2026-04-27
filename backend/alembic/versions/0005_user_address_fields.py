"""add user address fields

Revision ID: 0005_user_address_fields
Revises: 0004_vehicle_limits_geofence_notifications
Create Date: 2026-04-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0005_user_address_fields"
down_revision: Union[str, None] = "0004_vehicle_limits_geofence_notifications"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("house_no", sa.String(length=60), nullable=False, server_default="N/A"))
        batch_op.add_column(sa.Column("block", sa.String(length=60), nullable=False, server_default="N/A"))
        batch_op.add_column(sa.Column("area", sa.String(length=120), nullable=False, server_default="N/A"))


def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("area")
        batch_op.drop_column("block")
        batch_op.drop_column("house_no")
