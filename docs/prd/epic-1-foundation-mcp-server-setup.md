# Epic 1: Foundation & MCP Server Setup

**Goal:** Establish the foundational project structure including Python environment with UV, Docker Compose orchestration for PostgreSQL with pgvector extension, Alembic database migrations, and a minimal FastMCP server exposing a health check endpoint. This epic delivers a fully deployable (though feature-minimal) system that validates the entire infrastructure stack and deployment pipeline.

## Story 1.1: Initialize Python Project with UV and Dependencies

**As a** developer,
**I want** a properly initialized Python 3.12 project using UV package manager with core dependencies,
**so that** I have a consistent development environment and can begin implementing the MCP server.

**Acceptance Criteria:**

1. Project initialized with UV (`uv init`) creating `pyproject.toml` with Python 3.12 requirement and project metadata (name: rag-mcp-server, version: 0.1.0)
2. Core dependencies added: fastmcp (latest), crawl4ai (>=0.7.4), ollama (Python client, >=0.6.0), psycopg[binary] (PostgreSQL adapter), pgvector (vector extension support), alembic (migrations), structlog (logging), pydantic (validation)
3. Development dependencies added: pytest, pytest-asyncio, ruff (linting/formatting), mypy (type checking)
4. UV lock file generated and `.python-version` file created specifying Python 3.12
5. Project structure created: `/server` (MCP server code with tests under `/server/tests`), `/migrations` (Alembic), `README.md` (basic setup instructions)
6. `.gitignore` configured for Python (__pycache__, .env, *.pyc, .mypy_cache, .pytest_cache, uv.lock)

## Story 1.2: Create Docker Compose Configuration with PostgreSQL and pgvector

**As a** developer,
**I want** Docker Compose orchestration for PostgreSQL with pgvector extension,
**so that** I can run the database locally with a single command and have vector search capabilities.

**Acceptance Criteria:**

1. `docker-compose.yml` file created defining PostgreSQL 16+ service with pgvector extension enabled (using postgres:16 with pgvector installed or timescale/timescaledb-ha image)
2. PostgreSQL service configured with persistent volume for data storage, health check, and environment variables for database credentials (POSTGRES_USER, POSTGRES_PASSWORD, POSTGRES_DB)
3. Port 5432 exposed for local database access and pgvector extension automatically created via init script or Dockerfile
4. `.env.example` file created documenting all required environment variables (DATABASE_URL, OLLAMA_URL, etc.)
5. `docker-compose up -d` successfully starts PostgreSQL container with pgvector extension verified via `SELECT * FROM pg_extension WHERE extname = 'vector';`
6. Documentation added to README.md explaining how to start services, verify pgvector installation, and connect to database

## Story 1.3: Implement Alembic Database Migrations Framework

**As a** developer,
**I want** Alembic configured for database migrations with initial schema for libraries and versions,
**so that** I can manage database schema evolution and have a baseline schema for development.

**Acceptance Criteria:**

1. Alembic initialized in `/migrations` directory with `alembic init` creating `alembic.ini` and `versions/` directory
2. `alembic.ini` configured with SQLAlchemy connection URL from environment variable (DATABASE_URL)
3. Initial migration created defining `libraries` table with columns: id (UUID primary key), name (text, unique), created_at (timestamp), updated_at (timestamp)
4. Initial migration includes `library_versions` table with columns: id (UUID primary key), library_id (UUID foreign key), version (text), status (enum: queued, indexing, ready, faulted), url (text), crawl_depth (integer), document_count (integer), created_at, updated_at
5. Unique constraint on (library_id, version) to prevent duplicate versions per library
6. `alembic upgrade head` successfully creates tables in PostgreSQL and `alembic downgrade -1` successfully removes them
7. Python script created in `/server` to run migrations automatically on server startup (before FastMCP server starts)

## Story 1.4: Create Minimal FastMCP Server with Health Check Endpoint

**As a** developer,
**I want** a minimal FastMCP server with health check tool to validate MCP protocol compliance,
**so that** I can verify the MCP server framework is correctly configured and responding to tool invocations.

**Acceptance Criteria:**

1. FastMCP server created in `/server/main.py` with `@mcp.tool()` decorator defining a `health_check` tool
2. `health_check` tool returns JSON object with status="healthy", timestamp (ISO 8601), database_connected (boolean from database ping), and ollama_accessible (boolean from Ollama API health check at the configured base URL — default `http://host.docker.internal:11434` on Docker Desktop, or the mapped host gateway/overridden `OLLAMA_BASE_URL` on native Linux)
3. Server configured to support both STDIO and HTTP transports as per FastMCP framework
4. Database connection established using SQLAlchemy with connection pooling and environment variable DATABASE_URL
5. Server startup script runs Alembic migrations (`alembic upgrade head`) before starting FastMCP server
6. `python server/main.py` successfully starts server and responds to `health_check` tool invocation with proper JSON-RPC 2.0 format
7. Basic structured logging implemented using structlog with JSON output showing server startup, database connection, and tool invocations

## Story 1.5: Dockerize MCP Server and Create Complete Docker Compose Stack

**As a** developer,
**I want** the MCP server containerized and integrated into Docker Compose,
**so that** I can deploy the entire system with `docker compose up` in a single command.

**Acceptance Criteria:**

1. Dockerfile created for MCP server using Python 3.12 base image, copying project files, installing dependencies with UV, and setting entrypoint to run migrations + start server
2. MCP server service added to `docker-compose.yml` with dependency on PostgreSQL service, environment variables from `.env` file, and access to host Ollama via the configured base URL (default `http://host.docker.internal:11434` on Docker Desktop, plus `extra_hosts: ["host.docker.internal:host-gateway"]` or explicit host IP mapping for native Linux)
3. Docker Compose health checks configured for both PostgreSQL and MCP server services
4. Volume mounts configured for development (code hot-reload) and production (data persistence)
5. `docker compose up` successfully starts all services, runs migrations, and MCP server responds to health_check tool with database_connected=true and ollama_accessible=true (assuming Ollama running on host and reachable via the configured base URL)
6. README.md updated with complete setup instructions including prerequisite (Ollama installation), environment variable configuration, and docker compose commands
7. Verification test documented: invoke health_check tool via MCP client or curl and confirm healthy response

---
