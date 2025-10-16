# RAG MCP Server Fullstack Architecture Document

## Introduction
This document outlines the complete fullstack architecture for RAG MCP Server, including backend systems, frontend implementation, and their integration. It serves as the single source of truth for AI-driven development, ensuring consistency across the entire technology stack.

This unified approach combines what would traditionally be separate backend and frontend architecture documents, streamlining the development process for modern fullstack applications where these concerns are increasingly intertwined.

### Starter Template or Existing Project
N/A – greenfield project. Architecture, tooling, and structure follow the PRD and brief; no starter repository is mandated.

### Change Log
| Date       | Version | Description                                 | Author   |
|------------|---------|---------------------------------------------|----------|
| 2025-10-15 | 0.1     | Initial fullstack architecture draft (YOLO) | Winston  |

## High Level Architecture

### Technical Summary
RAG MCP Server runs as a Python-based FastMCP application that orchestrates crawl, chunk, embed, and search workflows against a PostgreSQL + pgvector datastore, all deployed via Docker Compose for self-hosted environments. A Next.js 15 App Router frontend consumes Server-Sent Events (SSE) from the backend to deliver real-time job monitoring, while read-only dashboard views surface library state, errors, and search tooling for validation. Integration hinges on a shared API contract and an SSE channel that keeps the UI synchronized without polling, ensuring the PRD’s transparency and sub-500 ms retrieval targets remain feasible. Infrastructure is optimized for on-prem or developer-managed servers, aligning with the brief’s privacy-first positioning and cost control goals.

### Platform and Infrastructure Choice
**Platform:** Self-hosted Docker Compose (Compose v2).  
**Key Services:** FastMCP Python server, PostgreSQL 16 + pgvector, local Ollama runtime, Next.js frontend container, optional Prometheus/Grafana stack, Traefik/NGINX reverse proxy (optional).  
**Deployment Host and Regions:** Single-node deployments (developer workstations, private cloud VM, or bare metal) with region determined by operator; assumption is US-based default with ability to relocate.

> Rationale: PRD demands a self-hosted solution with minimal external dependencies. Docker Compose provides a consistent developer-to-production path. Alternative managed platforms (Vercel, AWS) introduce privacy friction and cost that the target audience wants to avoid.

### Repository Structure
**Monorepo Layout (workspace root `/`):**
```
/frontend        # Next.js 15 App Router UI (pnpm workspace); contains app code, frontend/__tests__, frontend/playwright
/server          # FastMCP Python service with Crawl4AI pipeline; includes server/tests for unit & integration coverage
/migrations      # Alembic migrations for PostgreSQL schema
/docs            # PRD, architecture, specs (including docs/architecture/* references)
/e2e             # Cross-stack Playwright journeys (optional; uses pnpm test target)
/scripts         # Helper scripts invoked via just recipes
justfile         # Developer command runner (build, lint, test, compose)
docker-compose.yml / Dockerfiles  # Reside in repo root for clarity and self-hosted deployment
```

- Use **uv** for Python dependency management inside `/server`.
- Use **pnpm** workspaces for all Node-based tooling (install with `pnpm install --frozen-lockfile`).
- Shared config (e.g., `.env.example`, lint configs, `justfile` recipes) lives at repo root for discoverability.

### Core Modules Overview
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

## Architectural Constraints
- **Self-hosted requirement:** No reliance on managed vector DBs or embeddings; Ollama must run locally or on same network.
- **Protocol adherence:** MCP tools must maintain JSON-RPC 2.0 compliance to integrate with MCP clients (Claude Desktop, Cursor).
- **Performance targets:** <500 ms p95 search latency on libraries <10K documents; crawl throughput 10–20 pages/min; minimal downtime.
- **Privacy:** No external telemetry or third-party data storage by default.
- **Accessibility:** Frontend must meet WCAG 2.1 AA, using SSE to avoid polling that may degrade performance.
- **Infrastructure simplicity:** Single-command `docker compose up` with optional extras (monitoring, reverse proxy).

## Backend Architecture

### Backend Overview
```mermaid
graph TD
    A[FMC Server (FastMCP)] -->|invoke| B[Job Orchestrator]
    B --> C[Crawl4AI Connector]
    B --> D[Chunking Engine]
    B --> E[Ollama Client]
    B --> F[PostgreSQL + pgvector]
    A --> G[REST/SSE API Layer]
    G --> F
    G --> H[Next.js Frontend]
```

