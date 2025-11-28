from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from db.models import Base
import os
from dotenv import load_dotenv

load_dotenv()

# Get DATABASE_URL and ensure it uses psycopg (version 3) dialect
DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL and DATABASE_URL.startswith('postgresql://'):
    # Change to postgresql+psycopg:// for psycopg 3
    DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+psycopg://')

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


def init_db():
    """
    Initialize database with pgvector extension
    
    Note: Tables are created using Alembic migrations.
    Run: alembic upgrade head
    """
    # Create pgvector extension
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector;"))
        conn.commit()
    
    print("Database initialized successfully!")
    print("Run 'alembic upgrade head' to create/update tables")


def get_db():
    """
    Dependency for FastAPI to get database session
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

