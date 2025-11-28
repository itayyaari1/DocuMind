import tiktoken
from typing import List


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    Split text into chunks using token-based splitting
    
    This uses tiktoken to accurately count tokens for OpenAI models,
    ensuring chunks don't exceed the specified size.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum number of tokens per chunk
        overlap: Number of tokens to overlap between chunks
        
    Returns:
        List of text chunks
    """
    # Get the encoding for OpenAI models
    encoding = tiktoken.get_encoding("cl100k_base")
    
    # Encode the text into tokens
    tokens = encoding.encode(text)
    
    # If text is smaller than chunk size, return as single chunk
    if len(tokens) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(tokens):
        # Get chunk tokens
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        
        # Decode back to text
        chunk_text = encoding.decode(chunk_tokens)
        chunks.append(chunk_text)
        
        # Move start position with overlap
        start += chunk_size - overlap
    
    return chunks


def chunk_text_simple(text: str, chunk_size: int = 1000, overlap: int = 100) -> List[str]:
    """
    Simple character-based text chunking (fallback method)
    
    Args:
        text: Text to chunk
        chunk_size: Maximum number of characters per chunk
        overlap: Number of characters to overlap between chunks
        
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - overlap
    
    return chunks

