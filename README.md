# Enterprise Knowledge Assistant

An AI-powered enterprise document retrieval and question-answering system built using FastAPI, PostgreSQL, pgvector, LangChain and Ollama.

The application allows users to upload PDF documents and ask natural-language questions. It retrieves relevant information using hybrid search, reranks candidate passages and generates answers grounded in the uploaded documentation.

## Key Features

- **PDF ingestion:** Upload PDF documents with file validation and a 10 MB size limit.
- **Document processing:** Extract text, split documents into chunks and preserve page-level metadata.
- **Semantic search:** Generate embeddings and retrieve semantically relevant passages using pgvector.
- **Keyword search:** Use PostgreSQL full-text search to retrieve keyword-relevant passages.
- **Hybrid retrieval:** Combine semantic and keyword search results using Reciprocal Rank Fusion (RRF).
- **Deduplication:** Remove duplicate retrieved passages.
- **Cross-encoder reranking:** Improve retrieval relevance by reranking candidate passages against the user's question.
- **Grounded answer generation:** Generate answers using retrieved document context.
- **Answer validation:** Reject unsupported answers and return a predefined fallback response.
- **API error handling:** Handle AI service timeouts and database/service availability errors.
- **Automated tests:** Test document upload, health checks and query API behavior.
- **Dockerized API:** Build and run the FastAPI application inside a Docker container.

## Architecture

```mermaid
flowchart TD
    A[Client] --> B[FastAPI]
    B --> C[Document Upload API]
    B --> D[Query API]

    C --> E[PDF Processing]
    E --> F[Text Chunking]
    F --> G[Embedding Generation]
    G --> H[(PostgreSQL + pgvector)]

    D --> I[Query Embedding]
    I --> J[Vector Search]
    D --> K[Keyword Search]
    J --> L[Reciprocal Rank Fusion]
    K --> L
    L --> M[Deduplication]
    M --> N[Cross-Encoder Reranking]
    N --> O[Grounded Answer Generation]
    O --> P[Answer Validation]
    P --> Q[JSON Response]
```

## RAG Workflow

### 1. Document ingestion

1. Accept a PDF through the document upload endpoint.
2. Validate file extension, size and PDF signature.
3. Extract text and split documents into smaller chunks.
4. Generate embeddings for the chunks.
5. Store document metadata, chunks and embeddings in PostgreSQL.

### 2. Hybrid retrieval

When a user submits a question:

1. Generate an embedding for the question.
2. Perform vector similarity search using pgvector.
3. Perform keyword-based retrieval using PostgreSQL full-text search.
4. Combine both result lists using Reciprocal Rank Fusion.
5. Remove duplicate passages.
6. Rerank candidate passages using a cross-encoder.
7. Select the most relevant passages for answer generation.

### 3. Grounded answer generation

1. Pass the question and retrieved passages to the language model.
2. Generate an answer using the available document context.
3. Validate whether the generated answer is supported by that context.
4. Return the answer and source references, or a fallback response when validation fails.

The application is designed to avoid answering questions using unsupported information.

## Technology Stack

| Component | Technology |
| --- | --- |
| Backend API | FastAPI |
| Language | Python 3.13 |
| Database | PostgreSQL |
| Vector search | pgvector |
| Keyword search | PostgreSQL Full-Text Search |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| LLM integration | LangChain |
| Language model | Qwen 2.5 3B |
| Local LLM runtime | Ollama |
| Reranking | Cross-Encoder (`ms-marco-MiniLM-L-6-v2`) |
| PDF processing | pypdf |
| Containerization | Docker |
| Testing | pytest, FastAPI TestClient |

## Project Structure

```text
enterprise-knowledge-assistant/
│
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
│
├── alembic/
├── tests/
├── uploads/
├── .dockerignore
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── docker-compose.yml
├── alembic.ini
├── requirements.txt
└── README.md
```

## Prerequisites

For local development:

- Python 3.13
- PostgreSQL with the pgvector extension
- Ollama installed and running
- Git

For Docker-based API execution:

- Docker Desktop
- A running PostgreSQL/pgvector container
- Ollama accessible from the Docker host

## Setup and Installation

### 1. Clone the repository

