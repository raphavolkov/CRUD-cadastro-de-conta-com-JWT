from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "814b28e6e84f"
down_revision: str | Sequence[str] | None = "6c82caf2057c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _access_logs_table(expires_at_nullable: bool) -> sa.Table:
    metadata = sa.MetaData()

    table = sa.Table(
        "access_logs",
        metadata,
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("login_at", sa.DateTime(), nullable=False),
        sa.Column("logout_at", sa.DateTime(), nullable=True),
        sa.Column("session_id", sa.String(36), nullable=True),
        sa.Column(
            "expires_at",
            sa.DateTime(),
            nullable=expires_at_nullable,
        ),
    )

    sa.Index(
        "ux_access_logs_session_id",
        table.c.session_id,
        unique=True,
    )

    sa.Index(
        "ux_access_logs_one_active_session_per_user",
        table.c.user_id,
        unique=True,
        sqlite_where=sa.text("logout_at IS NULL"),
        postgresql_where=sa.text("logout_at IS NULL"),
    )

    return table


def upgrade() -> None:
    with op.batch_alter_table(
        "access_logs",
        copy_from=_access_logs_table(expires_at_nullable=True),
    ) as batch_op:
        batch_op.alter_column(
            "expires_at",
            existing_type=sa.DateTime(),
            nullable=False,
        )


def downgrade() -> None:
    with op.batch_alter_table(
        "access_logs",
        copy_from=_access_logs_table(expires_at_nullable=False),
    ) as batch_op:
        batch_op.alter_column(
            "expires_at",
            existing_type=sa.DateTime(),
            nullable=True,
        )