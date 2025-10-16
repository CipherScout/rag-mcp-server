# Epic 2: Core Crawling & Indexing Engine

**Goal:** Build the complete crawl-and-index pipeline that takes a URL and crawls documentation pages using Crawl4AI, extracts markdown, chunks content using semantic chunking strategy (512 tokens, 15% overlap), generates embeddings via Ollama embeddinggemma:300m model, and stores all data in PostgreSQL with pgvector. Implement asynchronous job processing with status tracking, URL deduplication, error handling, and two-tier caching for efficient re-crawling.

## Story 2.1: Extend Database Schema for Documents, Chunks, and Embeddings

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

## Story 2.2: Implement URL Crawling with Crawl4AI and Markdown Extraction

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

## Story 2.3: Implement Semantic Chunking with 512 Token Windows and 15% Overlap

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

## Story 2.4: Integrate Ollama for Embedding Generation with embeddinggemma:300m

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

## Story 2.5: Implement Asynchronous Job Processing with Status Tracking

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

## Story 2.6: Implement Two-Tier Caching and Change Detection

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
