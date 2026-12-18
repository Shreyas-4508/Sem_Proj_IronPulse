from alembic import op
import sqlalchemy as sa

revision = "0005_browser_sessions"
down_revision = "0004_workout_plan_items"


def upgrade():
    op.create_table("browser_sessions",
        sa.Column("digest", sa.String(64), primary_key=True),
        sa.Column("user_id", sa.Integer, nullable=False),
        sa.Column("expires", sa.Integer, nullable=False),
        sa.Column("pending", sa.Boolean, nullable=False))
    op.create_index("ix_browser_sessions_user_id", "browser_sessions", ["user_id"])


def downgrade():
    op.drop_table("browser_sessions")
