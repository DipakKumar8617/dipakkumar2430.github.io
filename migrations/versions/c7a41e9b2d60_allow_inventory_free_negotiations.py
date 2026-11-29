"""Allow negotiations without assigned inventory."""

from alembic import op
import sqlalchemy as sa

revision = "c7a41e9b2d60"
down_revision = "9daf24db7b02"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        "real_estate_transactions",
        "inventory_item_id",
        existing_type=sa.Integer(),
        existing_nullable=False,
        nullable=True,
    )


def downgrade():
    op.alter_column(
        "real_estate_transactions",
        "inventory_item_id",
        existing_type=sa.Integer(),
        existing_nullable=True,
        nullable=False,
    )
