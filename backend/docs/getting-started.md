# Getting Started with DocuMind

## Introduction

DocuMind is an AI-powered documentation assistant that uses RAG (Retrieval Augmented Generation) to answer questions based on your documentation.

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**
   - Copy `.env.example` to `.env`
   - Add your OpenAI API key
   - Configure your database connection

3. **Initialize Database**
   The database will be automatically initialized on first run.

4. **Add Documentation**
   Place your documentation files in the `docs/` folder. Supported formats:
   - Markdown (.md)
   - PDF (.pdf)
   - Word (.docx)
   - Text (.txt)

5. **Run the Server**
   ```bash
   uvicorn main:app --reload
   ```

## Features

- **Incremental Ingestion**: Only new or modified documents are processed
- **Semantic Search**: Find relevant information using vector similarity
- **AI-Powered Answers**: Get contextual answers from OpenAI
- **Multiple File Formats**: Support for PDF, DOCX, Markdown, and Text files

## API Endpoints

- `POST /ask` - Ask a question
- `POST /reingest` - Trigger document ingestion
- `GET /documents` - List all documents
- `GET /health` - Check system health

