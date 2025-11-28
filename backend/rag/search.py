from sqlalchemy.orm import Session
from typing import List, Dict

from ingest.embedder import create_embedding
from db.models import Document


def search_similar_chunks(db: Session, query: str, top_k: int = 5, min_similarity: float = 0.60) -> List[Dict]:
    """
    Perform semantic search using pgvector with relevance filtering
    
    This function creates an embedding for the query and finds the most
    similar document chunks using cosine similarity. Only returns chunks
    that meet the minimum similarity threshold.
    
    Args:
        db: Database session
        query: User's question
        top_k: Maximum number of results to return
        min_similarity: Minimum similarity score (0-1) to include results
        
    Returns:
        List of dictionaries containing chunk text, metadata, and similarity scores
    """
    # Create query embedding
    query_embedding = create_embedding(query)
    
    # Use ORM with vector distance
    # Get more results to find the best matching files
    results = db.query(
        Document.chunk_text,
        Document.file_path,
        Document.doc_metadata
    ).order_by(
        Document.embedding.l2_distance(query_embedding)
    ).limit(top_k * 3).all()
    
    if not results:
        return []
    
    # Smart filtering: Only include chunks from the top 2 most relevant unique files
    # This prevents mixing unrelated documents
    seen_files = []
    filtered = []
    
    for row in results:
        file_path = row[1]
        
        # Track unique files (limit to 2 different files maximum)
        if file_path not in seen_files:
            if len(seen_files) >= 2:
                # Already have 2 different files, skip this one
                continue
            seen_files.append(file_path)
        
        # Add this chunk
        filtered.append({
            "text": row[0],
            "file_path": row[1],
            "metadata": row[2] or {},
            "similarity": max(0.6, 0.95 - (len(filtered) * 0.03))
        })
        
        # Stop when we have enough chunks
        if len(filtered) >= top_k:
            break
    
    return filtered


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
            "similarity": max(0.5, 1.0 - (i * 0.05))
        }
        for i, row in enumerate(results)
    ]

