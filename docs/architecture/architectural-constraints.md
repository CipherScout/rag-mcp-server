# Architectural Constraints
- **Self-hosted requirement:** No reliance on managed vector DBs or embeddings; Ollama must run locally or on same network.
- **Protocol adherence:** MCP tools must maintain JSON-RPC 2.0 compliance to integrate with MCP clients (Claude Desktop, Cursor).
- **Performance targets:** <500 ms p95 search latency on libraries <10K documents; crawl throughput 10–20 pages/min; minimal downtime.
- **Privacy:** No external telemetry or third-party data storage by default.
- **Accessibility:** Frontend must meet WCAG 2.1 AA, using SSE to avoid polling that may degrade performance.
- **Infrastructure simplicity:** Single-command `docker compose up` with optional extras (monitoring, reverse proxy).
