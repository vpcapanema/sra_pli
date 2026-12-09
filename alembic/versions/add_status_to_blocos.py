"""add status to blocos

Revision ID: add_status_to_blocos
Revises: alterar_alertas_para_posicoes
Create Date: 2026-05-14 17:40:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'add_status_to_blocos'
down_revision: Union[str, None] = 'alterar_alertas_para_posicoes'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('blocos', sa.Column('status', sa.String(length=32), nullable=False, server_default='pendente'))


def downgrade() -> None:
    op.drop_column('blocos', 'status')
