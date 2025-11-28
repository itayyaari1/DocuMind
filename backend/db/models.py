from sqlalchemy import create_engine, Column, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.dialects.postgresql import UUID, JSONB
from pgvector.sqlalchemy import Vector
import uuid
from datetime import datetime

Base = declarative_base()


class Document(Base):
    """
    Document model for storing document chunks with embeddings
    """
    __tablename__ = 'documents'
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    file_path = Column(String, nullable=False, index=True)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(Vector(1536))  # OpenAI embeddings are 1536 dimensions
    file_hash = Column(String, nullable=False)
    doc_metadata = Column(JSONB)  # Changed from 'metadata' as it's reserved in SQLAlchemy
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Document(id={self.id}, file_path={self.file_path})>"

