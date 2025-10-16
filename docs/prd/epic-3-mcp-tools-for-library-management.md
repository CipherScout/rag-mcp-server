# Epic 3: MCP Tools for Library Management

**Goal:** Expose all five MCP tools (crawl_and_index, recrawl_and_index, prune_library, search_in_knowledge_base, list_libraries) via FastMCP framework with full JSON-RPC 2.0 compliance, comprehensive input validation using Pydantic models, detailed error handling with user-friendly messages, and thorough unit and integration testing to ensure production readiness and protocol compliance.

## Story 3.1: Implement crawl_and_index MCP Tool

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

## Story 3.2: Implement recrawl_and_index MCP Tool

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

## Story 3.3: Implement prune_library MCP Tool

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

## Story 3.4: Implement search_in_knowledge_base MCP Tool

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

## Story 3.5: Implement list_libraries MCP Tool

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

## Story 3.6: Comprehensive MCP Tool Testing and Error Handling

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
