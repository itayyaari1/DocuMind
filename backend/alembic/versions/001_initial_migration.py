"""Initial migration with documents table and pgvector

Revision ID: 001
Revises: 
Create Date: 2024-11-28

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create documents table with pgvector support"""
    
    # Create documents table
    op.create_table(
        'documents',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('file_path', sa.String(), nullable=False),
        sa.Column('chunk_text', sa.Text(), nullable=False),
        sa.Column('embedding', Vector(1536), nullable=True),
        sa.Column('file_hash', sa.String(), nullable=False),
        sa.Column('doc_metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    
    # Create index on file_path
    op.create_index('ix_documents_file_path', 'documents', ['file_path'], unique=False)
    
    # Create IVFFlat index for vector similarity search
    op.execute("""
        CREATE INDEX documents_embedding_idx 
        ON documents USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    """)


def downgrade() -> None:
    """Drop documents table and indexes"""
    
    # Drop indexes
    op.execute('DROP INDEX IF EXISTS documents_embedding_idx')
    op.drop_index('ix_documents_file_path', table_name='documents')
    
    # Drop table
    op.drop_table('documents')

