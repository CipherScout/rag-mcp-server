# Migration Strategy
- Alembic handles schema migrations. `uv run alembic upgrade head` at startup.
- For breaking changes (e.g., new chunk fields), ensure data migration scripts included; jobs can be reprocessed as needed.
- Store migration history in repo for reproducibility.
