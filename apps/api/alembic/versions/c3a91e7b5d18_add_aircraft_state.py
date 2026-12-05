"""add aircraft state

Revision ID: c3a91e7b5d18
Revises: a1d6e0c83b27
Create Date: 2026-12-05 14:50:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "c3a91e7b5d18"
down_revision: Union[str, None] = "a1d6e0c83b27"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "aircraft_state",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("aircraft_id", sa.Integer(), nullable=False),
        sa.Column("position_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("velocity_updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("callsign", sa.String(length=8), nullable=True),
        sa.Column("altitude", sa.Float(), nullable=True),
        sa.Column("ground_speed", sa.Float(), nullable=True),
        sa.Column("track", sa.Float(), nullable=True),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("vertical_rate", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(
            ["aircraft_id"],
            ["aircraft.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        op.f("ix_aircraft_state_aircraft_id"),
        "aircraft_state",
        ["aircraft_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_aircraft_state_aircraft_id"), table_name="aircraft_state")
    op.drop_table("aircraft_state")
