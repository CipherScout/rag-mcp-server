# RAG MCP Server – Technology Stack

## Backend
- **Language & Runtime:** Python 3.12 managed with `uv`
- **Framework:** FastMCP for MCP tool definitions and transport handling
- **Job Execution:** Native `asyncio` with `TaskGroup` coordinating crawl → chunk → embed pipelines
- **Web Crawling:** Crawl4AI v0.7.4+ (markdown extraction, caching, rate limiting)
- **Chunking:** LangChain RecursiveCharacterTextSplitter (512 tokens, 15 % overlap)
- **Embeddings:** Ollama `embeddinggemma:300m` served from host-accessible runtime (Python client dependency: `ollama>=0.6.0`)
- **Database:** PostgreSQL 16 with `pgvector` extension (HNSW indexes for similarity search)
- **Migrations:** Alembic, auto-run via startup hook
- **Logging:** structlog with JSON formatting

## Frontend
- **Framework:** Next.js 15 App Router with React Server Components
- **Language:** TypeScript (strict mode)
- **Styling:** TailwindCSS + custom tokens
- **Real-Time Updates:** Native `EventSource` consuming FastAPI SSE stream
- **Testing:** Vitest/Jest for units, Playwright for UI/e2e, all executed via `pnpm`
- **Package Manager:** `pnpm` workspace scoped to `frontend/` (local `package.json` + `pnpm-workspace.yaml`) surfaced through `just` recipes

## Tooling & Infrastructure
- **Containerization:** Docker Compose v2 orchestrating PostgreSQL, FastMCP server, Next.js frontend with dedicated root Dockerfiles (`Dockerfile.backend`, `Dockerfile.frontend`)
- **Command Runner:** `just` (root `justfile` encapsulates lint/test/build workflows)
- **CI/CD:** GitHub Actions (lint, test, Playwright, Docker image builds)
- **Monitoring (optional):** Prometheus + Grafana stack, Sentry (self-hosted) for error tracking
- **Reverse Proxy (optional):** Traefik or NGINX for TLS termination and routing

These choices mirror the PRD requirements: privacy-preserving self-hosting, sub-500 ms semantic search latency, real-time job visibility, and developer-first ergonomics.
