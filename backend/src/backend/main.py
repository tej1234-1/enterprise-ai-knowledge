from backend.middleware.security import SecurityMiddleware

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from backend.core.config import APP_ENV, settings

from backend.api.auth import router as auth_router
from backend.api.documents import router as document_router
from backend.api.embeddings import router as embedding_router
from backend.api.search import router as search_router
from backend.api.llm import router as llm_router
from backend.api.rag import router as rag_router
from backend.api.conversations import router as conversation_router

from backend.db.session import engine


logger = logging.getLogger(__name__)


app = FastAPI(
    title="Knowledge AI",
    description=(
        "Enterprise AI Knowledge Base and "
        "Document Intelligence Platform"
    ),
    version="1.0.0",
    docs_url=(
        "/docs" if settings.api_docs_enabled else None
    ),
    redoc_url=(
        "/redoc" if settings.api_docs_enabled else None
    ),
    openapi_url=(
        "/openapi.json"
        if settings.api_docs_enabled
        else None
    ),
)


app.add_middleware(SecurityMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
        "OPTIONS",
    ],
    allow_headers=[
        "Authorization",
        "Content-Type",
        "Accept",
    ],
    expose_headers=[
        "Retry-After",
        "Content-Disposition",
    ],
    max_age=600,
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
        "message": "Welcome to Knowledge AI",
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
        "application": "Knowledge AI",
        "version": "1.0.0",
        "features": [
            "Document Upload",
            "Text Extraction",
            "Document Chunking",
            "AI Embeddings",
            "Vector Database",
            "Semantic Search",
            "LLM Generation",
            "Retrieval Augmented Generation",
            "Document Question Answering",
            "Source References",
            "Multi-tenant Workspaces",
            "Role-based Access Control",
            "Streaming AI Responses",
            "Conversation History",
        ],
    }


@app.get("/health/db")
def database_health():

    try:

        with engine.connect() as connection:

            connection.execute(text("SELECT 1"))

    except SQLAlchemyError:

        logger.error(
            "Database health check failed"
        )

        raise HTTPException(
            status_code=503,
            detail="Database temporarily unavailable",
        ) from None

    return {
        "status": "healthy",
        "database": "connected",
    }
