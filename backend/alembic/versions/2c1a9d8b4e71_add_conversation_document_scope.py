"""Add per-conversation document selection.

Revision ID: 2c1a9d8b4e71
Revises: 75bd5e5af48c
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "2c1a9d8b4e71"
down_revision: Union[str, Sequence[str], None] = "75bd5e5af48c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "conversations",
        sa.Column("document_ids", sa.JSON(), nullable=False, server_default=sa.text("'[]'")),
    )
    op.alter_column("conversations", "document_ids", server_default=None)


def downgrade() -> None:
    op.drop_column("conversations", "document_ids")
