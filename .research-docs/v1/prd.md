# RAG MCP Server Product Requirements Document (PRD)

## Goals and Background Context

### Goals

- Deliver a standards-compliant MCP server that enables AI applications to build and query documentation knowledge bases with semantic search capabilities
- Provide a self-hosted, privacy-focused solution that eliminates dependency on external vector database services and associated API costs
- Enable developers to index multiple documentation websites (e.g., Python 3.10, 3.11, 3.12) with version-aware querying and independent lifecycle management
- Implement production-ready crawling with Crawl4AI, semantic chunking (512 tokens, 15% overlap), and embeddings using local Ollama with embeddinggemma:300m
- Support real-time job progress visibility via Server-Sent Events (SSE) for transparent crawling, chunking, and indexing operations
- Achieve sub-500ms p95 latency for semantic search queries on libraries with <10K documents
- Enable zero-friction deployment via Docker Compose with single-command setup completing in under 10 minutes
- Maintain 95%+ job completion rate for crawling and indexing operations with intelligent error handling

### Background Context

AI developers building applications with LLMs face critical challenges accessing up-to-date, domain-specific documentation. Current solutions rely on expensive cloud-based vector databases ($100-500/month), introduce data privacy concerns, and lack standardized integration protocols. With the Model Context Protocol (MCP) gaining rapid adoption following Anthropic's November 2024 launch and OpenAI's March 2025 adoption, there's a critical opportunity to establish standardized tooling for documentation access.

The RAG MCP Server addresses this by providing a self-hosted solution that transforms any documentation website into a queryable knowledge base. Built on proven technologies—Crawl4AI (50k+ GitHub stars) for LLM-optimized web scraping, PostgreSQL with pgvector (28x lower p95 latency than Pinecone in 2025 benchmarks), and EmbeddingGemma (highest-ranked open multilingual model under 500M parameters on MTEB)—the system implements research-backed chunking strategies from Databricks' 2025 RAG guide. The solution targets individual developers and small teams (1-10 people) building AI-powered applications who require privacy control, cost efficiency, and version-specific documentation access without the complexity of building RAG infrastructure from scratch.

### Change Log

| Date | Version | Description | Author |
|------|---------|-------------|---------|
| 2025-10-16 | 1.0 | Initial PRD created from approved project brief v2.0 | PM (John) |

---

## Requirements

### Functional Requirements

**FR1:** The system shall expose a `crawl_and_index` MCP tool that accepts parameters: url (required), library_name (required), version (required), and crawl_depth (optional, default 3), creating a new library and initiating an asynchronous crawl job.

**FR2:** The system shall crawl web pages using Crawl4AI up to the specified depth, extracting markdown content optimized for LLM consumption while respecting robots.txt and implementing rate limiting.

**FR3:** The system shall implement hash-based URL deduplication, preventing redundant crawling and indexing of already-processed pages within the same library and version.

**FR4:** The system shall chunk extracted markdown using a recursive text splitter that respects markdown structure (headings, code blocks, paragraphs) with 512 tokens per chunk and 15% overlap (~75 tokens).

**FR5:** The system shall generate embeddings for each chunk using a local Ollama instance reachable from within containers via a configurable base URL (default `http://host.docker.internal:11434` on Docker Desktop), with Linux deployments mapping the host gateway (for example `extra_hosts: ["host.docker.internal:host-gateway"]`) or supplying the host IP, and shall use the embeddinggemma:300m model.

**FR6:** The system shall store embeddings, chunks, page URL hash, extracted links, and full markdown content in PostgreSQL database with pgvector extension, indexed using HNSW for efficient vector similarity search.

**FR7:** The system shall expose a `recrawl_and_index` MCP tool that accepts parameters: library_name (required), version (required), crawl_depth (optional, default 3), and url (conditionally required for new versions), enabling updates to existing library versions or creation of new versions.

**FR8:** For existing library versions, the `recrawl_and_index` tool shall re-process all existing pages, update embeddings and markdown, and add any newly discovered pages according to crawl depth.

**FR9:** The system shall expose a `prune_library` MCP tool that accepts library_name (required) and version (optional), deleting specified library version(s) and all associated embeddings, chunks, and documents from the database.

**FR10:** The system shall expose a `search_in_knowledge_base` MCP tool that accepts query (required), library (optional), version (optional, requires library), and result_count (optional, default 3), performing semantic search using vector similarity and returning ranked results.

**FR11:** The semantic search shall generate query embeddings using the same embeddinggemma:300m model, perform pgvector similarity search, and rank documents by relevance score.

**FR12:** The system shall expose a `list_libraries` MCP tool that returns all libraries with their versions, crawl job status (queued, indexing, ready, faulted), and metadata including last update timestamp and document count.

**FR13:** The system shall implement asynchronous job processing with persistent job status tracking, storing job parameters (url, crawl_depth, library_name, version) for recrawl capability.

**FR14:** The system shall provide real-time job progress updates via Server-Sent Events (SSE) endpoint, broadcasting crawling progress, chunking status, embedding generation, and indexing completion to connected clients.

**FR15:** The system shall implement error handling for failed URLs with classification: 404/410 (skip silently), 500/502/503/429 (retry 3x with exponential backoff), 403/401 (log warning and check robots.txt), failing jobs only if >50% of pages fail.

**FR16:** The system shall provide a Next.js frontend displaying library list with versions, job status, and real-time progress visualization using Server-Sent Events for automatic updates without polling.

**FR17:** The frontend shall use React Server Components for static content rendering (library list, metadata display) and Client Components for real-time SSE-based job status updates with automatic reconnection.

**FR18:** The system shall store all job parameters against each library to enable recrawling with the same configuration and track crawl history.

**FR19:** The system shall implement two-tier caching: Crawl4AI built-in cache (CacheMode.ENABLED, 24hr TTL) and database-based URL tracking with content hash comparison for change detection.

**FR20:** The system shall support multiple concurrent crawl jobs (minimum 3 simultaneous jobs) with independent progress tracking and resource management.

### Non-Functional Requirements

**NFR1:** The system shall achieve sub-500ms p95 latency for semantic search queries on libraries containing fewer than 10,000 documents.

**NFR2:** The system shall maintain crawling throughput of 10-20 pages per minute while respecting target site rate limits and robots.txt directives.

**NFR3:** The system shall achieve 95%+ job completion rate for crawling and indexing operations under normal operating conditions.

