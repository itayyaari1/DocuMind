from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import List, Dict
import numpy as np

from ingest.embedder import create_embedding
from db.models import Document


def l2_distance_to_cosine_similarity(l2_distance: float) -> float:
    """
    Convert L2 distance to cosine similarity approximation.
    
    For normalized vectors (like OpenAI embeddings), cosine similarity can be approximated.
    Since OpenAI embeddings are normalized, we can use: cosine_sim ≈ 1 - (l2^2 / 2)
    """
    # L2 distance for normalized vectors ranges from 0 to 2
    # Cosine similarity ranges from -1 to 1
    # For normalized vectors: cosine_sim ≈ 1 - (l2^2 / 2)
    cosine_sim = max(0.0, min(1.0, 1.0 - (l2_distance ** 2) / 2.0))
    return cosine_sim


def search_similar_chunks(db: Session, query: str, top_k: int = 5, min_similarity: float = 0.60) -> List[Dict]:
    """
    Perform semantic search using pgvector with strict relevance filtering
    
    This function creates an embedding for the query and finds the most
    similar document chunks using cosine similarity. Only returns chunks
    that meet the minimum similarity threshold.
    
    Args:
        db: Database session
        query: User's question
        top_k: Maximum number of results to return
        min_similarity: Minimum similarity score (0-1) to include results (default: 0.65)
        
    Returns:
        List of dictionaries containing chunk text, metadata, and similarity scores
    """
    # Create query embedding
    query_embedding = create_embedding(query)
    
    # Convert embedding list to PostgreSQL vector format: '[0.1,0.2,0.3,...]'
    embedding_str = '[' + ','.join(map(str, query_embedding)) + ']'
    
    # Use raw SQL to get L2 distances and convert to similarity
    # This ensures we get accurate distance values
    sql_query = text("""
        SELECT 
            chunk_text,
            file_path,
            doc_metadata,
            embedding <-> CAST(:query_embedding AS vector) AS distance
        FROM documents
        ORDER BY embedding <-> CAST(:query_embedding AS vector)
        LIMIT :limit
    """)
    
    # Execute query with parameters
    results = db.execute(
        sql_query,
        {
            "query_embedding": embedding_str,
            "limit": top_k * 5  # Get more to filter by similarity
        }
    ).fetchall()
    
    if not results:
        return []
    
    # Convert distances to similarity scores and filter
    chunks_with_similarity = []
    for row in results:
        l2_dist = float(row[3])  # The distance value
        similarity = l2_distance_to_cosine_similarity(l2_dist)
        
        # Only include chunks that meet the minimum similarity threshold
        if similarity >= min_similarity:
            chunks_with_similarity.append({
                "text": row[0],
                "file_path": row[1],
                "metadata": row[2] or {} if row[2] else {},
                "similarity": similarity,
                "distance": l2_dist
            })
    
    # If no chunks meet the threshold, return empty (strict RAG)
    if not chunks_with_similarity:
        return []
    
    # Smart filtering: Only include chunks from the top 2 most relevant unique files
    # This prevents mixing unrelated documents
    seen_files = []
    filtered = []
    
    # Sort by similarity (highest first)
    chunks_with_similarity.sort(key=lambda x: x['similarity'], reverse=True)
    
    for chunk in chunks_with_similarity:
        file_path = chunk['file_path']
        
        # Track unique files (limit to 2 different files maximum)
        if file_path not in seen_files:
            if len(seen_files) >= 2:
                # Already have 2 different files, skip this one
                continue
            seen_files.append(file_path)
        
        # Add this chunk (remove distance from output)
        filtered.append({
            "text": chunk["text"],
            "file_path": chunk["file_path"],
            "metadata": chunk["metadata"],
            "similarity": chunk["similarity"]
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

