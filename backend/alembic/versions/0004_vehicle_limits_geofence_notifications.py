"""add vehicle limits geofence and user notification settings

Revision ID: 0004_vehicle_limits_geofence_notifications
Revises: 0003_user_city_country
Create Date: 2026-04-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0004_vehicle_limits_geofence_notifications"
down_revision: Union[str, None] = "0003_user_city_country"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("notify_email", sa.Boolean(), nullable=False, server_default=sa.true()))
        batch_op.add_column(sa.Column("notify_sms", sa.Boolean(), nullable=False, server_default=sa.false()))
        batch_op.add_column(sa.Column("notify_push", sa.Boolean(), nullable=False, server_default=sa.true()))

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.add_column(sa.Column("speed_limit_kmh", sa.Float(), nullable=False, server_default="150"))
        batch_op.add_column(sa.Column("geofence_center_lat", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("geofence_center_lon", sa.Float(), nullable=True))
        batch_op.add_column(sa.Column("geofence_radius_km", sa.Float(), nullable=True))


def downgrade() -> None:
    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.drop_column("geofence_radius_km")
        batch_op.drop_column("geofence_center_lon")
        batch_op.drop_column("geofence_center_lat")
        batch_op.drop_column("speed_limit_kmh")

    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("notify_push")
        batch_op.drop_column("notify_sms")
        batch_op.drop_column("notify_email")