**NFR4:** The system shall support databases containing 1-10 million chunks with optimal performance, with maximum tested capacity of 50 million chunks.

**NFR5:** The system shall require minimum hardware specifications of 16GB RAM and 4-core CPU for deployment, with all services running via Docker Compose.

**NFR6:** The system shall complete initial deployment via `docker compose up` in under 10 minutes, including database initialization, migrations, and service startup.

**NFR7:** The system shall successfully index the official Python 3.12 documentation (1000+ pages) in under 30 minutes as a benchmark performance target.

**NFR8:** The system shall maintain data persistence and zero data loss during normal operations, with job failures being acceptable but indexed data remaining intact.

**NFR9:** The system shall implement input validation for all MCP tool parameters including URL validation, depth limits (max 10), and library name sanitization to prevent injection attacks.

**NFR10:** The system shall operate entirely on local infrastructure with no external network requirements post-installation, except for crawling target documentation sites.

**NFR11:** The system shall use environment variable-based configuration with no hardcoded credentials, supporting secure deployment practices.

**NFR12:** The system shall implement CORS configuration to allow Next.js frontend access to MCP server endpoints while restricting unauthorized access.

**NFR13:** The system shall provide frontend UI responsiveness with <100ms updates via Server-Sent Events when job status changes occur.

**NFR14:** The system shall maintain compatibility with MCP protocol specification (JSON-RPC 2.0) and support both STDIO and HTTP transports as defined by FastMCP framework.

**NFR15:** The system shall store library data with estimates of 1-5GB disk space per large documentation library, with transparent storage usage reporting via the frontend.

**NFR16:** The system shall implement automatic HNSW index optimization ensuring the index fits in PostgreSQL shared memory (shared_buffers) for best query performance.

**NFR17:** The system shall support modern browsers (Chrome, Firefox, Safari, Edge - last 2 versions) for Next.js frontend with responsive design for desktop viewports (1280px+).

**NFR18:** The system shall use UV package manager for Python dependency management, leveraging 10-100x faster resolution and installation compared to pip/poetry.

**NFR19:** The system shall implement database migrations using Alembic (Python-native) with automatic migration execution on server startup.

**NFR20:** The system shall provide comprehensive logging for all crawling operations, errors, and job state transitions to facilitate debugging and monitoring.

---

## User Interface Design Goals

### Overall UX Vision

The frontend provides a simple, transparent monitoring interface for documentation library management and indexing jobs. The design prioritizes clarity and real-time visibility over feature density, enabling developers to quickly understand system state, monitor crawling progress, and troubleshoot issues. The interface adopts a developer-first aesthetic with clean typography, minimal interactions, and focus on data presentation. Users should instantly understand which libraries are ready for querying, which jobs are in progress, and any errors requiring attention.

### Key Interaction Paradigms

- **Real-time Updates Without Refresh:** Server-Sent Events provide automatic, zero-interaction updates to job status, progress indicators, and library states
- **List-First Navigation:** Primary interface is a scannable list of libraries showing versions, status badges, and key metrics at a glance
- **Progressive Disclosure:** Expanding a library reveals detailed information (document count, last crawl date, job history) without navigation
- **Status-Driven UI:** Visual status indicators (color-coded badges: green=ready, blue=indexing, red=faulted, gray=queued) provide instant system health awareness
- **Minimal Forms:** No complex forms in MVP - the MCP server handles all operations; frontend is read-only monitoring

### Core Screens and Views

- **Library Dashboard (Main View):** Displays all libraries as expandable cards/rows showing library name, versions, status badges, document count, and last update timestamp
- **Job Progress View:** Real-time progress bars and logs for active crawling/indexing jobs, showing pages crawled, chunks generated, embeddings created
- **Library Detail View:** Expanded view showing version history, crawl parameters used, error summaries, and action buttons (future: trigger recrawl)
- **Error Report View:** Lists failed URLs categorized by error type (404s, timeouts, access denied) with retry options

### Accessibility

**WCAG AA compliance target** - Ensuring keyboard navigation, proper ARIA labels, sufficient color contrast (4.5:1 minimum), and semantic HTML structure. Status indicators use both color and icons/text to accommodate color blindness.

### Branding

Minimalist developer-focused aesthetic with monospace fonts for technical data (URLs, timestamps, counts), clean sans-serif for UI text. Color palette: neutral grays for backgrounds, semantic colors for status (green/blue/red/yellow), with high contrast for readability. No custom branding required for MVP - focus on functional clarity.

### Target Device and Platforms

**Web Responsive (Desktop-first)** - Optimized for desktop viewports 1280px+ where developers typically work. Responsive down to tablet sizes (768px) but not optimized for mobile. Supports modern browsers: Chrome, Firefox, Safari, Edge (last 2 versions).

---

## Technical Assumptions

### Repository Structure

**Monorepo** - Single repository containing `/server` (Python MCP server + job worker), `/frontend` (Next.js UI), `/migrations` (Alembic Python migrations), `/docker` (Docker Compose configs), and shared `/docs` and `/tests` directories. This structure simplifies development coordination, enables atomic cross-component changes, and shares configuration/documentation naturally.

### Service Architecture

**Monolith with Async Job Processing** - The MCP server is a single FastMCP application exposing JSON-RPC 2.0 tools via STDIO/HTTP transports. Async job processing uses Python asyncio TaskGroup within the same process for crawling operations. PostgreSQL serves as both primary data store and job queue. Next.js frontend is a separate deployable within the same Docker Compose environment but can scale independently. This architecture balances simplicity for single-server deployment (1-10 users) with clear separation of concerns for future scaling.

**Rationale:** Monolithic server reduces operational complexity, eliminates inter-service communication overhead, and simplifies debugging. Async job processing within the server process avoids external queue dependencies (Redis, RabbitMQ) while supporting concurrent operations. Separate frontend deployment enables independent technology choices and optional UI deployment.

### Testing Requirements

**Unit + Integration Testing** - Focus on high-value test coverage:
- **Unit Tests:** Core business logic (chunking algorithms, URL deduplication, embedding generation, search ranking)
- **Integration Tests:** Database operations (pgvector similarity search), Crawl4AI integration, Ollama embedding API calls, MCP tool invocations
- **End-to-End Tests:** Critical user paths (create library → crawl → index → search) using test documentation sites
- **Manual Testing Convenience:** Docker Compose test environment with seed data, curl scripts for MCP tool testing, and test Ollama setup

