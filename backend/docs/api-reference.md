# API Reference

## POST /ask

Ask a question and receive an AI-generated answer based on your documentation.

### Request Body

```json
{
  "question": "How do I configure the database?",
  "top_k": 5
}
```

### Parameters

- `question` (string, required): The question to ask
- `top_k` (integer, optional): Number of relevant chunks to retrieve (default: 5)

### Response

```json
{
  "answer": "To configure the database...",
  "sources": [
    {
      "file": "database-setup.md",
      "similarity": 0.89,
      "file_path": "/path/to/database-setup.md"
    }
  ],
  "context_used": 3
}
```

## POST /reingest

Trigger incremental document ingestion from the docs folder.

### Response

```json
{
  "status": "success",
  "message": "Documents reingested successfully",
  "total_chunks": 150,
  "unique_documents": 10
}
```

## GET /documents

List all documents currently in the system.

### Response

```json
[
  {
    "file_path": "/path/to/doc.md",
    "file_hash": "abc123...",
    "chunk_count": 15
  }
]
```

## GET /health

Check system health and connectivity.

### Response

```json
{
  "status": "healthy",
  "database": "connected",
  "documents_count": 150
}
```

## Error Responses

All endpoints may return error responses in the following format:

```json
{
  "detail": "Error message here"
}
```

### Common Status Codes

- `200`: Success
- `400`: Bad request (invalid input)
- `404`: Not found (no documents or results)
- `500`: Internal server error

