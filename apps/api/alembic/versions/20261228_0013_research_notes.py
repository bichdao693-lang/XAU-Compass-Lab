from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "20261228_0013"
down_revision = "20260501_0012"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "research_notes",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            nullable=False,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("title", sa.String(length=200), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("NOW()")),
        sa.ForeignKeyConstraint(
            ["created_by"],
            ["users.id"],
            name="fk_research_notes_created_by_users",
        ),
        sa.PrimaryKeyConstraint("id", name="pk_research_notes"),
    )
    op.create_index("ix_research_notes_created_at_desc", "research_notes", [sa.text("created_at DESC")])
    op.create_index("ix_research_notes_created_by", "research_notes", ["created_by"])


def downgrade() -> None:
    op.drop_index("ix_research_notes_created_by", table_name="research_notes")
    op.drop_index("ix_research_notes_created_at_desc", table_name="research_notes")
    op.drop_table("research_notes")
