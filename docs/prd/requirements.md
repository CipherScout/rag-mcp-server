# Requirements

## Functional Requirements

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

## Non-Functional Requirements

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
