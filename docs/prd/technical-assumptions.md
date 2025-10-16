# Technical Assumptions

## Repository Structure

**Monorepo** - Single repository containing `/server` (Python MCP server + job worker and tests under `/server/tests`), `/frontend` (Next.js UI), `/migrations` (Alembic Python migrations), Docker Compose configs at the root, and shared `/docs`. This structure simplifies development coordination, enables atomic cross-component changes, and keeps backend tests co-located with the service code.

## Service Architecture

**Monolith with Async Job Processing** - The MCP server is a single FastMCP application exposing JSON-RPC 2.0 tools via STDIO/HTTP transports. Async job processing uses Python asyncio TaskGroup within the same process for crawling operations. PostgreSQL serves as both primary data store and job queue. Next.js frontend is a separate deployable within the same Docker Compose environment but can scale independently. This architecture balances simplicity for single-server deployment (1-10 users) with clear separation of concerns for future scaling.

**Rationale:** Monolithic server reduces operational complexity, eliminates inter-service communication overhead, and simplifies debugging. Async job processing within the server process avoids external queue dependencies (Redis, RabbitMQ) while supporting concurrent operations. Separate frontend deployment enables independent technology choices and optional UI deployment.

## Testing Requirements

**Unit + Integration Testing** - Focus on high-value test coverage:
- **Unit Tests:** Core business logic (chunking algorithms, URL deduplication, embedding generation, search ranking)
- **Integration Tests:** Database operations (pgvector similarity search), Crawl4AI integration, Ollama embedding API calls, MCP tool invocations
- **End-to-End Tests:** Critical user paths (create library → crawl → index → search) using test documentation sites
- **Manual Testing Convenience:** Docker Compose test environment with seed data, curl scripts for MCP tool testing, and test Ollama setup

**Test Framework Stack:** pytest (Python unit/integration), pytest-asyncio (async test support), testcontainers-python (PostgreSQL test containers), Playwright (E2E frontend testing)

**Rationale:** MVP focuses on functional correctness over exhaustive coverage. Unit tests catch logic errors early, integration tests validate external service interactions, E2E tests ensure critical workflows work end-to-end. Manual testing convenience methods enable rapid iteration during development.

## Additional Technical Assumptions and Requests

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
