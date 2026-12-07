"""create audit events

Revision ID: 2d9e7b4a1f63
Revises: 71ddac4a9f82
Create Date: 2026-12-07 12:10:00.000000

"""
import uuid
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "2d9e7b4a1f63"
down_revision: Union[str, Sequence[str], None] = "71ddac4a9f82"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "audit_events",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("payment_id", sa.Uuid(), nullable=True),
        sa.Column("event_type", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint(
            "event_type IN ("
            "'payment.requested', "
            "'approval.approved', "
            "'approval.rejected', "
            "'approval.expired', "
            "'payment.succeeded', "
            "'payment.failed'"
            ")",
            name="ck_audit_events_type",
        ),
        sa.ForeignKeyConstraint(
            ["payment_id"],
            ["payments.id"],
            ondelete="SET NULL",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_audit_events_user_created_at",
        "audit_events",
        ["user_id", "created_at"],
    )
    op.create_index(
        "ix_audit_events_payment_id",
        "audit_events",
        ["payment_id"],
    )

    connection = op.get_bind()
    existing_payments = connection.execute(
        sa.text("SELECT id, user_id, created_at FROM payments")
    ).mappings()
    audit_events = sa.table(
        "audit_events",
        sa.column("id", sa.Uuid()),
        sa.column("user_id", sa.Uuid()),
        sa.column("payment_id", sa.Uuid()),
        sa.column("event_type", sa.String(length=50)),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    op.bulk_insert(
        audit_events,
        [
            {
                "id": uuid.uuid4(),
                "user_id": payment["user_id"],
                "payment_id": payment["id"],
                "event_type": "payment.requested",
                "created_at": payment["created_at"],
            }
            for payment in existing_payments
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_audit_events_payment_id", table_name="audit_events")
    op.drop_index("ix_audit_events_user_created_at", table_name="audit_events")
    op.drop_table("audit_events")
