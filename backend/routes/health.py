from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from db.database import get_db
from db.models import Document

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    database: str
    documents_count: int


@router.get("/health", response_model=HealthResponse)
def health_check(db: Session = Depends(get_db)):
    """
    Health check endpoint
    """
    try:
        documents_count = db.query(func.count(Document.id)).scalar()
        
        return {
            "status": "healthy",
            "database": "connected",
            "documents_count": documents_count
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": f"error: {str(e)}",
            "documents_count": 0
        }

