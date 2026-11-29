"""Add optional property association to buyer enquiries."""

from alembic import op
import sqlalchemy as sa

revision = "d91e6a7b3c42"
down_revision = 'f4b8c2d91a70'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("buyer_enquiries") as batch:
        batch.add_column(
            sa.Column("property_listing_id", sa.Integer(), nullable=True)
        )
        batch.create_foreign_key(
            "fk_buyer_enquiries_property_listing",
            "property_listings",
            ["property_listing_id"],
            ["id"],
            ondelete="SET NULL",
        )
    op.create_index(
        "ix_buyer_enquiries_property_listing_id",
        "buyer_enquiries",
        ["property_listing_id"],
        unique=False,
    )


def downgrade():
    op.drop_index(
        "ix_buyer_enquiries_property_listing_id",
        table_name="buyer_enquiries",
    )
    with op.batch_alter_table("buyer_enquiries") as batch:
        batch.drop_constraint(
            "fk_buyer_enquiries_property_listing",
            type_="foreignkey",
        )
        batch.drop_column("property_listing_id")