**Test Framework Stack:** pytest (Python unit/integration), pytest-asyncio (async test support), testcontainers-python (PostgreSQL test containers), Playwright (E2E frontend testing)

**Rationale:** MVP focuses on functional correctness over exhaustive coverage. Unit tests catch logic errors early, integration tests validate external service interactions, E2E tests ensure critical workflows work end-to-end. Manual testing convenience methods enable rapid iteration during development.

### Additional Technical Assumptions and Requests

- **Python 3.12** as the baseline runtime with type hints throughout the codebase for IDE support and runtime validation
- **UV package manager** for Python dependency and environment management (10-100x faster than pip/poetry), replacing traditional virtualenv workflows
- **FastMCP framework** for MCP server implementation - provides decorator-based tool definitions (`@mcp.tool()`), automatic JSON-RPC 2.0 handling, and production-ready transport support
- **Crawl4AI v0.7.4+** with performance optimizations: cache enabled (CacheMode.ENABLED), max 5 concurrent crawl tasks, CSS extraction preferred over LLM-based extraction
- **PostgreSQL 16+** with pgvector extension (0.7.0+), using HNSW indexing for vector similarity search with appropriate m and ef_construction parameters for documentation workload
- **Alembic** for database migrations (Python-native, SQLAlchemy integration) with automatic migration execution on server startup
- **Ollama** installed on host machine (not containerized); containers reach it at `http://host.docker.internal:11434` when using Docker Desktop (macOS, Windows, or Linux), while native Linux Docker Engine deployments add `extra_hosts: ["host.docker.internal:host-gateway"]` (or provide the host IP/`OLLAMA_BASE_URL`) to expose the host gateway; ensure the embeddinggemma:300m model is pre-pulled
- **Next.js 15.5 App Router** with React Server Components for static content and Client Components for SSE-based real-time updates, using TailwindCSS for styling
- **Server-Sent Events (SSE)** for real-time job progress updates using native EventSource API (automatic reconnection), not WebSocket
- **Docker Compose v2** for orchestration with health checks, service dependencies, and volume management for PostgreSQL data persistence
- **Environment-based configuration** using `.env` files (not committed to Git) for database credentials, Ollama URL, and deployment-specific settings
- **pgbouncer or built-in connection pooling** to manage PostgreSQL connections efficiently during concurrent job processing
- **Structured logging** using Python's structlog library with JSON output for machine-readable logs suitable for monitoring tools
- **Git-based versioning** with conventional commits (feat:, fix:, docs:) to enable automated changelog generation
- **Documentation site for deployment** including quick-start guide, architecture diagrams, troubleshooting, and API reference (generated from MCP tool definitions)

---

## Epic List

**Epic 1: Foundation & MCP Server Setup**
*Goal:* Establish project infrastructure, Docker Compose orchestration, database with pgvector, Alembic migrations, and minimal FastMCP server with health check endpoint to validate end-to-end deployment pipeline.

**Epic 2: Core Crawling & Indexing Engine**
*Goal:* Implement the complete crawl-and-index pipeline including Crawl4AI integration, markdown extraction, semantic chunking (512 tokens, 15% overlap), Ollama embedding generation, pgvector storage, and asynchronous job processing with status tracking.

**Epic 3: MCP Tools for Library Management**
*Goal:* Expose all five MCP tools (crawl_and_index, recrawl_and_index, prune_library, search_in_knowledge_base, list_libraries) with full JSON-RPC 2.0 compliance, input validation, error handling, and comprehensive testing.

**Epic 4: Real-Time Job Progress & Frontend UI**
*Goal:* Build Next.js frontend with Server-Sent Events (SSE) for real-time job progress visualization, library dashboard, status monitoring, and error reporting to provide transparent visibility into system operations.

---

## Epic 1: Foundation & MCP Server Setup

**Goal:** Establish the foundational project structure including Python environment with UV, Docker Compose orchestration for PostgreSQL with pgvector extension, Alembic database migrations, and a minimal FastMCP server exposing a health check endpoint. This epic delivers a fully deployable (though feature-minimal) system that validates the entire infrastructure stack and deployment pipeline.

### Story 1.1: Initialize Python Project with UV and Dependencies

**As a** developer,
**I want** a properly initialized Python 3.12 project using UV package manager with core dependencies,
**so that** I have a consistent development environment and can begin implementing the MCP server.

**Acceptance Criteria:**

1. Project initialized with UV (`uv init`) creating `pyproject.toml` with Python 3.12 requirement and project metadata (name: rag-mcp-server, version: 0.1.0)
2. Core dependencies added: fastmcp (latest), crawl4ai (>=0.7.4), ollama-python (for API client), psycopg[binary] (PostgreSQL adapter), pgvector (vector extension support), alembic (migrations), structlog (logging), pydantic (validation)
3. Development dependencies added: pytest, pytest-asyncio, ruff (linting/formatting), mypy (type checking)
4. UV lock file generated and `.python-version` file created specifying Python 3.12
5. Project structure created: `/server` (MCP server code), `/tests` (test files), `/migrations` (Alembic), `README.md` (basic setup instructions)
6. `.gitignore` configured for Python (__pycache__, .env, *.pyc, .mypy_cache, .pytest_cache, uv.lock)

### Story 1.2: Create Docker Compose Configuration with PostgreSQL and pgvector

**As a** developer,
**I want** Docker Compose orchestration for PostgreSQL with pgvector extension,
**so that** I can run the database locally with a single command and have vector search capabilities.

**Acceptance Criteria:**

1. `docker-compose.yml` file created defining PostgreSQL 16+ service with pgvector extension enabled (using postgres:16 with pgvector installed or timescale/timescaledb-ha image)
2. PostgreSQL service configured with persistent volume for data storage, health check, and environment variables for database credentials (POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB)
3. Port 5432 exposed for local database access and pgvector extension automatically created via init script or Dockerfile
4. `.env.example` file created documenting all required environment variables (DATABASE_URL, OLLAMA_URL, etc.)
5. `docker-compose up -d` successfully starts PostgreSQL container with pgvector extension verified via `SELECT * FROM pg_extension WHERE extname = 'vector';`
6. Documentation added to README.md explaining how to start services, verify pgvector installation, and connect to database

### Story 1.3: Implement Alembic Database Migrations Framework

**As a** developer,
**I want** Alembic configured for database migrations with initial schema for libraries and versions,
**so that** I can manage database schema evolution and have a baseline schema for development.

**Acceptance Criteria:**