### Component Responsibilities
- **FastMCP server (`server/app.py`):** Registers MCP tools, validates input, enqueues jobs.
- **Job orchestrator:** Handles asynchronous pipelines via `asyncio.TaskGroup`, updates job status table, emits progress through SSE.
- **Crawl4AI connector:** Normalizes URLs, enforces depth, extracts markdown, respects robots.txt.
- **Chunking engine:** LangChain RecursiveCharacterTextSplitter configured to preserve markdown structure (512 tokens, 15% overlap).
- **Embedding client:** Communicates with local Ollama `embeddinggemma:300m` model; batching and retries implemented.
- **Persistence layer:** SQLAlchemy models for libraries, versions, documents, chunks, embeddings, jobs; repository abstractions for services.
- **API layer:** Exposes SSE endpoint and REST endpoints (where needed for UI) for job status, library summaries, error reports.

### Data Flow (Backend)
```mermaid
sequenceDiagram
    participant Client as MCP Client / UI
    participant Server as FastMCP Server
    participant Orchestrator as Job Worker
    participant Crawl as Crawl4AI
    participant Ollama as Ollama
    participant DB as PostgreSQL + pgvector

    Client->>Server: crawl_and_index request
    Server->>DB: Create library/version/job records
    Server->>Orchestrator: Launch async job
    Orchestrator->>Crawl: Fetch markdown content
    Crawl-->>Orchestrator: Page data (markdown + links)
    Orchestrator->>Orchestrator: Deduplicate & chunk
    Orchestrator->>Ollama: Batch embedding requests
    Ollama-->>Orchestrator: Embedding vectors
    Orchestrator->>DB: Persist documents/chunks/embeddings
    Orchestrator->>Server: Push progress update
    Server->>Client: SSE job_update event
```

### Job Processing Strategy
- All jobs stored in `jobs` table with statuses `queued | running | completed | failed`.
- Use `asyncio.TaskGroup` to allow multiple concurrent `crawl` jobs (tunable concurrency; default 3).
- Each job pipeline updates `jobs.progress` JSON (pages_crawled, chunks_generated, embeddings_created) after each stage.
- Error thresholds: jobs marked failed if >50% pages fail or critical dependency unavailable (DB, Ollama).
- Individual URL errors logged in `jobs.error_log` JSON for UI consumption.
- Reprocessing (recrawl) uses existing job parameters from stored metadata.

### Database Schema Summary
- **libraries** `(id UUID PK, name text unique, created_at timestamptz)`
- **library_versions** `(id UUID PK, library_id FK, version text, status enum, url text, crawl_depth int, document_count int, created_at, updated_at, metadata jsonb)`
- **documents** `(id UUID PK, library_version_id FK, url text, url_hash text unique per version, markdown_content text, links jsonb, crawled_at timestamptz, content_hash text)`
- **chunks** `(id UUID PK, document_id FK, chunk_index int, content text, token_count int, created_at)`
- **embeddings** `(id UUID PK, chunk_id FK unique, embedding vector(768), created_at)`
- **jobs** `(id UUID PK, library_version_id FK, status enum, parameters jsonb, progress jsonb, error_log jsonb, created_at, started_at, completed_at)`
- Indices: HNSW on `embeddings.embedding`, B-tree on `documents.url_hash`, partial indexes for job queries.

### External Integrations
- **Crawl4AI** (v0.7.4+): depth-limited crawling, caching (24h TTL), rate-limiting (default 100 ms delay).
- **Ollama**: `embeddinggemma:300m` via configurable base URL; fallback strategy allows host-gateway mapping on Linux.
- **FastAPI SSE**: `sse_starlette` or `fastapi-sse` to stream job progress.
- **Optional**: Prometheus exporters for metrics, structlog for JSON logs, Traefik reverse proxy with TLS.

## Frontend Architecture

### Frontend Overview
- React/Next.js 15 (App Router) with TypeScript.
- TailwindCSS for styling + custom tokens defined in `tailwind.config.ts`.
- React Server Components for dashboard/static content; Client Components for SSE-driven sections.
- State management via Server Components + local client state (no global state library needed for MVP).
- API utilities in `frontend/lib/api.ts`; SSE handled via browser `EventSource`.
- Package management and scripts run via `pnpm` workspaces, surfaced through `just` commands for consistency.

