from openai import OpenAI
import os
from dotenv import load_dotenv
from typing import List, Dict

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_answer(query: str, context_chunks: List[Dict]) -> Dict:
    """
    Generate answer using OpenAI with retrieved context
    
    This implements the "Generation" part of RAG. It takes the retrieved
    context chunks and generates a relevant answer to the user's question.
    
    Args:
        query: User's question
        context_chunks: List of relevant chunks from semantic search
        
    Returns:
        Dictionary containing answer and source information
    """
    if not context_chunks:
        return {
            "answer": "I couldn't find any relevant information in the documentation to answer your question.",
            "sources": []
        }
    
    # Build context from chunks
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        file_name = chunk['metadata'].get('file_name', 'Unknown')
        similarity = chunk.get('similarity', 0)
        context_parts.append(
            f"[Source {i}: {file_name} (relevance: {similarity:.2%})]\n{chunk['text']}"
        )
    
    context = "\n\n".join(context_parts)
    
    # Create prompt
    prompt = f"""You are a helpful assistant that answers questions based on the provided documentation.
Use ONLY the information from the context below to answer the question. If the answer cannot be found in the context, say so clearly.

Context from documentation:
{context}

Question: {query}

Instructions:
- Answer based only on the provided context
- Be concise and accurate
- If you're not sure or the context doesn't contain the answer, say so
- You can reference which source the information came from
"""
    
    # Call OpenAI
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system", 
                "content": "You are a helpful documentation assistant. Answer questions based only on the provided context. Be accurate and concise."
            },
            {
                "role": "user", 
                "content": prompt
            }
        ],
        temperature=0.7,
        max_tokens=1000
    )
    
    answer = response.choices[0].message.content
    
    # Prepare sources
    sources = [
        {
            "file": chunk['metadata'].get('file_name', 'Unknown'),
            "similarity": chunk.get('similarity', 0),
            "file_path": chunk.get('file_path', '')
        }
        for chunk in context_chunks
    ]
    
    return {
        "answer": answer,
        "sources": sources,
        "context_used": len(context_chunks)
    }


def generate_answer_streaming(query: str, context_chunks: List[Dict]):
    """
    Generate answer with streaming (for future use)
    
    This allows the answer to be streamed token-by-token to the user,
    providing a better user experience for long answers.
    
    Args:
        query: User's question
        context_chunks: List of relevant chunks from semantic search
        
    Yields:
        Tokens of the generated answer
    """
    if not context_chunks:
        yield "I couldn't find any relevant information in the documentation to answer your question."
        return
    
    # Build context
    context_parts = []
    for i, chunk in enumerate(context_chunks, 1):
        file_name = chunk['metadata'].get('file_name', 'Unknown')
        context_parts.append(f"[Source {i}: {file_name}]\n{chunk['text']}")
    
    context = "\n\n".join(context_parts)
    
    prompt = f"""You are a helpful assistant that answers questions based on the provided documentation.
Use ONLY the information from the context below to answer the question.

Context:
{context}

Question: {query}

Answer based only on the provided context:"""
    
    # Call OpenAI with streaming
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful documentation assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        stream=True
    )
    
    for chunk in stream:
        if chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content