1. Alembic initialized in `/migrations` directory with `alembic init` creating `alembic.ini` and `versions/` directory
2. `alembic.ini` configured with SQLAlchemy connection URL from environment variable (DATABASE_URL)
3. Initial migration created defining `libraries` table with columns: id (UUID primary key), name (text, unique), created_at (timestamp), updated_at (timestamp)
4. Initial migration includes `library_versions` table with columns: id (UUID primary key), library_id (UUID foreign key), version (text), status (enum: queued, indexing, ready, faulted), url (text), crawl_depth (integer), document_count (integer), created_at, updated_at
5. Unique constraint on (library_id, version) to prevent duplicate versions per library
6. `alembic upgrade head` successfully creates tables in PostgreSQL and `alembic downgrade -1` successfully removes them
7. Python script created in `/server` to run migrations automatically on server startup (before FastMCP server starts)

### Story 1.4: Create Minimal FastMCP Server with Health Check Endpoint

**As a** developer,
**I want** a minimal FastMCP server with health check tool to validate MCP protocol compliance,
**so that** I can verify the MCP server framework is correctly configured and responding to tool invocations.

**Acceptance Criteria:**

1. FastMCP server created in `/server/main.py` with `@mcp.tool()` decorator defining a `health_check` tool
2. `health_check` tool returns JSON object with status="healthy", timestamp (ISO 8601), database_connected (boolean from database ping), and ollama_accessible (boolean from Ollama API health check at the configured base URL — default `http://host.docker.internal:11434` on Docker Desktop, or the mapped host gateway/overridden `OLLAMA_BASE_URL` on native Linux)
3. Server configured to support both STDIO and HTTP transports as per FastMCP framework
4. Database connection established using SQLAlchemy with connection pooling and environment variable DATABASE_URL
5. Server startup script runs Alembic migrations (`alembic upgrade head`) before starting FastMCP server
6. `python server/main.py` successfully starts server and responds to `health_check` tool invocation with proper JSON-RPC 2.0 format
7. Basic structured logging implemented using structlog with JSON output showing server startup, database connection, and tool invocations

### Story 1.5: Dockerize MCP Server and Create Complete Docker Compose Stack

**As a** developer,
**I want** the MCP server containerized and integrated into Docker Compose,
**so that** I can deploy the entire system with `docker compose up` in a single command.

**Acceptance Criteria:**

1. Dockerfile created for MCP server using Python 3.12 base image, copying project files, installing dependencies with UV, and setting entrypoint to run migrations + start server
2. MCP server service added to `docker-compose.yml` with dependency on PostgreSQL service, environment variables from `.env` file, and access to host Ollama via the configured base URL (default `http://host.docker.internal:11434` on Docker Desktop, plus `extra_hosts: ["host.docker.internal:host-gateway"]` or explicit host IP mapping for native Linux)
3. Docker Compose health checks configured for both PostgreSQL and MCP server services
4. Volume mounts configured for development (code hot-reload) and production (data persistence)
5. `docker compose up` successfully starts all services, runs migrations, and MCP server responds to health_check tool with database_connected=true and ollama_accessible=true (assuming Ollama running on host and reachable via the configured base URL)
6. README.md updated with complete setup instructions including prerequisite (Ollama installation), environment variable configuration, and docker compose commands
7. Verification test documented: invoke health_check tool via MCP client or curl and confirm healthy response

---

## Epic 2: Core Crawling & Indexing Engine

**Goal:** Build the complete crawl-and-index pipeline that takes a URL and crawls documentation pages using Crawl4AI, extracts markdown, chunks content using semantic chunking strategy (512 tokens, 15% overlap), generates embeddings via Ollama embeddinggemma:300m model, and stores all data in PostgreSQL with pgvector. Implement asynchronous job processing with status tracking, URL deduplication, error handling, and two-tier caching for efficient re-crawling.

### Story 2.1: Extend Database Schema for Documents, Chunks, and Embeddings

**As a** developer,
**I want** database tables for documents, chunks, and vector embeddings,
**so that** I can store crawled content and perform semantic search operations.

**Acceptance Criteria:**

1. Alembic migration created adding `documents` table with columns: id (UUID), library_version_id (UUID FK), url_hash (text, indexed), url (text), markdown_content (text), metadata (jsonb for links, title), crawled_at (timestamp), content_hash (text for change detection)
2. Unique constraint on (library_version_id, url_hash) to enforce URL deduplication per library version
3. `chunks` table created with columns: id (UUID), document_id (UUID FK), chunk_index (integer), content (text), token_count (integer), created_at (timestamp)
4. `embeddings` table created with columns: id (UUID), chunk_id (UUID FK one-to-one), embedding (vector(768) - embeddinggemma dimension), created_at (timestamp)
5. HNSW index created on embeddings.embedding column with appropriate parameters (m=16, ef_construction=64 as starting values for documentation workload)
6. `jobs` table created with columns: id (UUID), library_version_id (UUID FK), status (enum: queued, running, completed, failed), parameters (jsonb storing url, crawl_depth), progress (jsonb storing pages_crawled, chunks_generated, embeddings_created), error_log (jsonb), created_at, started_at, completed_at
7. All migrations run successfully and tables verified in PostgreSQL with pgvector extension functions accessible

### Story 2.2: Implement URL Crawling with Crawl4AI and Markdown Extraction

**As a** developer,
**I want** crawling functionality using Crawl4AI that extracts markdown from web pages,
**so that** I can gather documentation content optimized for LLM consumption.

**Acceptance Criteria:**

1. Crawl4AI integrated with AsyncWebCrawler configuration: cache enabled (CacheMode.ENABLED, 24hr TTL), max 5 concurrent tasks, CSS extraction strategy
2. URL crawling function implemented accepting url and max_depth parameters, performing breadth-first crawl, respecting robots.txt, and extracting links from each page
3. Markdown extraction implemented using Crawl4AI's built-in markdown conversion, preserving code blocks, headings, lists, and tables
4. URL normalization and hashing function implemented (SHA256 of normalized URL) for deduplication checks
5. Link extraction implemented to discover child pages, filtering for same-domain links and respecting crawl depth boundaries
6. Rate limiting implemented (configurable delay between requests, default 100ms) to avoid overwhelming target sites
7. Unit tests verify crawling depth limits, URL deduplication, markdown extraction quality, and rate limiting behavior

### Story 2.3: Implement Semantic Chunking with 512 Token Windows and 15% Overlap

