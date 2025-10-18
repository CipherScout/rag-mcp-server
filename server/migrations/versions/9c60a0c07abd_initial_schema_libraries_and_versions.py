"""initial schema libraries and versions

Revision ID: 9c60a0c07abd
Revises: 
Create Date: 2025-10-17 04:01:41.139868

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '9c60a0c07abd'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, None] = None


def upgrade() -> None:
    # Create libraries table
    op.create_table(
        'libraries',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('name', sa.Text(), nullable=False, unique=True),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id', name='pk_libraries'),
        sa.UniqueConstraint('name', name='uq_libraries_name')
    )

    # Create library_versions table with enum (enum is created automatically)
    op.create_table(
        'library_versions',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True, server_default=sa.text('gen_random_uuid()')),
        sa.Column('library_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('version', sa.Text(), nullable=False),
        sa.Column('status', postgresql.ENUM('queued', 'indexing', 'ready', 'faulted', name='library_version_status', create_type=True), nullable=False, server_default='queued'),
        sa.Column('url', sa.Text(), nullable=False),
        sa.Column('crawl_depth', sa.Integer(), nullable=False, server_default='3'),
        sa.Column('document_count', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.TIMESTAMP(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id', name='pk_library_versions'),
        sa.ForeignKeyConstraint(['library_id'], ['libraries.id'], name='fk_library_versions_library_id', ondelete='CASCADE'),
        sa.UniqueConstraint('library_id', 'version', name='uq_library_version')
    )

    # Create index on status for queries
    op.create_index('ix_library_versions_status', 'library_versions', ['status'])


def downgrade() -> None:
    # Drop library_versions table first (due to foreign key)
    op.drop_index('ix_library_versions_status', table_name='library_versions')
    op.drop_table('library_versions')

    # Drop libraries table
    op.drop_table('libraries')

    # Drop enum type
    postgresql.ENUM(name='library_version_status').drop(op.get_bind(), checkfirst=True)
