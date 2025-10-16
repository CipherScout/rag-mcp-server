# Integration Between Backend & Frontend

## Shared Contracts
- REST endpoints (fastapi) provide:
  - `GET /api/libraries` → list libraries + versions + last job summaries.
  - `GET /api/libraries/{id}` → library detail + versions.
  - `GET /api/libraries/{id}/errors` → job error log (paginated).
  - `GET /api/search` → semantic search results with query, library, version filters.
  - `GET /api/health` → health check (used by UI if needed).
- SSE endpoint `GET /api/sse/job-progress` broadcasts:
  ```json
  {
    "event": "job_update",
    "data": {
      "job_id": "uuid",
      "library_version_id": "uuid",
      "status": "running",
      "progress": { "pages_crawled": 120, "chunks_generated": 340, "embeddings_created": 310 },
      "timestamp": "2025-10-15T19:50:00Z"
    }
  }
  ```
- Frontend uses shared TypeScript definitions generated from Pydantic models (via `datamodel-codegen` or manual sync).

## Deployment Topology
```mermaid
graph LR
    subgraph Host Machine
        Traefik[(Reverse Proxy)]
        Compose[Docker Compose Network]
        pg[PostgreSQL+pgvector]
        backend[FastMCP Server]
        frontend[Next.js Frontend]
    end
    subgraph External
        user[Developer Browser]
        ollama[Ollama Host]
    end
    user -->|HTTPS| Traefik --> frontend
    frontend --> backend
    backend --> pg
    backend -->|HTTP| ollama
```

## CI/CD Strategy
- **CI Pipeline:** GitHub Actions (or similar) running:
  - `pnpm install --frozen-lockfile` + `pnpm lint` (front end) executed via `just lint`
  - `uv sync` + `uv run ruff check` + `uv run pytest` wrapped by `just test-server`
  - Playwright suites (`pnpm exec playwright test` or `just test-frontend` / `just test-e2e`) targeting `/frontend/playwright` and `/e2e`
  - Build Docker images for backend and frontend with `just build-server` / `just build-frontend`
- **CD Strategy:** Publish versioned Docker images; `docker compose pull && docker compose up -d` for deployment. For local dev, `docker compose up --build`.
- Optionally integrate with Release automation (GitHub Releases) to track versioned deployments.
