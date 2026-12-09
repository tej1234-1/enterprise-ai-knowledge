
# Knowledge AI

### Enterprise AI Knowledge Base & Document Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.13-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)
![Next.js](https://img.shields.io/badge/Next.js-Frontend-black)
![TypeScript](https://img.shields.io/badge/TypeScript-Frontend-blue)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)
![Tests](https://img.shields.io/badge/Tests-106%20Passed-brightgreen)
![Coverage](https://img.shields.io/badge/Coverage-52%25-yellow)
![AI](https://img.shields.io/badge/AI-Local%20Inference-purple)

## Overview

Knowledge AI is a full-stack, multi-tenant AI-powered
document intelligence platform that enables organizations
to transform internal documents into a searchable
knowledge base.

Employees can upload authorized documents, perform
semantic searches, and ask natural-language questions
while receiving AI-generated answers with traceable
document citations.

The application uses Retrieval-Augmented Generation
(RAG), vector similarity search, and locally hosted
language models without requiring paid AI APIs.

## Problem Statement

Organizations store valuable information across internal
policies, employee handbooks, technical documentation,
and operational documents.

Traditional keyword-based search often makes it difficult
for employees to locate relevant information quickly.

Knowledge AI addresses this problem by combining semantic
retrieval, local language models, document citations,
and organization-scoped access controls.

## Key Features

### Document Intelligence

- PDF and DOCX document ingestion
- Automated text extraction
- Overlapping document chunking
- Vector embedding generation
- Document processing status tracking
- Document preview and download
- Document management and deletion

### AI Knowledge Assistant

- Retrieval-Augmented Generation (RAG)
- Local language model inference using Ollama
- Real-time streaming using Server-Sent Events
- Document-grounded prompt construction
- Source identifier validation
- PDF page-level citation navigation
- Source excerpts and similarity scores
- Insufficient-information fallback
- Persistent conversation history

### Semantic Search

- PostgreSQL pgvector integration
- Cosine similarity search
- HNSW vector indexing
- Configurable similarity thresholds
- Configurable result limits
- Document-specific filtering

### Authentication and Authorization

- JWT-based authentication
- Argon2 password hashing
- Role-based access control
- Administrator and member roles
- Organization-scoped resource access
- User-scoped conversation access
- Protected API endpoints

### Dashboard and User Experience

- Responsive dashboard
- Document processing statistics
- AI service health monitoring
- Database health monitoring
- Conversation management
- Account and workspace information
- Dark-themed interface

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js, React, TypeScript |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL 17 |
| ORM | SQLAlchemy |
| Vector Database | pgvector |
| Vector Index | HNSW |
| Embedding Model | all-MiniLM-L6-v2 |
| Embedding Dimensions | 384 |
| Language Model | Qwen2.5 3B |
| Local AI Runtime | Ollama |
| Authentication | JWT, Argon2 |
| Streaming | Server-Sent Events |
| PDF Processing | PyMuPDF |
| DOCX Processing | python-docx |
| Testing | Pytest, pytest-cov |
| Package Management | uv, npm |
| Automation | PowerShell |

## System Architecture

```mermaid
flowchart TD
    A[Next.js Frontend] --> B[FastAPI REST API]
    B --> C[Authentication and RBAC]
    C --> D[Document Management]
    C --> E[Semantic Search]
    C --> F[AI Assistant]
    C --> G[Conversation Management]

    D --> H[PDF and DOCX Extraction]
    H --> I[Text Chunking]
    I --> J[Embedding Model]
    J --> K[(PostgreSQL and pgvector)]

    E --> J
    E --> K

    F --> E
    F --> L[RAG Context Builder]
    L --> M[Ollama Qwen2.5 3B]
    M --> N[Citation Validation]
    N --> O[SSE Response Stream]
    O --> A

    G --> K
    D --> P[Local Document Storage]
```

## Document Processing Pipeline

```mermaid
flowchart LR
    A[Upload] --> B[Validate]
    B --> C[Extract Text]
    C --> D[Generate Chunks]
    D --> E[Generate Embeddings]
    E --> F[Store Vectors]
    F --> G[Ready for AI Search]
```

Documents are divided into overlapping text chunks.
Each chunk is converted into a 384-dimensional vector
and stored in PostgreSQL using pgvector.

## RAG Workflow

1. Authenticate the requesting user.
2. Validate the user's question.
3. Generate a query embedding.
4. Retrieve relevant organization-scoped document chunks.
5. Construct a source-labelled context.
6. Generate an answer using the local language model.
7. Stream provisional answer tokens to the frontend.
8. Validate the generated citation identifiers.
9. Return the final answer and associated sources.
10. Persist the conversation exchange when using chat.

## Multi-Tenant Architecture

Each organization maintains its own logical workspace.

Organization-scoped database queries restrict access to
documents, document chunks, and conversations.

Administrators can manage organization documents.
Members can access permitted organization knowledge,
perform semantic searches, and use the AI assistant.

Tenant isolation is implemented at the application layer.

## Project Structure

```text
enterprise-ai-knowledge/
|
|-- backend/
|   |-- src/
|   |   |-- backend/
|   |       |-- api/
|   |       |-- core/
|   |       |-- db/
|   |       |-- models/
|   |       |-- schemas/
|   |       |-- services/
|   |       |-- main.py
|   |
|   |-- tests/
|   |   |-- test_health.py
|   |   |-- test_security.py
|   |   |-- test_auth.py
|   |   |-- test_authorization.py
|   |   |-- test_documents.py
|   |   |-- test_rag.py
|   |   |-- test_citations.py
|   |
|   |-- .env.example
|   |-- pyproject.toml
|   |-- uv.lock
|
|-- frontend/
|   |-- src/
|   |-- public/
|   |-- .env.example
|   |-- package.json
|   |-- package-lock.json
|
|-- start.ps1
|-- stop.ps1
|-- .gitignore
|-- README.md
```

## Local Installation

### Prerequisites

Install the following:

- Python 3.13
- uv package manager
- Node.js compatible with Next.js
- npm
- PostgreSQL 17
- pgvector extension
- Ollama
- Git

The automated startup scripts are designed for Windows
PowerShell.

### 1. Clone the Repository

Clone this repository using its GitHub URL and navigate
to the project root.

### 2. Configure PostgreSQL

Create a PostgreSQL database:

```sql
CREATE DATABASE enterprise_ai_knowledge;
```

Connect to the newly created database and enable pgvector:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

### 3. Configure the Backend

```powershell
cd backend
uv sync --locked
Copy-Item .env.example .env
```

Update the `.env` file with your database credentials
and a securely generated JWT secret.

Generate a random secret using:

```powershell
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Do not commit actual credentials or secrets.

Initialize the database tables:

```powershell
uv run python -m backend.db.init_db
```

### 4. Configure Local AI

Install Ollama and download the language model:

```powershell
ollama pull qwen2.5:3b
```

Ensure Ollama is running.

```powershell
ollama list
```

The embedding model is downloaded automatically on its
first use. Initial model downloads require internet access.

### 5. Configure the Frontend

From the project root:

```powershell
cd frontend
npm ci
Copy-Item .env.example .env.local
npm run build
```

Configure the frontend API URL if necessary:

```env
NEXT_PUBLIC_API_URL=http://127.0.0.1:1334/api/v1
```

## Running the Application

### Automated Startup

From the project root:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\start.ps1
```

The startup script checks required tools, configuration,
PostgreSQL, Ollama, backend health, database connectivity,
and frontend availability.

It starts the required application services and opens
the frontend in the browser.

### Automated Shutdown

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\stop.ps1
```

The shutdown script requests confirmation before
terminating application processes.

PostgreSQL and Ollama are left running.

### Manual Startup

Backend:

```powershell
cd backend
uv run uvicorn backend.main:app --host 127.0.0.1 --port 1334
```

Frontend, in a separate terminal:

```powershell
cd frontend
npm run start -- --hostname 127.0.0.1
```

## Application URLs

| Service | URL |
|---|---|
| Frontend | http://127.0.0.1:3000 |
| Backend | http://127.0.0.1:1334 |
| Swagger API Docs | http://127.0.0.1:1334/docs |
| OpenAPI Schema | http://127.0.0.1:1334/openapi.json |
| Backend Health | http://127.0.0.1:1334/health |
| Database Health | http://127.0.0.1:1334/health/db |
| Ollama | http://127.0.0.1:11434 |

## API Reference

### Authentication

| Method | Endpoint |
|---|---|
| POST | /api/v1/auth/register |
| POST | /api/v1/auth/login |
| GET | /api/v1/auth/me |
| GET | /api/v1/auth/admin |

### Documents

| Method | Endpoint |
|---|---|
| POST | /api/v1/documents/upload |
| GET | /api/v1/documents |
| GET | /api/v1/documents/{id} |
| GET | /api/v1/documents/{id}/text |
| GET | /api/v1/documents/{id}/file |
| POST | /api/v1/documents/{id}/process |
| POST | /api/v1/documents/{id}/chunk |
| GET | /api/v1/documents/{id}/chunks |
| POST | /api/v1/documents/{id}/embed |
| GET | /api/v1/documents/{id}/embedding-status |
| DELETE | /api/v1/documents/{id} |

### AI and Search

| Method | Endpoint |
|---|---|
| POST | /api/v1/search |
| POST | /api/v1/rag/ask |
| POST | /api/v1/rag/stream |
| GET | /api/v1/llm/health |
| POST | /api/v1/llm/generate |

### Conversations

| Method | Endpoint |
|---|---|
| POST | /api/v1/conversations |
| GET | /api/v1/conversations |
| GET | /api/v1/conversations/{id} |
| PATCH | /api/v1/conversations/{id} |
| DELETE | /api/v1/conversations/{id} |
| GET | /api/v1/conversations/{id}/messages |
| POST | /api/v1/conversations/{id}/chat |
| POST | /api/v1/conversations/{id}/stream |

## Automated Testing

The backend includes 106 passing automated tests.

| Test Category | Passed |
|---|---:|
| API Health | 8 |
| Password and JWT Security | 11 |
| Authentication | 12 |
| Authorization | 15 |
| Document Utilities and Endpoint Protection | 16 |
| RAG Request Validation and SSE | 19 |
| Citation Validation | 25 |
| Total | 106 |

### Test Results

- Automated tests passed: 106
- Failed tests: 0
- Manual functional checks reported: 128
- Backend statement coverage: 52%
- Covered statements: 765
- Total statements: 1,477
- Recorded test execution time: 13.29 seconds
- Deprecation warnings: 1

### Run Tests

```powershell
cd backend
uv run pytest tests -v
```

### Generate Coverage Report

```powershell
uv run pytest tests -v --cov=backend --cov-report=term-missing --cov-report=html
```

Open the HTML report:

```powershell
Start-Process .\htmlcov\index.html
```

## Security Considerations

- Passwords are stored using Argon2 hashing.
- JWT tokens include expiration timestamps.
- Administrative operations require administrator access.
- Document queries are scoped to organizations.
- Conversation queries are scoped to organizations and users.
- Sensitive environment files are excluded from Git.
- Uploaded documents are excluded from Git.
- Local application services use loopback addresses.
- CORS is restricted to configured frontend origins.
- Citation identifiers are validated against retrieved sources.

## Current Limitations

This project is a locally hosted portfolio MVP rather
than a production-certified enterprise service.

- Application-level tenant isolation without database RLS.
- No individual document-level access control lists.
- No public cloud deployment or HTTPS configuration.
- JWT tokens are stored in browser local storage.
- No distributed rate limiting or token revocation.
- No OCR support for scanned documents.
- No website ingestion.
- Conversation history is persisted, but previous messages
  are not included in multi-turn AI reasoning.
- Citation validation verifies source identifiers, not
  factual entailment or complete hallucination prevention.
- Local AI answer quality depends on the selected model.
- No large-scale performance or load-testing benchmarks.
- Automated tests do not comprehensively cover database
  integration or AI retrieval accuracy.
- Database initialization uses SQLAlchemy table creation.
- Windows-specific startup and shutdown automation.
- Clean-machine installation and reboot recovery have
  not been independently verified.

## Future Improvements

- Hybrid keyword and vector search
- Cross-encoder reranking
- Advanced document permissions
- PostgreSQL row-level security
- Multi-turn conversational memory
- Background document processing
- Redis and task queues
- OCR and website ingestion
- Automated RAG quality evaluation
- Expanded database integration testing
- Higher automated test coverage
- Alembic database migrations
- Docker-based deployment
- CI/CD with GitHub Actions
- Production observability and monitoring

## Project Highlights

- Full-stack AI application with a modular backend.
- Local AI inference without paid API dependencies.
- PostgreSQL vector similarity search with HNSW indexing.
- Real-time AI response streaming.
- Document citations with PDF page navigation.
- Multi-tenant architecture and role-based authorization.
- Persistent conversation management.
- 106 passing automated backend tests.
- Automated local startup and shutdown.

## Author

Murari Tej

Computer Science Engineering

Built as a full-stack AI engineering portfolio project.
