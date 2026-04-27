"""add city and country to users

Revision ID: 0003_user_city_country
Revises: 0002_auth_and_vehicle_owner
Create Date: 2026-04-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0003_user_city_country"
down_revision: Union[str, None] = "0002_auth_and_vehicle_owner"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.add_column(sa.Column("city", sa.String(length=100), nullable=False, server_default="Lahore"))
        batch_op.add_column(sa.Column("country", sa.String(length=100), nullable=False, server_default="Pakistan"))


def downgrade() -> None:
    with op.batch_alter_table("users") as batch_op:
        batch_op.drop_column("country")
        batch_op.drop_column("city")
