# Coding Standards
- **Rule 1 – Shared Types:** Define DTOs in `/server/schemas` and generate TypeScript equivalents; never copy-paste shapes.
- **Rule 2 – Config Access:** Wrap environment variable access in `/server/config.py` and `/frontend/lib/config.ts`.
- **Rule 3 – Logging:** Use centralized logger factories; include `job_id` and `library_version_id` in context to trace operations.
- **Rule 4 – SSE Safety:** Debounce UI updates to avoid flooding the DOM; always close EventSource on unmount.
- **Rule 5 – DB Transactions:** Use scoped sessions; wrap per-document persistence in transactions to ensure consistency.

| Element       | Frontend                  | Backend          | Example                 |
|---------------|---------------------------|------------------|-------------------------|
| Components    | PascalCase                | –                | `LibraryCard.tsx`       |
| Hooks         | camelCase with `use`      | –                | `useJobStream.ts`       |
| API Routes    | –                         | kebab-case       | `/api/libraries`        |
| Database Tables | –                       | snake_case       | `library_versions`      |
