# RAG MCP Server – Source Tree Overview

```
/
├── docs/
│   ├── prd.md
│   ├── prd/                     # Sharded PRD sections
│   ├── architecture.md
│   └── architecture/            # Sharded architecture sections (this folder)
├── frontend/                     # Next.js 15 App Router UI (pnpm workspace)
│   ├── app/                     # Route segments (dashboard, library detail, errors, search)
│   ├── components/              # Reusable UI components (status badges, job monitor, tables)
│   ├── lib/                     # API/SSE helpers, config, shared utilities
│   ├── __tests__/               # Unit/component specs (Vitest/Jest)
│   └── playwright/              # UI-focused Playwright specs
├── server/                      # FastMCP Python service
│   ├── app.py                   # MCP tool registration and FastAPI wiring
│   ├── config.py                # Environment + runtime configuration
│   ├── jobs/                    # Async job orchestration (crawl → chunk → embed → persist)
│   ├── integrations/            # Crawl4AI wrapper, Ollama client, external APIs
│   ├── persistence/             # SQLAlchemy models, repositories, migration helpers
│   └── tests/                   # Pytest suites (unit + integration with testcontainers)
├── migrations/                  # Alembic environment and version scripts
├── e2e/                         # Cross-stack Playwright journeys (spawned via pnpm/just)
├── scripts/                     # Helper scripts invoked via just recipes (seed, smoke, backup)
├── docker-compose.yml           # Compose stack (PostgreSQL, backend, frontend, optional extras)
├── Dockerfile.backend           # FastMCP/uv image definition
├── Dockerfile.frontend          # Next.js/pnpm image definition
├── justfile                     # Canonical developer commands (dev, lint, test, compose-up, build)
├── .gitignore                   # Root ignore list (frontend/.gitignore & server/.gitignore scoped per platform)
├── frontend/
│   ├── package.json             # pnpm workspace manifest
│   └── pnpm-workspace.yaml      # workspace scope (frontend)
└── server/
    ├── pyproject.toml           # uv/pyproject metadata
    └── uv.lock                  # uv lockfile
```

Keep frontend and backend tests co-located with their implementation to match language-specific tooling. Shared assets (docs, scripts, E2E specs) live at the root for easy access by automation and `just` recipes.
