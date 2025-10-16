# Data Architecture

## Data Entities
- Library, LibraryVersion, Job, Document, Chunk, Embedding, ErrorEntry.

## ER Diagram (Simplified)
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

## Schema Design Notes
- `jobs.error_log` stores array of error objects `{ url, status_code, message, retry_count, last_attempt_at }`.
- `documents.links` captures outgoing links for re-crawl discovery.
- `library_versions.metadata` includes initial crawl URL, depth, and operators.
- Use partial indexes on `jobs` for status filtering, B-tree on `documents.url_hash`.

## Data Lifecycle
- Crawling populates `documents`, `chunks`, `embeddings` per version.
- Recrawl updates content hashes; if unchanged, skip embedding regeneration.
- Prune operation cascades deletions across related tables.
- Backups: nightly `pg_dump` recommended; include instructions in ops docs.
