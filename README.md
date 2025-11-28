# DocuMind 🧠

AI-powered documentation assistant using RAG (Retrieval Augmented Generation). Ask questions about your documentation and get intelligent answers with source citations.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 16+
- Docker (for PostgreSQL)
- OpenAI API Key

### 1. Setup Database

Start PostgreSQL with pgvector:

```bash
docker-compose up -d
```

Run migrations:

```bash
cd backend
source venv/bin/activate
alembic upgrade head
```

### 2. Configure Environment

Edit `backend/.env`:

```env
OPENAI_API_KEY=sk-your-actual-openai-api-key
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/documind
```

Get your OpenAI key from: https://platform.openai.com/api-keys

### 3. Start Backend

```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

### 4. Ingest Documents

In a new terminal:

```bash
curl -X POST http://localhost:8000/reingest
```

### 5. Start Frontend

In another terminal:

```bash
cd frontend
npm run dev
```

### 6. Open Browser

Go to: **http://localhost:5173**

Start asking questions about your documentation!

---

## 📁 Project Structure

```
DocuMind/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── routes/              # API endpoints
│   │   ├── documents.py     # Document operations
│   │   └── health.py        # Health check
│   ├── db/                  # Database models
│   ├── ingest/              # Document processing
│   ├── rag/                 # RAG search & answer
│   ├── alembic/             # Database migrations
│   └── docs/                # Your documentation files
│
├── frontend/
│   └── src/
│       ├── App.jsx          # Main app
│       └── components/
│           └── Chat.jsx     # Chat interface
│
└── docker-compose.yml       # PostgreSQL setup
```

---

## 🎯 How It Works

1. **Add Documentation**: Place files (PDF, DOCX, MD, TXT) in `backend/docs/`
2. **Ingest**: Run `/reingest` endpoint to process files
3. **Ask Questions**: Chat interface queries the documentation
4. **Get Answers**: AI generates answers with source citations

**Technology:**
- FastAPI + PostgreSQL (pgvector) + OpenAI
- React frontend with Vite
- Alembic for database migrations

---

## 📚 Usage

### Add Your Documentation

```bash
# Copy your docs to backend/docs/
cp /path/to/your/docs/* backend/docs/

# Reingest
curl -X POST http://localhost:8000/reingest
```

### API Endpoints

- `GET /health` - System health
- `POST /ask` - Ask a question
- `POST /reingest` - Ingest documents
- `GET /documents` - List documents
- `DELETE /documents/{hash}` - Delete document

Interactive API docs: **http://localhost:8000/docs**

---

## 🔧 Development

### Backend Commands

```bash
cd backend
source venv/bin/activate

# Run server
uvicorn main:app --reload

# Create migration
alembic revision --autogenerate -m "Description"

# Run migrations
alembic upgrade head
```

### Frontend Commands

```bash
cd frontend

# Development
npm run dev

# Build
npm run build
```

### Docker Commands

```bash
# Start database
docker-compose up -d

# Stop database
docker-compose down

# View logs
docker logs documind-postgres

# Access database
docker exec -it documind-postgres psql -U postgres -d documind
```

---

## 🐛 Troubleshooting

### Backend won't start
- Check `.env` has valid OpenAI API key
- Verify PostgreSQL is running: `docker ps`
- Check migrations: `alembic current`

### No documents found
- Run ingestion: `curl -X POST http://localhost:8000/reingest`
- Check backend terminal for errors
- Verify files exist in `backend/docs/`

### Frontend can't connect
- Backend must be running on port 8000
- Check browser console for errors
- Verify CORS is enabled (it is by default)

---

## ✨ Features

- ✅ Multi-format support (PDF, DOCX, Markdown, TXT)
- ✅ Incremental ingestion (only new/changed files)
- ✅ Vector similarity search
- ✅ AI-powered answers with source citations
- ✅ Clean chat interface
- ✅ Database migrations with Alembic
- ✅ Production-ready architecture

---

## 📄 License

MIT

---

**Built with FastAPI, React, OpenAI, and pgvector** 🚀
