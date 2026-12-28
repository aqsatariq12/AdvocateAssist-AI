"""referral recipients

Revision ID: a480ae1839e7
Revises: 
Create Date: 2026-12-24 12:21:52.930560

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a480ae1839e7'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade():
    op.execute("""
        CREATE TABLE referral_recipients (
            referral_id BIGINT NOT NULL REFERENCES case_referrals(id) ON DELETE CASCADE,
            advocate_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            sent_at TIMESTAMPTZ NOT NULL DEFAULT now(),
            PRIMARY KEY (referral_id, advocate_id)
        )""")
    op.execute("""
        INSERT INTO referral_recipients (referral_id, advocate_id)
        SELECT id, assigned_advocate_id FROM case_referrals
        WHERE assigned_advocate_id IS NOT NULL""")

def downgrade():
    op.execute("DROP TABLE referral_recipients")