```bash
git clone https://github.com/Sanjana13120/enterprise-knowledge-assistant.git

cd enterprise-knowledge-assistant
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a reference.

```env
APP_NAME=Enterprise Knowledge Assistant
APP_ENV=development
DEBUG=true
DATABASE_URL=postgresql+psycopg://eka_user:YOUR_DATABASE_PASSWORD@localhost:5434/enterprise_knowledge_assistant
```

Update the database credentials and connection details to match your PostgreSQL setup.

The example credentials are for local development only. Never commit actual credentials or secret environment files.

### 5. Prepare the database

Ensure PostgreSQL is running and the pgvector extension is available.

Enable the extension:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

Apply database migrations:

```bash
alembic upgrade head
```

### 6. Start Ollama

Ensure Ollama is installed and running.

Pull the configured language model:

```bash
ollama pull qwen2.5:3b
```

### 7. Start the FastAPI application

```bash
uvicorn app.main:app --reload
```

The application will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## Docker Setup

The API can also be built and executed inside Docker.

The current Docker Compose configuration expects an existing PostgreSQL container named `enterprise-knowledge-db`, attached to the external Docker network `eka-network`.

Ensure that PostgreSQL and Ollama are running before starting the API.

### 1. Prepare the environment file

Create a local `.env.docker` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://eka_user:YOUR_DATABASE_PASSWORD@enterprise-knowledge-db:5432/enterprise_knowledge_assistant
OLLAMA_BASE_URL=http://host.docker.internal:11434
```

Replace the placeholder with your actual database password.

This file is excluded from Git and the Docker build context. Never commit it.

### 2. Build and start the API

Create the external Docker network if it does not already exist:

```powershell
docker network create eka-network
```

If it already exists, Docker will report that it exists; no action is needed.

Build and start the API:

```powershell
docker compose up -d --build
```

Check running containers:

```powershell
docker ps
```

### 3. Verify the application

Health endpoint:

`http://127.0.0.1:8000/health`

Swagger documentation:

`http://127.0.0.1:8000/docs`

The API container connects to Ollama running on the host through `host.docker.internal`.

To view API logs:

```powershell
docker logs enterprise-knowledge-api
```

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/health` | Check application health |
| POST | `/documents/upload` | Upload and process a PDF |
| POST | `/query/` | Ask a question against uploaded documents |

### Upload a PDF

Endpoint:

`POST /documents/upload`

Request: multipart/form-data with a `file` field containing a PDF.

Example response:

```json
{
  "message": "PDF uploaded and saved successfully",
  "filename": "sample.pdf",
  "stored_filename": "generated-id.pdf",
  "document_id": 1,
  "total_chunks": 6,
  "total_pages": 3
}
```

### Query documents

Endpoint:

`POST /query/`

Example request:

```json
{
  "question": "What causes API integration timeouts?"
}
```

Example response:

```json
{
  "question": "What causes API integration timeouts?",
  "answer": "Slow downstream processing: The dependent service takes longer than the caller's timeout threshold.",
  "sources": [
    {
      "filename": "enterprise_troubleshooting_sample.pdf",
      "page_number": 1,
      "chunk_id": 19
    }
  ],
  "context_found": true
}
```

When sufficient supporting information cannot be established, the application returns a predefined insufficient-information response instead of presenting an unsupported answer.

`context_found` indicates whether retrieval returned candidate chunks; it does not independently guarantee that the generated answer passed validation.

## Running Tests

Run the automated test suite:

```bash
python -m pytest -v
```

The tests cover:

- Document upload failure cleanup
- Application health check
- Successful document queries
- Queries without relevant documents
- AI service timeout handling
- Service availability error handling

## Design Considerations

**Hybrid retrieval:** Semantic search captures conceptual similarity, while keyword search helps identify exact technical terms. Combining both improves retrieval coverage.

**Reciprocal Rank Fusion:** Combines rankings from different retrieval methods without requiring their raw scores to be directly comparable.

**Cross-encoder reranking:** Evaluates query-passage relevance more directly after initial candidate retrieval.

**Grounded generation:** Restricts answer generation to retrieved documentation and validates the generated response before returning it.

**Separation of concerns:** API endpoints, business logic, database access and data models are organized into separate application layers.

**Containerization:** Docker provides a consistent execution environment for the API and simplifies local deployment.

## Current Scope and Limitations

- Supports PDF document ingestion.
- Uses a locally hosted language model through Ollama.
- Requires PostgreSQL and pgvector to be available.
- Does not currently provide user authentication or role-based access control.
- Retrieval and answer quality depend on document quality and the relevance of retrieved passages.
- Docker Compose currently orchestrates the API and connects to an externally managed PostgreSQL container.

## Project Goal

To demonstrate practical AI-backend engineering through an end-to-end Retrieval-Augmented Generation application, combining backend API development, relational and vector databases, hybrid information retrieval, reranking, grounded LLM-based answer generation and containerized execution.
