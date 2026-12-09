from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from sqlalchemy import text

from backend.api.auth import router as auth_router
from backend.api.documents import router as document_router
from backend.api.embeddings import router as embedding_router
from backend.api.search import router as search_router
from backend.api.llm import router as llm_router
from backend.api.rag import router as rag_router
from backend.api.conversations import router as conversation_router

from backend.db.session import engine


app = FastAPI(
    title="Enterprise AI Knowledge Base",
    description="AI-powered company document assistant",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(document_router)
app.include_router(embedding_router)
app.include_router(search_router)
app.include_router(llm_router)
app.include_router(rag_router)
app.include_router(conversation_router)


@app.get("/")
async def home():

    return {
        "message": "Welcome to Enterprise AI Knowledge Base",
        "status": "running",
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy",
    }


@app.get("/api/v1/info")
async def application_info():

    return {
        "application": "Enterprise AI Knowledge Base",
        "version": "1.0.0",
        "features": [
            "Document Upload",
            "Text Extraction",
            "Document Chunking",
            "Local AI Embeddings",
            "Vector Database",
            "Semantic Search",
            "Local LLM Generation",
            "Retrieval Augmented Generation",
            "Document Question Answering",
            "Source References",
        ],
    }


@app.get("/health/db")
def database_health():

    with engine.connect() as connection:

        connection.execute(text("SELECT 1"))

    return {
        "status": "healthy",
        "database": "connected",
    }
