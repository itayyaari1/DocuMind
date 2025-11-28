from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from db.database import init_db
from routes import documents, health, files

# Create FastAPI app
app = FastAPI(
    title="DocuMind API",
    description="AI-powered documentation assistant using RAG",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(documents.router, tags=["Documents"])
app.include_router(health.router, tags=["Health"])
app.include_router(files.router, tags=["Files"])


# Initialize database on startup
@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    print("\n🚀 Starting DocuMind API...")
    try:
        init_db()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        raise


# Root endpoint
@app.get("/")
def read_root():
    """API information"""
    return {
        "name": "DocuMind API",
        "version": "1.0.0",
        "description": "AI-powered documentation assistant using RAG",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

