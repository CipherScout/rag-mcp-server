# Epic List

**Epic 1: Foundation & MCP Server Setup**
*Goal:* Establish project infrastructure, Docker Compose orchestration, database with pgvector, Alembic migrations, and minimal FastMCP server with health check endpoint to validate end-to-end deployment pipeline.

**Epic 2: Core Crawling & Indexing Engine**
*Goal:* Implement the complete crawl-and-index pipeline including Crawl4AI integration, markdown extraction, semantic chunking (512 tokens, 15% overlap), Ollama embedding generation, pgvector storage, and asynchronous job processing with status tracking.

**Epic 3: MCP Tools for Library Management**
*Goal:* Expose all five MCP tools (crawl_and_index, recrawl_and_index, prune_library, search_in_knowledge_base, list_libraries) with full JSON-RPC 2.0 compliance, input validation, error handling, and comprehensive testing.

**Epic 4: Real-Time Job Progress & Frontend UI**
*Goal:* Build Next.js frontend with Server-Sent Events (SSE) for real-time job progress visualization, library dashboard, status monitoring, and error reporting to provide transparent visibility into system operations.

---
