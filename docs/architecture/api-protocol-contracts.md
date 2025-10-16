# API & Protocol Contracts

## MCP Tool Contracts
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

## REST Endpoints
- `GET /api/libraries` – returns libraries with nested versions and job summaries.
- `GET /api/libraries/{id}` – version timeline and metadata.
- `GET /api/libraries/{id}/errors` – paginated errors grouped by category.
- `GET /api/search?query=&library=&version=&result_count=` – returns top N chunks with metadata.
- `GET /api/metrics` (optional) – exposes Prometheus metrics.

## SSE Contract
- Event name `job_update`; payload fields listed earlier.
- Heartbeat event every 30 seconds (`event: heartbeat`).
- On disconnect, backend removes client from registry.