### Component Architecture
- `/app/page.tsx`: Renders dashboard (libraries grid, active jobs).
- `/app/library/[id]/page.tsx`: Library detail view with version timeline.
- `/app/library/[id]/errors/page.tsx`: Error report view.
- `/app/search/page.tsx`: Semantic search validation view.
- `/components/JobMonitor.tsx` (client): Manages SSE subscription, active job cards.
- `/components/LibraryCard.tsx`: Displays per-library summary with status badge.
- `/components/ErrorTable.tsx`: Categorized error list with filtering.
- `/components/SearchResult.tsx`: Semantic search result presentation.
- `/components/Layout.tsx`: Shell layout, navigation, breadcrumbs.
- `/lib/sse.ts`: SSE wrapper with reconnection logic and `aria-live` notifications.

### Data Fetching Strategy
- Server Components fetch initial data via fetch helpers (REST endpoints returning JSON).
- Revalidate data on a short interval or on-demand using Next.js caching controls and SSE push updates to reduce manual refresh.
- SSE events trigger client-side state updates for jobs; React Server Components re-fetch on navigation or after job completion events.

### UI State Management
- Job state: Managed in `JobMonitor.tsx` with React state keyed by job ID, derived from SSE events.
- Libraries list: Hydrated via Server Component fetch; optional `use` hook to shared `getLibraries()` helper.
- Error report filters: Local component state (URL query string sync for shareable links).
- Search history: Stored in local storage or server session depending on privacy requirements (default local to avoid server persistence).

### Routing Strategy
- App Router segments per main feature:
  - `/` (dashboard)
  - `/library/[id]` (detail)
  - `/library/[id]/errors` (error report)
  - `/search` (semantic search)
- Use `generateStaticParams` for incremental static generation if library list is stable; fallback to dynamic rendering due to real-time updates.
- Layout includes breadcrumb component driven by segment metadata.

### Frontend Data Flow
```mermaid
graph TD
    UI[Next.js UI] -->|REST fetch| API[FastMCP REST adapters]
    UI -->|SSE subscribe| SSE[Job Progress Stream]
    API -->|JSON| DB[(PostgreSQL)]
    SSE --> UI
```

### Accessibility & UX Alignment
- SSE live regions (`aria-live="polite"`) for job updates.
- Keyboard navigable cards, table rows, filter controls.
- High-contrast palette consistent with front-end spec; status badges combine color + text/icon.
- Ensure Add Library actions remain out-of-scope for MVP UI (read-only monitoring) to match PRD.

## Integration Between Backend & Frontend

### Shared Contracts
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

### Deployment Topology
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

### CI/CD Strategy
- **CI Pipeline:** GitHub Actions (or similar) running:
  - `pnpm install --frozen-lockfile` + `pnpm lint` via `just lint` (front end)
  - `uv sync` + `uv run ruff check` + `uv run pytest` orchestrated by `just test-backend`
  - Playwright suites (`pnpm exec playwright test` or `just test-e2e`) targeting `/frontend/playwright` and `/e2e`
  - Build Docker images for backend and frontend with `just build-images`
- **CD Strategy:** Publish versioned Docker images; `docker compose pull && docker compose up -d` for deployment. For local dev, `docker compose up --build`.
- Optionally integrate with Release automation (GitHub Releases) to track versioned deployments.

## Data Architecture

### Data Entities
- Library, LibraryVersion, Job, Document, Chunk, Embedding, ErrorEntry.

### ER Diagram (Simplified)
```mermaid
erDiagram
    libraries ||--o{ library_versions : has
    library_versions ||--o{ jobs : produces
    library_versions ||--o{ documents : contains
    documents ||--o{ chunks : yields
    chunks ||--|| embeddings : has

    jobs {
        uuid id
        enum status
        jsonb parameters
        jsonb progress
        jsonb error_log
    }
```

### Schema Design Notes
- `jobs.error_log` stores array of error objects `{ url, status_code, message, retry_count, last_attempt_at }`.
- `documents.links` captures outgoing links for re-crawl discovery.
- `library_versions.metadata` includes initial crawl URL, depth, and operators.
- Use partial indexes on `jobs` for status filtering, B-tree on `documents.url_hash`.

