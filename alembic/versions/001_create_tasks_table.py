"""Create tasks table

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute('CREATE SCHEMA IF NOT EXISTS manager') 
    op.create_table('tasks', 
                    sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
                    sa.Column('title', sa.String(length=255), nullable=False),
                    sa.Column('description', sa.Text(), nullable=True),
                    sa.Column('status', sa.String(20), nullable=False),
                    sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
                    sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
                    sa.PrimaryKeyConstraint('id'),
                    schema='manager')
    op.create_index('ix_manager_tasks_title', 'tasks', ['title'], unique=False, schema='manager')
    op.create_index('ix_manager_tasks_status', 'tasks', ['status'], unique=False, schema='manager')


def downgrade() -> None:
    op.drop_index('ix_manager_tasks_status', table_name='tasks', schema='manager')
    op.drop_index('ix_manager_tasks_title', table_name='tasks', schema='manager')
    op.drop_table('tasks', schema='manager')
    op.execute('DROP TYPE IF EXISTS taskstatus')
