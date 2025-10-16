# Performance & Scalability
- Docker Compose on a single host, but architecture allows horizontal scaling by splitting roles if needed (separate Postgres server, external Ollama).
- Tune pgvector HNSW parameters (`m=16`, `ef_construction=64`, `ef_search=64`) for target dataset size (<10M chunks).
- Ensure Ollama host has GPU/CPU capacity for embedding throughput; consider queueing if concurrency becomes high.
- SSE: Batch UI updates to 250 ms intervals to maintain <100 ms visual response per event.
- Provide config for concurrency settings (e.g., max jobs, rate limits) via environment variables.
