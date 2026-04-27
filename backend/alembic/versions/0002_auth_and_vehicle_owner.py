"""add auth and vehicle owner fields

Revision ID: 0002_auth_and_vehicle_owner
Revises: 0001_initial
Create Date: 2026-04-26
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0002_auth_and_vehicle_owner"
down_revision: Union[str, None] = "0001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("username", sa.String(length=60), nullable=False),
        sa.Column("email", sa.String(length=120), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)
    op.create_index(op.f("ix_users_id"), "users", ["id"], unique=False)
    op.create_index(op.f("ix_users_username"), "users", ["username"], unique=True)

    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.add_column(sa.Column("vehicle_name", sa.String(length=100), nullable=False, server_default="Unknown Vehicle"))
        batch_op.add_column(sa.Column("color", sa.String(length=50), nullable=False, server_default="Unknown"))
        batch_op.add_column(sa.Column("owner_id", sa.Integer(), nullable=True))
        batch_op.create_index("ix_vehicles_owner_id", ["owner_id"], unique=False)

    # Create a default owner for old rows then enforce non-null owner_id.
    op.execute(
        """
        INSERT INTO users (full_name, username, email, password_hash, created_at)
        VALUES ('Legacy User', 'legacy_user', 'legacy@example.com', 'legacy$hash', CURRENT_TIMESTAMP)
        """
    )
    op.execute(
        """
        UPDATE vehicles
        SET owner_id = (SELECT id FROM users WHERE username = 'legacy_user' LIMIT 1)
        WHERE owner_id IS NULL
        """
    )
    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.alter_column("owner_id", nullable=False)


def downgrade() -> None:
    with op.batch_alter_table("vehicles") as batch_op:
        batch_op.drop_index(op.f("ix_vehicles_owner_id"))
        batch_op.drop_column("owner_id")
        batch_op.drop_column("color")
        batch_op.drop_column("vehicle_name")

    op.drop_index(op.f("ix_users_username"), table_name="users")
    op.drop_index(op.f("ix_users_id"), table_name="users")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")
