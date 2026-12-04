from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "dcb2d04744a5"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Cria o schema legado caso as tabelas ainda não existam."""
    connection = op.get_bind()

    connection.execute(
        sa.text("""
            CREATE TABLE IF NOT EXISTS users (
                id VARCHAR(36) PRIMARY KEY,
                name VARCHAR NOT NULL,
                email VARCHAR NOT NULL,
                CONSTRAINT uq_users_email UNIQUE (email),
                password_hash VARCHAR NOT NULL,
                created_at TIMESTAMP NOT NULL
            )
            """)
    )

    connection.execute(
        sa.text("""
            CREATE TABLE IF NOT EXISTS access_logs (
                id VARCHAR(36) PRIMARY KEY,
                user_id VARCHAR(36) NOT NULL,
                login_at TIMESTAMP NOT NULL,
                logout_at TIMESTAMP
            )
            """)
    )

    connection.execute(
        sa.text("""
            CREATE INDEX IF NOT EXISTS ix_users_email
            ON users(email)
            """)
    )


def downgrade() -> None:
    """Remove o schema legado."""
    connection = op.get_bind()

    connection.execute(sa.text("DROP TABLE IF EXISTS access_logs"))

    connection.execute(sa.text("DROP TABLE IF EXISTS users"))
