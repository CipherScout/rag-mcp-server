# Backend Architecture

## Backend Overview
```mermaid
graph TD
    A[FMC Server (FastMCP)] -->|invoke| B[Job Orchestrator]
    B --> C[Crawl4AI Connector]
    B --> D[Chunking Engine]
    B --> E[Ollama Client]
    B --> F[PostgreSQL + pgvector]
    A --> G[REST/SSE API Layer]
    G --> F
    G --> H[Next.js Frontend]
```

## Component Responsibilities
- **FastMCP server (`server/app.py`):** Registers MCP tools, validates input, enqueues jobs.
- **Job orchestrator:** Handles asynchronous pipelines via `asyncio.TaskGroup`, updates job status table, emits progress through SSE.
- **Crawl4AI connector:** Normalizes URLs, enforces depth, extracts markdown, respects robots.txt.
- **Chunking engine:** LangChain RecursiveCharacterTextSplitter configured to preserve markdown structure (512 tokens, 15% overlap).
- **Embedding client:** Communicates with local Ollama `embeddinggemma:300m` model; batching and retries implemented.
- **Persistence layer:** SQLAlchemy models for libraries, versions, documents, chunks, embeddings, jobs; repository abstractions for services.
- **API layer:** Exposes SSE endpoint and REST endpoints (where needed for UI) for job status, library summaries, error reports.

## Data Flow (Backend)
```mermaid
sequenceDiagram
    participant Client as MCP Client / UI
    participant Server as FastMCP Server
    participant Orchestrator as Job Worker
    participant Crawl as Crawl4AI
    participant Ollama as Ollama
    participant DB as PostgreSQL + pgvector

    Client->>Server: crawl_and_index request
    Server->>DB: Create library/version/job records
    Server->>Orchestrator: Launch async job
    Orchestrator->>Crawl: Fetch markdown content
    Crawl-->>Orchestrator: Page data (markdown + links)
    Orchestrator->>Orchestrator: Deduplicate & chunk
    Orchestrator->>Ollama: Batch embedding requests
    Ollama-->>Orchestrator: Embedding vectors
    Orchestrator->>DB: Persist documents/chunks/embeddings
    Orchestrator->>Server: Push progress update
    Server->>Client: SSE job_update event
```

## Job Processing Strategy
- All jobs stored in `jobs` table with statuses `queued | running | completed | failed`.
- Use `asyncio.TaskGroup` to allow multiple concurrent `crawl` jobs (tunable concurrency; default 3).
- Each job pipeline updates `jobs.progress` JSON (pages_crawled, chunks_generated, embeddings_created) after each stage.
- Error thresholds: jobs marked failed if >50% pages fail or critical dependency unavailable (DB, Ollama).
- Individual URL errors logged in `jobs.error_log` JSON for UI consumption.
- Reprocessing (recrawl) uses existing job parameters from stored metadata.

## Database Schema Summary
- **libraries** `(id UUID PK, name text unique, created_at timestamptz)`
- **library_versions** `(id UUID PK, library_id FK, version text, status enum, url text, crawl_depth int, document_count int, created_at, updated_at, metadata jsonb)`
- **documents** `(id UUID PK, library_version_id FK, url text, url_hash text unique per version, markdown_content text, links jsonb, crawled_at timestamptz, content_hash text)`
- **chunks** `(id UUID PK, document_id FK, chunk_index int, content text, token_count int, created_at)`
- **embeddings** `(id UUID PK, chunk_id FK unique, embedding vector(768), created_at)`
- **jobs** `(id UUID PK, library_version_id FK, status enum, parameters jsonb, progress jsonb, error_log jsonb, created_at, started_at, completed_at)`
- Indices: HNSW on `embeddings.embedding`, B-tree on `documents.url_hash`, partial indexes for job queries.

## External Integrations
- **Crawl4AI** (v0.7.4+): depth-limited crawling, caching (24h TTL), rate-limiting (default 100 ms delay).
- **Ollama**: `embeddinggemma:300m` via configurable base URL; fallback strategy allows host-gateway mapping on Linux.
- **FastAPI SSE**: `sse_starlette` or `fastapi-sse` to stream job progress.
- **Optional**: Prometheus exporters for metrics, structlog for JSON logs, Traefik reverse proxy with TLS.
