# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**IMPORTANT:** Please always use web search (even when you know about a topic) to find the most relevant and up to date information about a topic (like RAG, chunking, embeddings and so on) or a tool (like ollama, flyway, uv and so on) or a pacakge or technology (like MCP, postgresql and so on). Always follow this rule without failing in all agent personas (like analyst, PM, architect, ux-expert, full stack developer and so on.). **Important: Never overlook or skip this step**

## Project Overview

This is a RAG (Retrieval-Augmented Generation) MCP Server project designed to scrape documentation websites using Crawl4AI and build a searchable knowledge base with semantic search capabilities. The project uses PostgreSQL with pgvector for storing embeddings and Ollama for local LLM/embedding model inference.

**Current Status:** Repository is still in the planning/specification phase; architecture, PRD, and story documents define the upcoming work, but implementation has not started.

## Technology Stack

- **Backend/MCP Server:** Python 3.12
- **Package Management:** uv (https://docs.astral.sh/uv/)
- **Orchestration:** Docker Compose (MCP server + PostgreSQL with pgvector)
- **Database Migrations:** Alembic (Python-native migrations executed via uv)
- **Frontend:** Next.js 15.5 (simple UI for viewing libraries and job progress)
- **LLMs/Embeddings:** Local Ollama (`embeddinggemma:300m` model, accessible at `host.docker.internal:11434` from containers)
- **Web Scraping:** Crawl4AI (https://github.com/unclecode/crawl4ai)

## BMAD-METHOD Framework

This project uses BMAD-METHOD for AI-assisted development with role-based agents. The framework is configured in `.bmad-core/` and provides specialized agents for different development roles.

### Key Configuration

- **Config file:** `.bmad-core/core-config.yaml`
- **Agent definitions:** `.bmad-core/agents/` (also mirrored in `AGENTS.md`)
- **Slash commands:** `.claude/commands/BMad/` (prefix: `/BMad`)
- **Technical docs location:** `docs/`
  - PRD: `docs/prd/` (sharded, v4)
- Architecture: `docs/architecture/` (sharded, v4)
- QA: `docs/qa/`
- Stories: `docs/stories/` (naming convention `[epic].[story_number].story.md`)
- Backend tests are co-located in `server/tests/`; frontend tests in `frontend/__tests__` with Playwright suites under `frontend/playwright/`.

### Available Agents

Reference agents naturally when working on specific areas:

- **dev** - Full Stack Developer (implementation, debugging, refactoring)
- **architect** - System design, architecture docs, API design
- **qa** - Test architecture, quality review, requirements traceability
- **pm** - PRDs, product strategy, roadmaps
- **po** - Backlog management, story refinement, acceptance criteria
- **sm** - Story creation, epic management, agile process
- **ux-expert** - UI/UX design, wireframes, front-end specs
- **analyst** - Market research, competitive analysis, project documentation
- **bmad-orchestrator** - Workflow coordination across agents
- **bmad-master** - Comprehensive expertise, general one-off tasks

### Important BMAD Conventions

- Architecture docs to load: `docs/architecture/coding-standards.md`, `docs/architecture/tech-stack.md`, `docs/architecture/source-tree.md`
- Debug log: `.ai/debug-log.md`
- Epic file pattern: `epic-{n}*.md`

## Core Architecture Concepts

### Libraries

A **library** represents a documentation topic (e.g., "Crew.ai agentic framework", "Python 3.12 docs"). Each library:
- Contains multiple scraped web pages (documents)
- Supports multiple versions (e.g., Python 3.10, 3.11, 3.12)
- Has status: queued, indexing, ready, faulted/error

### Documents

Within each library, documents are:
- Scraped web pages with extracted markdown
- Chunked using strategies from https://community.databricks.com/t5/technical-blog/the-ultimate-guide-to-chunking-strategies-for-rag-applications/ba-p/113089
- Embedded using `embeddinggemma:300m` from local Ollama
- Stored with: embeddings, chunks, URL hash, links, full markdown

### Jobs

Jobs build libraries through these steps:
1. Create/update library metadata (store job parameters)
2. Crawl to specified depth using Crawl4AI
3. Extract markdown, chunk, and generate embeddings for each page
4. Store documents (embeddings, chunks, URL hash, links, markdown)
5. Mark library as ready when complete

**URL Deduplication:** URLs are hashed; already-crawled pages in the same library+version are skipped.

## MCP Server Tools (Planned)

The MCP server will expose these tools:

### 1. `crawl_and_index`
Creates a new library and starts a crawl job.
- **Parameters:**
  - `url` (required): Top-level URL/page
  - `library_name` (required): Library identifier
  - `version` (required): Version identifier
  - `crawl_depth` (optional, default 3): Crawling depth
- **Behavior:** Creates library, crawls pages, chunks, embeds, stores in DB. Shows progress via WebSocket.

### 2. `recrawl_and_index`
Re-crawls an existing library or creates new version.
- **Parameters:**
  - `library_name` (required): Must be existing library
  - `version` (required): If exists, re-indexes; if new, creates new version
  - `crawl_depth` (optional, default 3)
  - `url` (required for new versions, optional for existing)
- **Behavior:** For existing versions, re-indexes all pages and adds newly discovered pages. For new versions, requires URL.

### 3. `prune_library`
Deletes library version(s).
- **Parameters:**
  - `library_name` (required)
  - `version` (optional): If omitted, deletes all versions
- **Behavior:** Removes embeddings and documents from DB.

### 4. `search_in_knowledge_base`
Semantic search across indexed documents.
- **Parameters:**
  - `query` (required): Search query text
  - `library` (optional): Filter to specific library
  - `version` (optional): Filter to specific version (requires library)
  - `result_count` (optional, default 3): Number of top results
- **Behavior:** Uses Ollama embeddings for query, performs semantic search, ranks by relevance.

### 5. `list_libraries`
Lists all libraries with versions and status.
- **Returns:** Library names, versions, status (queued/indexing/ready/faulted)

## Development Commands (Future)

Once implementation begins:

**Python/UV:**
```bash
uv sync              # Install dependencies
uv run <script>      # Run Python scripts
uv add <package>     # Add dependency
```

**Docker:**
```bash
docker compose up -d              # Start services (PostgreSQL, backend, frontend)
docker compose down               # Stop services
docker compose logs -f <service>  # View logs
```

**Database Migrations (Alembic via uv):**
```bash
cd server
uv run alembic upgrade head
uv run alembic downgrade -1
uv run alembic revision --autogenerate -m "message"
```

**Frontend (Next.js via pnpm):**
```bash
cd frontend
pnpm install --frozen-lockfile
pnpm dev        # Development server
pnpm build      # Production build
pnpm lint       # Lint
pnpm test:unit  # Unit tests
```

## Implementation Notes

- PostgreSQL must have pgvector extension installed
- Ollama must be running locally with `embeddinggemma:300m` model available
- From Docker containers, access Ollama at `host.docker.internal:11434`
- WebSocket updates should show real-time crawl/index progress on the frontend
- URL hashing prevents duplicate crawling within same library+version