### Data Lifecycle
- Crawling populates `documents`, `chunks`, `embeddings` per version.
- Recrawl updates content hashes; if unchanged, skip embedding regeneration.
- Prune operation cascades deletions across related tables.
- Backups: nightly `pg_dump` recommended; include instructions in ops docs.

## API & Protocol Contracts

### MCP Tool Contracts
```json
{
  "name": "crawl_and_index",
  "description": "Create library and start crawl job",
  "input_schema": {
    "type": "object",
    "properties": {
      "url": { "type": "string", "format": "uri" },
      "library_name": { "type": "string" },
      "version": { "type": "string" },
      "crawl_depth": { "type": "integer", "default": 3, "minimum": 1, "maximum": 10 }
    },
    "required": ["url", "library_name", "version"]
  }
}
```
Similar definitions apply to `recrawl_and_index`, `prune_library`, `search_in_knowledge_base`, `list_libraries`.

### REST Endpoints
- `GET /api/libraries` – returns libraries with nested versions and job summaries.
- `GET /api/libraries/{id}` – version timeline and metadata.
- `GET /api/libraries/{id}/errors` – paginated errors grouped by category.
- `GET /api/search?query=&library=&version=&result_count=` – returns top N chunks with metadata.
- `GET /api/metrics` (optional) – exposes Prometheus metrics.

### SSE Contract
- Event name `job_update`; payload fields listed earlier.
- Heartbeat event every 30 seconds (`event: heartbeat`).
- On disconnect, backend removes client from registry.

## Security Architecture
- Restrict Compose network access; expose only necessary ports (frontend 3000, backend 8000 internal).
- Reverse proxy handles TLS termination when exposed publicly; recommend Traefik with automatic Let’s Encrypt in production.
- Authentication: MCP clients authenticate via MCP protocol; UI is read-only; optional basic auth for UI if exposed externally (documented as enhancement).
- Environment variables stored in `.env` files loaded via docker-compose; never committed.
- Database credentials rotated per deployment; `DATABASE_URL` accessible to server container only.
- SSE endpoint rate-limited to prevent DoS; `aiohttp` or FastAPI middlewares can implement basic throttling.
- All logs redact secrets; structlog JSON ensures security events are traceable.

## Performance & Scalability
- Docker Compose on a single host, but architecture allows horizontal scaling by splitting roles if needed (separate Postgres server, external Ollama).
- Tune pgvector HNSW parameters (`m=16`, `ef_construction=64`, `ef_search=64`) for target dataset size (<10M chunks).
- Ensure Ollama host has GPU/CPU capacity for embedding throughput; consider queueing if concurrency becomes high.
- SSE: Batch UI updates to 250 ms intervals to maintain <100 ms visual response per event.
- Provide config for concurrency settings (e.g., max jobs, rate limits) via environment variables.

## Operational Concerns
- **Logging:** structlog for backend (JSON), Next.js console logging in dev, Vercel-like logging pattern for readability. Aggregate logs if deploying with ELK stack.
- **Backups:** Document `pg_dump` and `pg_restore` scripts in `/scripts`.
- **Health Checks:** `health_check` MCP tool verifies DB and Ollama; Compose healthcheck ensures containers restart if failing.
- **Rollbacks:** Keep previous Docker images tagged; to roll back, redeploy earlier tag via Compose.
- **Disaster Recovery:** Document manual steps to restore database, re-run crawls if necessary.
- **Developer Tooling:** Standardize on `just` commands (`just dev`, `just lint`, `just test`, `just compose-up`) to run local workflows consistently across team members and CI.

## Migration Strategy
- Alembic handles schema migrations. `uv run alembic upgrade head` at startup.
- For breaking changes (e.g., new chunk fields), ensure data migration scripts included; jobs can be reprocessed as needed.
- Store migration history in repo for reproducibility.

## Testing Architecture

### Test Pyramid
```
        ▲
        │  End-to-end (Playwright)
        │─────────────────────────
        │ Integration (pytest + testcontainers)
        │─────────────────────────
        │ Unit (pytest, vitest)
        ▼
```

### Test Organization
**Frontend Tests**
```
/frontend
  /__tests__          # Vitest/Jest unit specs (run via pnpm test:unit)
  /playwright         # UI flows scoped to frontend components (pnpm exec playwright test)
  /__mocks__
```

