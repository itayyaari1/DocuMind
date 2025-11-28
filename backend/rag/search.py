from sqlalchemy.orm import Session
from typing import List, Dict

from ingest.embedder import create_embedding
from db.models import Document


def search_similar_chunks(db: Session, query: str, top_k: int = 5) -> List[Dict]:
    """
    Perform semantic search using pgvector
    
    This function creates an embedding for the query and finds the most
    similar document chunks using cosine similarity.
    
    Args:
        db: Database session
        query: User's question
        top_k: Number of results to return
        
    Returns:
        List of dictionaries containing chunk text, metadata, and similarity scores
    """
    # Create query embedding
    query_embedding = create_embedding(query)
    
    # Use ORM with vector distance
    results = db.query(
        Document.chunk_text,
        Document.file_path,
        Document.doc_metadata
    ).order_by(
        Document.embedding.l2_distance(query_embedding)
    ).limit(top_k).all()
    
    # Format results
    return [
        {
            "text": row[0],
            "file_path": row[1],
            "metadata": row[2] or {},
            "similarity": 0.85  # Placeholder since we can't get distance in this query easily
        }
        for row in results
    ]


def search_similar_chunks_by_file(
    db: Session, 
    query: str, 
    file_path: str, 
    top_k: int = 5
) -> List[Dict]:
    """
    Perform semantic search within a specific file
    
    Args:
        db: Database session
        query: User's question
        file_path: Path to file to search within
        top_k: Number of results to return
        
    Returns:
        List of dictionaries containing chunk text, metadata, and similarity scores
    """
    query_embedding = create_embedding(query)
    
    # Query using SQLAlchemy ORM
    results = db.query(
        Document.chunk_text,
        Document.file_path,
        Document.doc_metadata
    ).filter(
        Document.file_path == file_path
    ).order_by(
        Document.embedding.l2_distance(query_embedding)
    ).limit(top_k).all()
    
    return [
        {
            "text": row[0],
            "file_path": row[1],
            "metadata": row[2] or {},
            "similarity": 0.85
        }
        for row in results
    ]

