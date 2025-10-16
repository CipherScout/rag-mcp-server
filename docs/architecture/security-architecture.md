# Security Architecture
- Restrict Compose network access; expose only necessary ports (frontend 3000, backend 8000 internal).
- Reverse proxy handles TLS termination when exposed publicly; recommend Traefik with automatic Let’s Encrypt in production.
- Authentication: MCP clients authenticate via MCP protocol; UI is read-only; optional basic auth for UI if exposed externally (documented as enhancement).
- Environment variables stored in `.env` files loaded via docker-compose; never committed.
- Database credentials rotated per deployment; `DATABASE_URL` accessible to server container only.
- SSE endpoint rate-limited to prevent DoS; `aiohttp` or FastAPI middlewares can implement basic throttling.
- All logs redact secrets; structlog JSON ensures security events are traceable.
