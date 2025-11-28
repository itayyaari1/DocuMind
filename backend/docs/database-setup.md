# Database Setup Guide

## PostgreSQL with pgvector

DocuMind requires PostgreSQL with the pgvector extension for storing and searching vector embeddings.

## Installation

### Using Docker (Recommended)

```bash
docker run -d \
  --name documind-postgres \
  -e POSTGRES_USER=documind \
  -e POSTGRES_PASSWORD=your_password \
  -e POSTGRES_DB=documind \
  -p 5432:5432 \
  pgvector/pgvector:pg14
```

### Using Supabase

1. Create a new project on [supabase.com](https://supabase.com)
2. Go to SQL Editor
3. Run: `CREATE EXTENSION vector;`
4. Copy the connection string to your `.env` file

## Configuration

Add your database URL to the `.env` file:

```
DATABASE_URL=postgresql://user:password@localhost:5432/documind
```

## Database Schema

The system uses a single table called `documents`:

- `id`: UUID primary key
- `file_path`: Path to source file
- `chunk_text`: Text content of chunk
- `embedding`: Vector embedding (1536 dimensions)
- `file_hash`: SHA-256 hash for change detection
- `metadata`: JSON metadata
- `created_at`: Timestamp

## Automatic Initialization

The database and tables are created automatically on first run. No manual setup required!

## Performance

The system creates an IVFFlat index on the embedding column for fast similarity search. This index is automatically created during initialization.

