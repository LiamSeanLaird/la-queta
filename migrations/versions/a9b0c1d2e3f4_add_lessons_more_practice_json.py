"""add lessons.more_practice_json

Optional extra questions a learner can do after a lesson's test. `seed` fills
it from content/lessons; until then every lesson has none.

Revision ID: a9b0c1d2e3f4
Revises: f8a9b0c1d2e3
Create Date: 2026-12-17 14:00:00.000000

"""

from alembic import op
import sqlalchemy as sa


revision = "a9b0c1d2e3f4"
down_revision = "f8a9b0c1d2e3"
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table("lessons", schema=None) as batch_op:
        batch_op.add_column(
            sa.Column(
                "more_practice_json", sa.JSON(), nullable=False, server_default="[]"
            )
        )


def downgrade():
    with op.batch_alter_table("lessons", schema=None) as batch_op:
        batch_op.drop_column("more_practice_json")
