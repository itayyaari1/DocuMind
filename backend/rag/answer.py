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
    
    # Build context from chunks with sources
    context_parts = []
    available_files = set()
    
    for i, chunk in enumerate(context_chunks, 1):
        file_name = chunk['metadata'].get('file_name', 'Unknown')
        available_files.add(file_name)
        context_parts.append(
            f"[Source: {file_name}]\n{chunk['text']}"
        )
    
    context = "\n\n---\n\n".join(context_parts)
    files_list = ", ".join(sorted(available_files))
    
    # Create professional prompt
    system_prompt = """You are a professional AI documentation assistant. Your role is to provide clear, concise, and helpful answers based on the provided documentation.

Guidelines:
- Synthesize information in your own words - do NOT copy-paste from the documentation
- Provide concise, focused answers (2-4 paragraphs maximum)
- Use simple, clear language
- Only include the most important information
- Use bullet points for lists, but keep them brief
- If asked about available documentation, list the files clearly
- If the information is not in the documentation, clearly state this"""

    user_prompt = f"""Based on the following documentation excerpts, please answer the user's question in a clear, concise manner.

Available Documentation: {files_list}

Documentation Excerpts:
{context}

Question: {query}

Instructions: 
- Synthesize the information in your own words
- Be concise and to the point (2-4 paragraphs maximum)
- Focus on the most important information
- Do not copy-paste long sections from the documentation"""
    
    # Call OpenAI with improved parameters
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.5,  # Balanced for natural but focused responses
        max_tokens=800,   # Shorter for concise answers
        presence_penalty=0.2,
        frequency_penalty=0.2
    )
    
    answer = response.choices[0].message.content
    
    # Deduplicate sources - show each file only once
    seen_files = set()
    unique_sources = []
    
    for chunk in context_chunks:
        file_name = chunk['metadata'].get('file_name', 'Unknown')
        if file_name not in seen_files:
            seen_files.add(file_name)
            unique_sources.append({
                "file": file_name,
                "similarity": chunk.get('similarity', 0),
                "file_path": chunk.get('file_path', '')
            })
    
    return {
        "answer": answer,
        "sources": unique_sources,  # Deduplicated sources
        "context_used": len(context_chunks),
        "available_files": sorted(available_files)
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

