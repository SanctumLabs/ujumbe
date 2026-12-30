"""allow SMS without a sender

Revision ID: cbf76f4c2bde
Revises: 5c1e0d9a7b21
Create Date: 2026-10-05 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = "cbf76f4c2bde"
down_revision = "5c1e0d9a7b21"
branch_labels = None
depends_on = None


# PostgreSQL treats NULLs as distinct in sms_sender_recipient_message_constraint, so a
# senderless SMS needs its own unique index to keep rejecting duplicates.
SENDERLESS_INDEX = "sms_recipient_message_without_sender_key"


def upgrade() -> None:
    op.alter_column(
        "sms",
        "sender",
        existing_type=sa.String(),
        nullable=True,
    )
    op.create_index(
        SENDERLESS_INDEX,
        "sms",
        ["recipient", "message"],
        unique=True,
        postgresql_where=sa.text("sender IS NULL"),
    )


def downgrade() -> None:
    senderless = op.get_bind().execute(sa.text("SELECT count(*) FROM sms WHERE sender IS NULL")).scalar()
    if senderless:
        raise RuntimeError(
            f"Cannot make sms.sender NOT NULL again: {senderless} SMS records have no sender. "
            "Give them a sender or delete them, then downgrade."
        )
    op.drop_index(SENDERLESS_INDEX, table_name="sms")
    op.alter_column(
        "sms",
        "sender",
        existing_type=sa.String(),
        nullable=False,
    )
