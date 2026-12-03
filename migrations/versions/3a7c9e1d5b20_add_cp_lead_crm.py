"""Add CP lead ownership history and CRM lifecycle.

Revision ID: 3a7c9e1d5b20
Revises: c7a41e9b2d60
"""
from alembic import op
import sqlalchemy as sa


revision = "3a7c9e1d5b20"
down_revision = "c7a41e9b2d60"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "cp_leads",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.Integer(),
            sa.ForeignKey("buyer_enquiries.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("stage", sa.String(length=30), nullable=False, server_default="new"),
        sa.Column("follow_up_at", sa.DateTime(), nullable=True),
        sa.Column("lost_reason", sa.String(length=1000), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint(
            "stage IN ('new', 'contacted', 'qualified', 'site_visit', 'negotiation', 'converted', 'lost')",
            name="ck_cp_lead_stage",
        ),
        sa.UniqueConstraint("enquiry_id", name="uq_cp_lead_enquiry"),
    )
    op.create_index(
        "ix_cp_lead_stage_follow_up", "cp_leads", ["stage", "follow_up_at"]
    )

    op.create_table(
        "cp_lead_assignments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.Integer(),
            sa.ForeignKey("buyer_enquiries.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "channel_partner_account_id",
            sa.Integer(),
            sa.ForeignKey("user_accounts.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "assigned_by_account_id",
            sa.Integer(),
            sa.ForeignKey("user_accounts.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("assigned_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.Column(
            "ended_by_account_id",
            sa.Integer(),
            sa.ForeignKey("user_accounts.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "active_enquiry_id",
            sa.Integer(),
            sa.Computed(
                "CASE WHEN ended_at IS NULL THEN enquiry_id ELSE NULL END",
                persisted=True,
            ),
            nullable=True,
        ),
    )
    op.create_index(
        "uq_cp_lead_assignment_active_enquiry",
        "cp_lead_assignments",
        ["active_enquiry_id"],
        unique=True,
    )
    op.create_index(
        "ix_cp_lead_assignment_enquiry", "cp_lead_assignments", ["enquiry_id"]
    )
    op.create_index(
        "ix_cp_lead_assignment_partner_active",
        "cp_lead_assignments",
        ["channel_partner_account_id", "ended_at"],
    )

    op.create_table(
        "cp_lead_activities",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "enquiry_id",
            sa.Integer(),
            sa.ForeignKey("buyer_enquiries.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "assignment_id",
            sa.Integer(),
            sa.ForeignKey("cp_lead_assignments.id", ondelete="RESTRICT"),
            nullable=True,
        ),
        sa.Column(
            "actor_account_id",
            sa.Integer(),
            sa.ForeignKey("user_accounts.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column("event_type", sa.String(length=40), nullable=False),
        sa.Column("previous_stage", sa.String(length=30), nullable=True),
        sa.Column("new_stage", sa.String(length=30), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.Column("follow_up_at", sa.DateTime(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now()),
    )
    op.create_index(
        "ix_cp_lead_activity_enquiry_created",
        "cp_lead_activities",
        ["enquiry_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_cp_lead_activity_enquiry_created", table_name="cp_lead_activities")
    op.drop_table("cp_lead_activities")
    op.drop_index("ix_cp_lead_assignment_partner_active", table_name="cp_lead_assignments")
    op.drop_index("ix_cp_lead_assignment_enquiry", table_name="cp_lead_assignments")
    op.drop_index("uq_cp_lead_assignment_active_enquiry", table_name="cp_lead_assignments")
    op.drop_table("cp_lead_assignments")
    op.drop_index("ix_cp_lead_stage_follow_up", table_name="cp_leads")
    op.drop_table("cp_leads")
