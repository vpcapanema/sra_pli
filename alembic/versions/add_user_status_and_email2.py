"""add user status and email2

Revision ID: add_user_status_and_email2
Revises: add_status_to_blocos
Create Date: 2026-05-16 19:00:00.000000

"""

# pylint: disable=no-member
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "add_user_status_and_email2"
down_revision: Union[str, None] = "add_status_to_blocos"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Adicionar coluna status com valor padrão 'aprovado' para usuários existentes
    # Verifica se a coluna já existe antes de adicionar
    conn = op.get_bind()
    inspector = sa.inspect(conn)
    columns = [col["name"] for col in inspector.get_columns("users")]
    if "status" not in columns:
        op.add_column("users", sa.Column("status", sa.String(length=32), nullable=False, server_default="aprovado"))

    # Verificar e remover unique constraint antigo do email (se existir)
    try:
        conn.execute(sa.text("ALTER TABLE users DROP CONSTRAINT IF EXISTS users_email_key"))
    except Exception:
        pass

    # Adicionar unique constraint composta (email, role) se não existir
    try:
        conn.execute(sa.text("ALTER TABLE users ADD CONSTRAINT uq_user_email_role UNIQUE (email, role)"))
    except Exception:
        pass


def downgrade() -> None:
    # Remover unique constraint composta
    op.drop_constraint("uq_user_email_role", "users", type_="unique")

    # Recriar unique constraint antigo do email
    op.create_unique_constraint("users_email_key", "users", ["email"])

    # Remover coluna status
    op.drop_column("users", "status")
