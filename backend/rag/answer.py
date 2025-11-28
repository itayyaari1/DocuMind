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
    
    # Create professional prompt with structured formatting and STRICT RAG enforcement
    system_prompt = """You are a professional AI documentation assistant. Your role is to provide clear, well-structured answers based ONLY on the provided documentation.

CRITICAL RULES:
- You MUST ONLY use information from the provided documentation excerpts below
- You MUST NOT use any general knowledge, training data, or information outside the provided context
- If the documentation does not contain information to answer the question, you MUST respond with: "I don't have this information in the documentation."
- DO NOT make up, infer, or guess information that is not explicitly in the documentation
- DO NOT provide general advice or common knowledge - only what's in the documentation

Guidelines:
- ALWAYS structure your answers with clear topics/sections using markdown headings (##)
- Use bullet points (-) or numbered lists for key points under each topic
- Synthesize information in your own words - do NOT copy-paste from the documentation
- Use simple, clear language
- Organize information logically with topics and sub-points
- If asked about available documentation, list the files clearly
- Format your response using markdown:
  * Use ## for main topics/sections
  * Use - or * for bullet points
  * Use **bold** for emphasis on important terms
  * Keep paragraphs short (2-3 sentences max)
- If the information is not in the documentation, you MUST clearly state: "I don't have this information in the documentation."""

    user_prompt = f"""Based ONLY on the following documentation excerpts, answer the user's question. If the documentation does not contain relevant information, respond with "I don't have this information in the documentation."

Available Documentation: {files_list}

Documentation Excerpts:
{context}

Question: {query}

CRITICAL INSTRUCTIONS: 
- Answer ONLY using information from the documentation excerpts above
- If the question cannot be answered from the provided excerpts, respond: "I don't have this information in the documentation."
- DO NOT use any knowledge outside of what's provided in the documentation excerpts
- Structure your answer with clear topics using ## headings
- Use bullet points (-) to list key points under each topic
- Synthesize the information in your own words
- Be concise but comprehensive
- Focus on the most important information
- Do not copy-paste long sections from the documentation
- Format using markdown for better readability"""
    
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

