from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from pydantic import BaseModel
from typing import List

from db.database import get_db
from db.models import Document

router = APIRouter()


class FileInfo(BaseModel):
    """Information about available documentation files"""
    file_name: str
    file_path: str
    chunk_count: int


class FilesListResponse(BaseModel):
    """Response with list of available files"""
    total_files: int
    total_chunks: int
    files: List[FileInfo]


@router.get("/files", response_model=FilesListResponse)
def list_available_files(db: Session = Depends(get_db)):
    """
    List all available documentation files with metadata
    
    This endpoint helps users understand what documentation is available
    """
    # Get unique files with chunk counts
    results = db.query(
        Document.file_path,
        func.count(Document.id).label('chunk_count')
    ).group_by(
        Document.file_path
    ).all()
    
    total_chunks = db.query(func.count(Document.id)).scalar()
    
    files = []
    for row in results:
        file_path = row[0]
        file_name = file_path.split('/')[-1]  # Extract filename
        files.append({
            "file_name": file_name,
            "file_path": file_path,
            "chunk_count": row[1]
        })
    
    return {
        "total_files": len(files),
        "total_chunks": total_chunks,
        "files": sorted(files, key=lambda x: x['file_name'])
    }

