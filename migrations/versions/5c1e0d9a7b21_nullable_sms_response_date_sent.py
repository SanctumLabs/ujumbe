"""allow null sms_responses.date_sent

A provider returns a newly created (queued) message before it has been sent, so the send time is not known when the
response is first recorded.

Revision ID: 5c1e0d9a7b21
Revises: 0ad6b839a7f9
Create Date: 2026-12-24 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "5c1e0d9a7b21"
down_revision = "0ad6b839a7f9"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        "sms_responses",
        "date_sent",
        existing_type=sa.DateTime(timezone=True),
        nullable=True,
    )


def downgrade() -> None:
    # rows recorded before the provider sent the message have no send time; fall back to their creation time so the
    # NOT NULL constraint can be restored
    op.execute("UPDATE sms_responses SET date_sent = date_created WHERE date_sent IS NULL")
    op.alter_column(
        "sms_responses",
        "date_sent",
        existing_type=sa.DateTime(timezone=True),
        nullable=False,
    )