**As a** developer,
**I want** markdown content chunked using recursive text splitter respecting document structure,
**so that** I can create semantically coherent chunks optimal for embedding and retrieval.

**Acceptance Criteria:**

1. Recursive text splitter implemented with separators respecting markdown structure: double newlines (paragraphs), headers (#, ##, ###), code block boundaries (```), single newlines
2. Token counting function implemented using tiktoken library with appropriate tokenizer (cl100k_base for general text or model-specific tokenizer)
3. Chunking function configured with 512 token target chunk size and 15% overlap (~75 tokens calculated based on previous chunk)
4. Chunking preserves markdown formatting within chunks and avoids splitting code blocks or tables mid-content when possible
5. Each chunk stored with chunk_index (sequential order), content (markdown text), and token_count (actual measured tokens)
6. Edge case handling: chunks smaller than target size (final chunk, short documents) are preserved; chunks slightly exceeding 512 tokens (up to 600) are allowed if splitting would break semantic units
7. Unit tests verify chunk size distribution, overlap calculation, markdown structure preservation, and handling of edge cases (very short documents, documents with large code blocks)

### Story 2.4: Integrate Ollama for Embedding Generation with embeddinggemma:300m

**As a** developer,
**I want** embedding generation using local Ollama instance with embeddinggemma:300m model,
**so that** I can create vector representations of text chunks for semantic search.

**Acceptance Criteria:**

1. Ollama client configured to use the configurable base URL (default `http://host.docker.internal:11434` on Docker Desktop, with native Linux deployments supplying `host.docker.internal:host-gateway` or explicit host IP) with timeout and retry logic (3 retries with exponential backoff)
2. Embedding generation function implemented accepting text input and returning 768-dimensional vector using embeddinggemma:300m model via Ollama API
3. Batch embedding generation implemented to process multiple chunks efficiently (batch size 10-20 chunks per request to balance latency and throughput)
4. Error handling implemented for Ollama API failures: log error, retry up to 3 times, mark job as failed if persistent failure
5. Embeddings stored in PostgreSQL embeddings table as vector(768) type with proper association to chunk_id
6. Server startup validation checks Ollama accessibility and embeddinggemma:300m model availability, failing fast with clear error message if not accessible
7. Integration tests verify embedding generation, batch processing, error handling, and vector storage in pgvector

### Story 2.5: Implement Asynchronous Job Processing with Status Tracking

**As a** developer,
**I want** asynchronous job processing system that crawls, chunks, embeds, and stores documents,
**so that** I can handle long-running indexing operations without blocking MCP tool responses.

**Acceptance Criteria:**

1. Job worker implemented using Python asyncio TaskGroup managing concurrent crawl jobs (minimum 3 simultaneous jobs supported)
2. Job processing workflow: create job record (status=queued) → update status to running → crawl pages → chunk content → generate embeddings → store in database → update status to completed/failed
3. Progress tracking implemented updating jobs.progress jsonb field with pages_crawled, chunks_generated, embeddings_created counts in real-time
4. URL deduplication implemented: check documents table for existing url_hash before crawling; skip if found within same library_version_id
5. Error logging implemented storing failed URLs with error type, status code, and retry attempts in jobs.error_log jsonb field
6. Job failure logic: individual URL failures don't fail entire job; job marked as failed only if >50% of pages fail or critical error occurs (database connection loss, Ollama unavailable)
7. Database transactions used appropriately: document/chunk/embedding insertion wrapped in transaction per document; job status updates committed immediately for progress visibility
8. Integration tests verify complete job workflow, concurrent job processing, progress tracking, error handling, and transactional integrity

### Story 2.6: Implement Two-Tier Caching and Change Detection

**As a** developer,
**I want** caching and change detection to optimize re-crawling operations,
**so that** I can efficiently update library versions without redundant processing of unchanged pages.

**Acceptance Criteria:**

1. Crawl4AI caching enabled with CacheMode.ENABLED and 24-hour TTL reducing redundant HTTP requests during development and short-interval re-crawls
2. Content hash calculation implemented (MD5 or SHA256 of markdown content) stored in documents.content_hash column
3. Change detection logic: when re-crawling existing library version, fetch existing document by url_hash, compare content_hash, skip chunking/embedding if hash matches
4. Cache statistics tracked in job progress: pages_from_cache, pages_reprocessed, pages_newly_added
5. Force-refresh option available for recrawl operations to bypass cache and re-process all pages (parameter in job configuration)
6. Old chunk and embedding records cleaned up when document is reprocessed (delete orphaned chunks/embeddings before inserting new ones)
7. Integration tests verify cache hit behavior, change detection logic, force-refresh option, and cleanup of old data

---

## Epic 3: MCP Tools for Library Management

**Goal:** Expose all five MCP tools (crawl_and_index, recrawl_and_index, prune_library, search_in_knowledge_base, list_libraries) via FastMCP framework with full JSON-RPC 2.0 compliance, comprehensive input validation using Pydantic models, detailed error handling with user-friendly messages, and thorough unit and integration testing to ensure production readiness and protocol compliance.

### Story 3.1: Implement crawl_and_index MCP Tool

**As an** MCP client user,
**I want** a `crawl_and_index` tool to create new documentation libraries,
**so that** I can index documentation websites for semantic search.

**Acceptance Criteria:**

1. `crawl_and_index` tool defined using `@mcp.tool()` decorator with parameters: url (required, string), library_name (required, string), version (required, string), crawl_depth (optional, integer, default 3, max 10)
2. Pydantic model created for input validation: URL format validation (http/https), library_name sanitization (alphanumeric + spaces + hyphens), version format validation, crawl_depth range check (1-10)
3. Tool implementation: check if library exists (create if not), check if library_version exists (return error if exists - prevent overwriting), create library_version record with status=queued
4. Job created with parameters stored in jobs.parameters jsonb field and job processing initiated asynchronously
5. Tool returns JSON response with success=true, library_id, version_id, job_id, and message indicating indexing has started
6. Error handling: invalid URL returns descriptive error, duplicate library_version returns conflict error, database errors logged and return internal error message
7. Unit tests verify input validation, library/version creation, job initiation, and error scenarios; integration tests verify end-to-end crawl job completion

### Story 3.2: Implement recrawl_and_index MCP Tool

**As an** MCP client user,
**I want** a `recrawl_and_index` tool to update existing libraries or create new versions,
**so that** I can keep documentation up-to-date or index multiple documentation versions.

**Acceptance Criteria:**

1. `recrawl_and_index` tool defined with parameters: library_name (required, string), version (required, string), crawl_depth (optional, integer, default 3), url (conditionally required for new versions, string)
2. Input validation: library_name must reference existing library (return error if not found), version checked against existing library_versions
3. Logic for existing version: retrieve original URL and crawl_depth from previous job parameters if not provided, mark existing documents for reprocessing, create job with status=queued
4. Logic for new version: require url parameter (return error if missing), create new library_version record, create job with provided parameters
5. Reprocessing behavior: existing documents undergo change detection (content hash comparison), new pages discovered during crawl are added, removed pages (404s) are marked as stale but not deleted
6. Tool returns JSON response with success=true, version_id, job_id, is_new_version (boolean), and descriptive message
7. Integration tests verify existing version update with change detection, new version creation, URL/parameter inheritance, and error handling

### Story 3.3: Implement prune_library MCP Tool

**As an** MCP client user,
**I want** a `prune_library` tool to delete library versions,
**so that** I can remove outdated or unnecessary documentation from the knowledge base.

**Acceptance Criteria:**

1. `prune_library` tool defined with parameters: library_name (required, string), version (optional, string)
2. Input validation: library_name must reference existing library (return error if not found), version (if provided) must reference existing library_version
3. Deletion logic when version specified: delete all embeddings → delete all chunks → delete all documents → delete jobs → delete library_version record (cascade delete with proper foreign key constraints)
4. Deletion logic when version not specified: delete all versions for the library following same cascade order, then delete library record itself
5. Tool returns JSON response with success=true, deleted_versions (array of version strings), deleted_document_count, and confirmation message
6. Safety check: require explicit confirmation for library-wide deletion (all versions) via additional confirm_all_versions parameter (boolean, default false)
7. Unit tests verify single version deletion, all versions deletion, safety checks, and cascade delete integrity; integration tests verify complete cleanup with no orphaned records

### Story 3.4: Implement search_in_knowledge_base MCP Tool

**As an** MCP client user,
**I want** a `search_in_knowledge_base` tool to perform semantic search across indexed documentation,
**so that** I can find relevant documentation chunks for my queries.

**Acceptance Criteria:**

1. `search_in_knowledge_base` tool defined with parameters: query (required, string), library (optional, string), version (optional, string, requires library), result_count (optional, integer, default 3, max 20)
2. Input validation: query non-empty, library existence check if provided, version existence check if provided (must belong to specified library)
3. Query embedding generation: send query to Ollama embeddinggemma:300m to get query vector (768 dimensions)
4. Semantic search implementation: use pgvector cosine similarity (`<=>` operator) to find nearest chunks, filter by library_version_id if library/version specified, limit results to result_count
5. Result enrichment: for each matching chunk, retrieve associated document (URL, title), chunk content, similarity score, and chunk position within document
6. Tool returns JSON response with array of results, each containing: document_url, document_title, chunk_content, similarity_score (0-1, higher is better), chunk_index, library_name, version
7. Performance optimization: query uses HNSW index on embeddings table; response time measured and logged; target <500ms p95 for <10K document libraries
8. Integration tests verify search accuracy (known queries should return expected documents), library/version filtering, result_count limits, and performance benchmarks

### Story 3.5: Implement list_libraries MCP Tool

**As an** MCP client user,
**I want** a `list_libraries` tool to view all available libraries and their status,
**so that** I can understand what documentation is indexed and ready for querying.

**Acceptance Criteria:**

1. `list_libraries` tool defined with no required parameters (optional filters can be added in future)
2. Query implementation: retrieve all libraries with nested versions, joining library_versions and aggregating document counts and job statuses
3. Status aggregation: for each library_version, include current status (queued, indexing, ready, faulted), document_count, last_updated timestamp, and most recent job info (if available)
4. Tool returns JSON response with array of libraries, each containing: library_id, library_name, created_at, versions array (each version with: version_id, version, status, document_count, chunk_count, last_crawled, crawl_parameters)
5. Sorting: libraries sorted alphabetically by name, versions sorted by creation date (newest first)
6. Include summary statistics: total_libraries, total_versions, total_documents across all libraries
7. Unit tests verify data aggregation, sorting, and JSON structure; integration tests verify accuracy with mixed library states (some ready, some indexing, some faulted)

### Story 3.6: Comprehensive MCP Tool Testing and Error Handling

**As a** developer,
**I want** comprehensive tests and robust error handling for all MCP tools,
**so that** the MCP server is production-ready and provides helpful error messages.

**Acceptance Criteria:**

1. Unit test suite created covering all five MCP tools with test cases for: valid inputs, invalid inputs (boundary conditions), missing required parameters, database errors (mocked)
2. Integration test suite created with test PostgreSQL database and test Ollama instance, verifying end-to-end tool functionality
3. Error handling standardized: all tools return consistent error format with error_code (string), error_message (user-friendly description), and details (technical info for debugging)
4. Common error codes defined: INVALID_INPUT, NOT_FOUND, CONFLICT, DATABASE_ERROR, EXTERNAL_SERVICE_ERROR (Ollama), INTERNAL_ERROR
5. Input validation errors return helpful messages: "Invalid URL format: must start with http:// or https://", "crawl_depth must be between 1 and 10", etc.
6. Rate limiting considered: track tool invocations per client (if identifiable) and return RATE_LIMIT_EXCEEDED if thresholds breached (future enhancement - document approach)
7. Test coverage target: 80%+ for tool handlers and business logic; pytest-cov integrated and coverage report generated
8. Documentation generated from tool definitions: tool name, description, parameters (types, required/optional, defaults), return schema, error codes

---

## Epic 4: Real-Time Job Progress & Frontend UI

**Goal:** Build a Next.js 15.5 frontend application using App Router with React Server Components for static content and Client Components for real-time updates via Server-Sent Events (SSE). The UI displays the library dashboard with versions, job status monitoring with live progress bars, error reporting with categorized failed URLs, and a clean, developer-focused design using TailwindCSS. Implement FastAPI SSE endpoint on the MCP server to broadcast job status updates.

### Story 4.1: Create FastAPI SSE Endpoint for Job Progress Broadcasting

**As a** developer,
**I want** a Server-Sent Events endpoint in the MCP server that broadcasts job progress updates,
**so that** the frontend can receive real-time updates without polling.

**Acceptance Criteria:**

1. FastAPI router added to MCP server exposing `/api/sse/job-progress` endpoint with SSE response type (`EventSourceResponse` or equivalent)
2. SSE endpoint implementation: maintain list of connected clients, send initial connection confirmation event, keep connection alive with periodic heartbeat (every 30 seconds)
3. Job progress publisher implemented: when job status or progress updates occur (in job worker), publish event to all connected SSE clients
4. SSE event format: `event: job_update\ndata: {JSON payload}\n\n` with payload containing job_id, library_version_id, status, progress (pages_crawled, chunks_generated, embeddings_created), timestamp
5. Connection management: handle client disconnects gracefully, remove from client list, log connection/disconnection events
6. CORS configuration added to allow Next.js frontend origin (configurable via environment variable FRONTEND_URL)
7. Integration tests verify SSE connection establishment, event broadcasting to multiple clients, heartbeat mechanism, and graceful disconnect handling

### Story 4.2: Initialize Next.js 15.5 Frontend with App Router and TailwindCSS

**As a** developer,
**I want** Next.js 15.5 project initialized with App Router and TailwindCSS,
**so that** I have the foundation for building the frontend UI with modern React patterns.

**Acceptance Criteria:**

1. Next.js 15.5 project created in `/frontend` directory using `create-next-app` with TypeScript, App Router, and TailwindCSS enabled
2. Project structure organized: `/app` (routes and layouts), `/components` (reusable UI components), `/lib` (utilities, API clients), `/types` (TypeScript interfaces)
3. TailwindCSS configured with custom theme: monospace font for technical data, semantic colors for status badges (green, blue, red, yellow, gray), high contrast settings
4. Environment variables configured: `NEXT_PUBLIC_MCP_API_URL` for MCP server endpoint, loaded from `.env.local`
5. API client utility created in `/lib/api.ts` for fetching data from MCP server (fetch wrapper with error handling)
6. Root layout created with basic styling, header with project title "RAG MCP Server Dashboard", and footer with version info
7. Development server runs with `npm run dev`, builds successfully with `npm run build`, and serves production build with `npm start`

### Story 4.3: Build Library Dashboard with React Server Components

**As a** user,
**I want** to see a dashboard listing all libraries with versions and status,
**so that** I can quickly understand what documentation is available and its current state.

**Acceptance Criteria:**

1. Library list page created as React Server Component at `/app/page.tsx` fetching library data from `list_libraries` MCP tool via server-side fetch
2. Library data fetched on server during page render, transforming MCP tool response into component props
3. Library card component created displaying: library name, created date, version count, expandable section for version list
4. Version list within each library card shows: version string, status badge (color-coded: green=ready, blue=indexing, red=faulted, gray=queued), document count, last crawled timestamp
5. Status badges implemented as reusable component with icon + text (not just color for accessibility)
6. Responsive grid layout: 1 column mobile (<768px), 2 columns tablet (768-1279px), 3 columns desktop (1280px+)
7. Empty state handled: when no libraries exist, display helpful message with instructions to create first library via MCP client
8. Loading state during server data fetch (Next.js built-in loading.tsx for streaming)
9. Error boundary implemented to catch and display server fetch errors gracefully

### Story 4.4: Implement Real-Time Job Status Client Component with SSE

**As a** user,
**I want** to see real-time progress of active indexing jobs,
**so that** I can monitor crawling operations and understand when libraries will be ready.

**Acceptance Criteria:**

1. Job status Client Component created (`"use client"` directive) in `/components/JobStatusMonitor.tsx` using EventSource API to connect to SSE endpoint
2. SSE connection established on component mount, event listener registered for `job_update` events, connection closed on component unmount
3. Component state manages active jobs map (keyed by job_id) with current status and progress data
4. UI displays list of active jobs (status=running) with: library name + version, progress bar showing percentage complete (based on expected vs actual pages), pages crawled count, chunks generated count, embeddings created count
5. Progress bar implemented with smooth animation, color indicating status (blue for running, green for completed, red for failed)
6. Completed jobs removed from display after 5 seconds with fade-out animation
7. Automatic reconnection logic: if SSE connection drops, retry with exponential backoff (1s, 2s, 4s, max 30s)
8. Error handling: display connection status indicator (connected/disconnected), show error message if SSE endpoint unreachable
9. Integration with library dashboard: job status component embedded in main dashboard layout showing active jobs at top of page

### Story 4.5: Build Error Report View with Failed URL Details

**As a** user,
**I want** to view detailed error reports for failed crawling operations,
**so that** I can understand why certain pages failed and decide on corrective actions.

**Acceptance Criteria:**

1. Error report page created at `/app/library/[id]/errors` accepting library_version_id as route parameter
2. Error data fetched from database (jobs.error_log jsonb field) for the specified library version
3. Failed URLs displayed in categorized sections: 404/410 (Not Found), 403/401 (Access Denied), 500/502/503 (Server Errors), 429 (Rate Limited), Timeout, Other
4. Each failed URL entry shows: full URL, error type, HTTP status code (if available), error message, retry attempt count, timestamp of last attempt
5. Summary statistics displayed at top: total pages attempted, successful pages, failed pages, failure rate percentage
6. Filtering controls: filter by error type (dropdown), search URLs (text input with client-side filtering)
7. Export functionality: "Export to CSV" button downloads error report as CSV file with all fields
8. Back navigation: link back to library dashboard with clear breadcrumb navigation
9. Empty state: if no errors for the library version, display success message "All pages crawled successfully!"

### Story 4.6: Implement Library Detail View with Version History

**As a** user,
**I want** a detailed view of a specific library showing version history and crawl parameters,
**so that** I can understand the full context of a library and its evolution over time.

**Acceptance Criteria:**

1. Library detail page created at `/app/library/[id]` accepting library_id as route parameter, implemented as React Server Component
2. Page displays library metadata: name, creation date, total versions, total documents across all versions
3. Version history table shows all versions with columns: version string, status, document count, chunk count, crawl parameters (URL, depth), last crawled date, actions
4. Crawl parameters displayed as expandable detail: original URL, crawl depth used, date of initial crawl
5. Actions column includes links: "View Errors" (links to error report if job failed), "View Documents" (future feature - placeholder)
6. Version status timeline visualization: simple list with status badges showing progression (queued → indexing → ready/faulted)
7. Document count trends: if multiple versions exist, show simple comparison (e.g., "v3.12 has 15% more documents than v3.11")
8. Responsive layout: table switches to card layout on mobile (<768px) for better readability
9. Navigation: breadcrumb showing "Dashboard > [Library Name]", back button to dashboard

### Story 4.7: Polish UI, Add Loading States, and Implement Final Styling

**As a** user,
**I want** a polished, professional interface with smooth loading states and consistent design,
**so that** the application feels complete and provides a good user experience.

**Acceptance Criteria:**

1. Loading skeletons implemented for Server Components using Next.js `loading.tsx` pattern showing placeholder cards while data fetches
2. Loading spinners added to Client Components during data mutations or SSE reconnection attempts
3. Consistent spacing and typography applied throughout: 16px base font, 1.5 line height, consistent heading hierarchy (h1/h2/h3 with defined sizes)
4. Color scheme finalized: neutral gray background (#f5f5f5), white cards with subtle shadow, semantic status colors consistent across all components
5. Animations added: smooth transitions for expandable sections (200ms ease), fade-in for new job status updates, progress bar fill animation
6. Accessibility improvements: all interactive elements keyboard navigable (tab order), focus indicators visible, ARIA labels on status badges, sufficient color contrast (WCAG AA 4.5:1)
7. Error states styled consistently: error messages in red with icon, warning messages in yellow, success messages in green
8. Responsive design verified on multiple viewports: mobile (375px), tablet (768px), desktop (1280px, 1920px)
9. Dark mode support (optional enhancement): if time permits, add dark mode toggle with system preference detection
10. Final documentation: README.md in `/frontend` with development instructions, build process, environment variables, and deployment notes

---

## Checklist Results Report

### Executive Summary

**Overall PRD Completeness:** 95%
**MVP Scope Appropriateness:** Just Right
**Readiness for Architecture Phase:** Ready
**Most Critical Concerns:** None blocking; minor enhancement opportunities in operational monitoring details

The PRD is comprehensive, well-structured, and backed by extensive research. All requirements are derived from the approved Project Brief v2.0 which underwent thorough technology validation with 40+ research sources. The epic structure follows agile best practices with proper sequencing, and stories are appropriately sized for AI agent execution.

### Category Analysis Table

| Category                         | Status  | Critical Issues                                           |
| -------------------------------- | ------- | --------------------------------------------------------- |
| 1. Problem Definition & Context  | PASS    | None                                                      |
| 2. MVP Scope Definition          | PASS    | None                                                      |
| 3. User Experience Requirements  | PASS    | None                                                      |
| 4. Functional Requirements       | PASS    | None                                                      |
| 5. Non-Functional Requirements   | PASS    | None                                                      |
| 6. Epic & Story Structure        | PASS    | None                                                      |
| 7. Technical Guidance            | PASS    | None                                                      |
| 8. Cross-Functional Requirements | PARTIAL | Monitoring/alerting details could be more explicit (LOW)  |
| 9. Clarity & Communication       | PASS    | None                                                      |

### Key Strengths

- Derived from extensively researched Brief (v2.0, 40+ sources)
- All technology choices validated with 2025 benchmarks
- Clear requirements with measurable success criteria
- Well-structured epics with logical sequencing
- Comprehensive acceptance criteria on all stories
- Appropriate MVP scope balancing value and simplicity

### Top Issues by Priority

#### BLOCKERS
**None identified.** The PRD is complete and ready for architectural design.

#### HIGH
**None identified.** All critical areas are comprehensively addressed.

#### MEDIUM
**None identified.** Documentation is clear and unambiguous throughout.

#### LOW
1. **Enhanced Monitoring Specifications** - While structured logging is specified, explicit monitoring metrics could be documented. Architect can define these during implementation; not blocking.
2. **Visual Diagrams** - The PRD would benefit from sequence diagrams and ERD. Architect should create these as part of architecture docs.

### MVP Scope Assessment

**✅ Appropriately Scoped** - The MVP scope is well-balanced between delivering core value and maintaining simplicity. Timeline of 6-8 weeks with 20-30 hours/week is achievable. No cuts recommended as all features directly support the core use case.

### Technical Readiness

**✅ High Clarity of Technical Constraints** - All technology choices are specified with versions and rationale. Technical risks identified with mitigation strategies. Areas requiring architect investigation are clearly noted (HNSW tuning, connection pooling, monitoring stack selection).

### Final Decision

**✅ READY FOR ARCHITECT**

The PRD and epics are comprehensive, properly structured, and ready for architectural design. No blockers identified. Proceed to architecture phase.

**Confidence Level:** High (95%)

---

## Next Steps

### UX Expert Prompt

Review the RAG MCP Server PRD (docs/prd.md) focusing on Epic 4 stories (Real-Time Job Progress & Frontend UI). Create detailed wireframes and component specifications for:

1. Library Dashboard with expandable cards showing versions and status
2. Real-time Job Status Monitor with SSE-powered progress bars
3. Error Report View with categorized failed URLs
4. Library Detail View with version history

Use the UI Design Goals section as your foundation. Deliver wireframes, component hierarchy (identifying RSC vs Client Components), and detailed interaction specifications to guide developer implementation. Target WCAG AA compliance and desktop-first responsive design (1280px+).

### Architect Prompt

Review the RAG MCP Server PRD (docs/prd.md) and create comprehensive architecture documentation covering:

1. **Database Schema:** Complete ERD with all tables (libraries, library_versions, documents, chunks, embeddings, jobs), indexes (HNSW on embeddings.embedding, unique constraints), foreign key relationships, and Alembic migration strategy
2. **Service Architecture:** Detailed design of FastMCP server structure (module organization, tool handlers, database layer, job worker with asyncio TaskGroup), SSE broadcasting mechanism, and Docker Compose orchestration
3. **Integration Architecture:** Crawl4AI configuration, Ollama API client with retry logic, pgvector similarity search queries, SSE endpoint design for Next.js frontend
4. **Frontend Architecture:** Next.js App Router structure, RSC vs Client Component boundaries, SSE EventSource integration, TailwindCSS theme configuration
5. **Observability Design:** Structured logging approach (structlog), monitoring metrics (Prometheus exporters for job queue depth, search latency, error rates), and operational dashboards

Reference Technical Assumptions section for constraints (Python 3.12, UV, FastMCP, PostgreSQL 16+, Next.js 15.5). Deliver architecture documents following the sharded format (docs/architecture/) per core-config.yaml. Focus on Epic 1-3 implementation details with clear guidance for developers.
