from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel
from typing import Optional, List
import os

from db.database import get_db
from db.models import Document
from ingest.pipeline import ingest_all
from rag.search import search_similar_chunks
from rag.answer import generate_answer, generate_topic_suggestions

router = APIRouter()


# Request/Response models
class AskRequest(BaseModel):
    """Request model for asking questions"""
    question: str
    top_k: Optional[int] = 10  # Increased for better context


class Source(BaseModel):
    """Source information for an answer"""
    file: str
    similarity: float
    file_path: str


class AskResponse(BaseModel):
    """Response model for answers"""
    answer: str
    sources: List[Source]
    context_used: Optional[int] = None
    suggested_topics: Optional[List[str]] = None


class DocumentInfo(BaseModel):
    """Document metadata"""
    file_path: str
    file_hash: str
    chunk_count: int


@router.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest, db: Session = Depends(get_db)):
    """
    Ask a question and get RAG-based answer
    
    Strict RAG: Only answers questions that have relevant information in the documentation.
    Uses a similarity threshold of 0.65 to ensure only truly relevant chunks are used.
    """
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    # Search for similar chunks with strict similarity threshold (0.60)
    # This ensures we only use chunks that are actually relevant
    # Irrelevant questions typically score < 0.25, relevant ones score > 0.60
    chunks = search_similar_chunks(db, request.question, request.top_k, min_similarity=0.60)
    
    # If no relevant chunks found, return with topic suggestions
    if not chunks:
        # Get available topics from the database
        suggested_topics = generate_topic_suggestions(db)
        
        return {
            "answer": "I don't have this information in the documentation.",
            "sources": [],
            "context_used": 0,
            "suggested_topics": suggested_topics
        }
    
    # Generate answer (LLM will also enforce strict RAG in its prompt)
    result = generate_answer(request.question, chunks)
    return result


@router.post("/reingest")
def reingest_documents(db: Session = Depends(get_db)):
    """
    Trigger incremental document ingestion
    """
    try:
        # Get the backend directory (parent of routes folder)
        backend_dir = os.path.dirname(os.path.dirname(__file__))
        docs_folder = os.path.join(backend_dir, "docs")
        
        if not os.path.exists(docs_folder):
            raise HTTPException(
                status_code=404, 
                detail=f"Docs folder not found: {docs_folder}"
            )
        
        # Run ingestion
        ingest_all(db, docs_folder)
        
        # Get updated count
        total_chunks = db.query(func.count(Document.id)).scalar()
        unique_docs = db.query(func.count(func.distinct(Document.file_path))).scalar()
        
        if total_chunks == 0:
            raise HTTPException(
                status_code=500,
                detail="No documents were ingested. Check backend logs for errors (likely OpenAI API key issue)."
            )
        
        return {
            "status": "success",
            "message": "Documents reingested successfully",
            "total_chunks": total_chunks,
            "unique_documents": unique_docs
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@router.get("/documents", response_model=List[DocumentInfo])
def list_documents(db: Session = Depends(get_db)):
    """
    List all unique documents in the database
    """
    results = db.query(
        Document.file_path,
        Document.file_hash,
        func.count(Document.id).label('chunk_count')
    ).group_by(
        Document.file_path,
        Document.file_hash
    ).all()
    
    return [
        {
            "file_path": row[0],
            "file_hash": row[1],
            "chunk_count": row[2]
        }
        for row in results
    ]


@router.delete("/documents/{file_hash}")
def delete_document(file_hash: str, db: Session = Depends(get_db)):
    """
    Delete a document and all its chunks by file hash
    """
    deleted = db.query(Document).filter(Document.file_hash == file_hash).delete()
    db.commit()
    
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Document not found")
    
    return {
        "status": "success",
        "message": f"Deleted {deleted} chunks",
        "chunks_deleted": deleted
    }

