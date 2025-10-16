# Operational Concerns
- **Logging:** structlog for backend (JSON), Next.js console logging in dev, Vercel-like logging pattern for readability. Aggregate logs if deploying with ELK stack.
- **Backups:** Document `pg_dump` and `pg_restore` scripts in `/scripts`.
- **Health Checks:** `health_check` MCP tool verifies DB and Ollama; Compose healthcheck ensures containers restart if failing.
- **Rollbacks:** Keep previous Docker images tagged; to roll back, redeploy earlier tag via Compose.
- **Disaster Recovery:** Document manual steps to restore database, re-run crawls if necessary.
- **Developer Tooling:** Standardize on `just` commands (`just dev`, `just lint`, `just test`, `just compose-up`) to run local workflows consistently across team members and CI.
- **Dependency Locking:** Do not create placeholder `uv.lock` files; generate and update the backend lockfile with `uv lock` (expects schema fields like `version`) whenever `pyproject.toml` changes, ensuring `uv run`/`uv sync` succeed.
