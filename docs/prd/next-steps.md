# Next Steps

## UX Expert Prompt

Review the RAG MCP Server PRD (docs/prd.md) focusing on Epic 4 stories (Real-Time Job Progress & Frontend UI). Create detailed wireframes and component specifications for:

1. Library Dashboard with expandable cards showing versions and status
2. Real-time Job Status Monitor with SSE-powered progress bars
3. Error Report View with categorized failed URLs
4. Library Detail View with version history

Use the UI Design Goals section as your foundation. Deliver wireframes, component hierarchy (identifying RSC vs Client Components), and detailed interaction specifications to guide developer implementation. Target WCAG AA compliance and desktop-first responsive design (1280px+).

## Architect Prompt

Review the RAG MCP Server PRD (docs/prd.md) and create comprehensive architecture documentation covering:

1. **Database Schema:** Complete ERD with all tables (libraries, library_versions, documents, chunks, embeddings, jobs), indexes (HNSW on embeddings.embedding, unique constraints), foreign key relationships, and Alembic migration strategy
2. **Service Architecture:** Detailed design of FastMCP server structure (module organization, tool handlers, database layer, job worker with asyncio TaskGroup), SSE broadcasting mechanism, and Docker Compose orchestration
3. **Integration Architecture:** Crawl4AI configuration, Ollama API client with retry logic, pgvector similarity search queries, SSE endpoint design for Next.js frontend
4. **Frontend Architecture:** Next.js App Router structure, RSC vs Client Component boundaries, SSE EventSource integration, TailwindCSS theme configuration
5. **Observability Design:** Structured logging approach (structlog), monitoring metrics (Prometheus exporters for job queue depth, search latency, error rates), and operational dashboards

Reference Technical Assumptions section for constraints (Python 3.12, UV, FastMCP, PostgreSQL 16+, Next.js 15.5). Deliver architecture documents following the sharded format (docs/architecture/) per core-config.yaml. Focus on Epic 1-3 implementation details with clear guidance for developers.
