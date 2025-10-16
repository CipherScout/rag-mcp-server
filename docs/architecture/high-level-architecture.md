# High Level Architecture

## Technical Summary
RAG MCP Server runs as a Python-based FastMCP application that orchestrates crawl, chunk, embed, and search workflows against a PostgreSQL + pgvector datastore, all deployed via Docker Compose for self-hosted environments. A Next.js 15 App Router frontend consumes Server-Sent Events (SSE) from the backend to deliver real-time job monitoring, while read-only dashboard views surface library state, errors, and search tooling for validation. Integration hinges on a shared API contract and an SSE channel that keeps the UI synchronized without polling, ensuring the PRD’s transparency and sub-500 ms retrieval targets remain feasible. Infrastructure is optimized for on-prem or developer-managed servers, aligning with the brief’s privacy-first positioning and cost control goals.

## Platform and Infrastructure Choice
**Platform:** Self-hosted Docker Compose (Compose v2).  
**Key Services:** FastMCP Python server, PostgreSQL 16 + pgvector, local Ollama runtime, Next.js frontend container, optional Prometheus/Grafana stack, Traefik/NGINX reverse proxy (optional).  
**Deployment Host and Regions:** Single-node deployments (developer workstations, private cloud VM, or bare metal) with region determined by operator; assumption is US-based default with ability to relocate.

> Rationale: PRD demands a self-hosted solution with minimal external dependencies. Docker Compose provides a consistent developer-to-production path. Alternative managed platforms (Vercel, AWS) introduce privacy friction and cost that the target audience wants to avoid.

## Repository Structure
**Monorepo Layout (workspace root `/`):**
```
/frontend        # Next.js 15 App Router UI (pnpm workspace); contains app code, frontend/__tests__, frontend/playwright
/server          # FastMCP Python service with Crawl4AI pipeline; includes server/tests for unit & integration coverage
/migrations      # Alembic migrations for PostgreSQL schema
/docs            # PRD, architecture, specs (including docs/architecture/* references)
/e2e             # Cross-stack Playwright journeys (optional; uses pnpm test target)
/scripts         # Helper scripts invoked via just recipes
justfile         # Developer command runner (build, lint, test, compose)
docker-compose.yml                # Multi-service stack orchestrator
Dockerfile.backend                # FastMCP server image (uv-based build)
Dockerfile.frontend               # Next.js image (pnpm workspace build)
.gitignore                        # Root ignore (with frontend/server-specific .gitignore files in their directories)
```

- Use **uv** for Python dependency management inside `/server`.
- Use **pnpm** within `frontend/` (local `package.json` + `pnpm-workspace.yaml`) for all Node-based tooling (install with `pnpm install --frozen-lockfile`).
- Starter Python metadata (`pyproject.toml`, `uv.lock`) live in `server/` to keep backend packaging isolated.
- Shared config (e.g., `.env.example`, lint configs, `justfile` recipes) lives at repo root for discoverability.

## Core Modules Overview
- **server/app.py**: FastMCP tool registry (`crawl_and_index`, `recrawl_and_index`, `prune_library`, `search_in_knowledge_base`, `list_libraries`, `health_check`).
- **server/jobs/**: Async job orchestrator using `asyncio.TaskGroup`, including pipeline stages (crawl, chunk, embed, persist).
- **server/persistence/**: SQLAlchemy models, repositories, and data access logic for libraries, jobs, documents, chunks, embeddings.
- **server/integrations/crawl4ai.py**: Wrapper around Crawl4AI for depth-limited crawls and markdown extraction.
- **server/integrations/ollama.py**: Client with retry logic talking to configurable base URL (`host.docker.internal` on Docker Desktop, host-gateway mapping on Linux).
- **server/api/sse.py**: FastAPI router providing `/api/sse/job-progress` SSE stream.
- **frontend/app/**: Next.js routes (`/` dashboard, `/library/[id]`, `/library/[id]/errors`, `/search`).
- **frontend/components/**: Status badges, job monitor, library cards, error tables.
- **frontend/lib/api.ts**: Typed client for REST/SSE endpoints.
- **migrations/versions/**: Alembic migration scripts reflecting schema evolution.