**Backend Tests**
```
/server/tests
  /unit               # pytest unit suites (uv run pytest tests/unit)
  /integration        # testcontainers-backed integration suites
  conftest.py
```

**E2E Tests**
```
/e2e
  playwright.config.ts
  specs/
    crawl-flow.spec.ts
    search.spec.ts
```

### Test Examples
**Frontend Component Test**
```typescript
import { render, screen } from "@testing-library/react";
import JobCard from "@/components/JobCard";

test("renders progress with status badge", () => {
  render(<JobCard job={{ id: "1", status: "running", progress: 0.42 }} />);
  expect(screen.getByText("42%")).toBeInTheDocument();
  expect(screen.getByRole("status")).toHaveTextContent("Indexing");
});
```

**Backend API Test**
```python
async def test_list_libraries_returns_versions(client, seed_library):
    response = await client.get("/api/libraries")
    assert response.status_code == 200
    data = response.json()
    assert data["libraries"][0]["name"] == seed_library.name
```

**E2E Test**
```typescript
test("library crawl lifecycle", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Python Docs")).toBeVisible();
  await page.getByRole("button", { name: "View Details" }).click();
  await expect(page.getByText("Status: Ready")).toBeVisible();
});
```

## Coding Standards
- **Rule 1 – Shared Types:** Define DTOs in `/server/schemas` and generate TypeScript equivalents; never copy-paste shapes.
- **Rule 2 – Config Access:** Wrap environment variable access in `/server/config.py` and `/frontend/lib/config.ts`.
- **Rule 3 – Logging:** Use centralized logger factories; include `job_id` and `library_version_id` in context to trace operations.
- **Rule 4 – SSE Safety:** Debounce UI updates to avoid flooding the DOM; always close EventSource on unmount.
- **Rule 5 – DB Transactions:** Use scoped sessions; wrap per-document persistence in transactions to ensure consistency.

| Element       | Frontend                  | Backend          | Example                 |
|---------------|---------------------------|------------------|-------------------------|
| Components    | PascalCase                | –                | `LibraryCard.tsx`       |
| Hooks         | camelCase with `use`      | –                | `useJobStream.ts`       |
| API Routes    | –                         | kebab-case       | `/api/libraries`        |
| Database Tables | –                       | snake_case       | `library_versions`      |

## Error Handling Strategy

### Error Flow
```mermaid
sequenceDiagram
    participant UI
    participant API as FastMCP API
    participant Service as Job Service
    participant DB

    UI->>API: Request data / action
    API->>Service: Execute logic
    Service->>DB: Query/update
    DB-->>Service: Result / error
    Service-->>API: Result / domain error
    API-->>UI: Success or ApiError JSON
    UI->>UI: Display toast/banner + log
```

### Frontend Error Handling
```typescript
export function handleApiError(error: ApiError): void {
  console.error("API error", error);
  const { code, message, details } = error.error;
  showToast({
    title: `Request failed (${code})`,
    description: details?.hint ?? message,
    variant: code === "RATE_LIMIT" ? "warning" : "destructive",
  });
}
```

### Backend Error Handling
```python
class ApiError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}

def map_exception(exc: Exception) -> ApiError:
    if isinstance(exc, ApiError):
        return exc
    if isinstance(exc, ValidationError):
        return ApiError("INVALID_INPUT", "Invalid request parameters", {"errors": exc.errors()})
    return ApiError("INTERNAL_ERROR", "Unexpected server error")
```

## Monitoring and Observability
- **Frontend Monitoring:** Use browser Performance APIs + optional Sentry for error tracking (self-hosted Sentry if privacy needed).
- **Backend Monitoring:** Prometheus exporter (`prometheus_fastapi_instrumentator`), logs to JSON, optional Loki.
- **Error Tracking:** Sentry / OpenTelemetry (self-hosted) capturing stack traces for API failures.
- **Performance Monitoring:** Grafana dashboards for job throughput, search latency; Core Web Vitals via `next/script` analytics (opt-in).

**Key Metrics**
- Frontend: Largest Contentful Paint, SSE latency, error occurrences, user interaction timing.
- Backend: Job completion rate, crawl throughput, embedding latency, database query duration, SSE connection count.

## Checklist Results
Checklist pending – run `*execute-checklist architect-checklist` after review if needed.
