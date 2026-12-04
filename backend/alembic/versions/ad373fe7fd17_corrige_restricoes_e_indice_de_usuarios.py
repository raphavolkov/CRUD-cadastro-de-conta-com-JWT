"""Corrige as restricoes e indice de usuarios."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "ad373fe7fd17"
down_revision: str | Sequence[str] | None = "814b28e6e84f"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def _users_table(id_nullable: bool) -> sa.Table:
    metadata = sa.MetaData()

    return sa.Table(
        "users",
        metadata,
        sa.Column("id", sa.String(36), primary_key=True, nullable=id_nullable),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("password_hash", sa.String(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("email", name="uq_users_email"),
    )


def _access_logs_table() -> sa.Table:
    metadata = sa.MetaData()

    return sa.Table(
        "access_logs",
        metadata,
        sa.Column("id", sa.String(36), primary_key=True, nullable=False),
        sa.Column("user_id", sa.String(36), nullable=False),
        sa.Column("login_at", sa.DateTime(), nullable=False),
        sa.Column("logout_at", sa.DateTime(), nullable=True),
        sa.Column("session_id", sa.String(36), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
    )


def upgrade() -> None:
    op.drop_index("ix_users_email", table_name="users")
    op.drop_index("ux_access_logs_session_id", table_name="access_logs")
    op.drop_index(
        "ux_access_logs_one_active_session_per_user",
        table_name="access_logs",
    )

    with op.batch_alter_table(
        "users",
        naming_convention={"uq": "uq_%(table_name)s_%(column_0_name)s"},
        copy_from=_users_table(id_nullable=True),
    ) as batch_op:
        batch_op.alter_column(
            "id",
            existing_type=sa.String(36),
            nullable=False,
        )
        batch_op.drop_constraint("uq_users_email", type_="unique")
        batch_op.create_unique_constraint("uq_users_email", ["email"])

    with op.batch_alter_table(
        "access_logs",
        copy_from=_access_logs_table(),
    ) as batch_op:
        batch_op.alter_column(
            "id",
            existing_type=sa.String(36),
            nullable=False,
        )

    op.create_index(
        "ux_access_logs_session_id",
        "access_logs",
        ["session_id"],
        unique=True,
    )
    op.create_index(
        "ux_access_logs_one_active_session_per_user",
        "access_logs",
        ["user_id"],
        unique=True,
        sqlite_where=sa.text("logout_at IS NULL"),
        postgresql_where=sa.text("logout_at IS NULL"),
    )


def downgrade() -> None:
    op.drop_index(
        "ux_access_logs_one_active_session_per_user",
        table_name="access_logs",
    )
    op.drop_index("ux_access_logs_session_id", table_name="access_logs")

    with op.batch_alter_table(
        "access_logs",
        copy_from=_access_logs_table(),
    ) as batch_op:
        batch_op.alter_column(
            "id",
            existing_type=sa.String(36),
            nullable=True,
        )

    with op.batch_alter_table(
        "users",
        copy_from=_users_table(id_nullable=False),
    ) as batch_op:
        batch_op.alter_column(
            "id",
            existing_type=sa.String(36),
            nullable=True,
        )

    op.create_index(
        "ix_users_email",
        "users",
        ["email"],
        unique=False,
    )
    op.create_index(
        "ux_access_logs_session_id",
        "access_logs",
        ["session_id"],
        unique=True,
    )
    op.create_index(
        "ux_access_logs_one_active_session_per_user",
        "access_logs",
        ["user_id"],
        unique=True,
        sqlite_where=sa.text("logout_at IS NULL"),
        postgresql_where=sa.text("logout_at IS NULL"),
    )