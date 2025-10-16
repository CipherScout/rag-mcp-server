# Frontend Architecture

## Frontend Overview
- React/Next.js 15 (App Router) with TypeScript.
- TailwindCSS for styling + custom tokens defined in `tailwind.config.ts`.
- React Server Components for dashboard/static content; Client Components for SSE-driven sections.
- State management via Server Components + local client state (no global state library needed for MVP).
- API utilities in `frontend/lib/api.ts`; SSE handled via browser `EventSource`.
- Package management and scripts run via the `pnpm` workspace inside `frontend/` (invoked through `just` commands for consistency).

## Component Architecture
- `/app/page.tsx`: Renders dashboard (libraries grid, active jobs).
- `/app/library/[id]/page.tsx`: Library detail view with version timeline.
- `/app/library/[id]/errors/page.tsx`: Error report view.
- `/app/search/page.tsx`: Semantic search validation view.
- `/components/JobMonitor.tsx` (client): Manages SSE subscription, active job cards.
- `/components/LibraryCard.tsx`: Displays per-library summary with status badge.
- `/components/ErrorTable.tsx`: Categorized error list with filtering.
- `/components/SearchResult.tsx`: Semantic search result presentation.
- `/components/Layout.tsx`: Shell layout, navigation, breadcrumbs.
- `/lib/sse.ts`: SSE wrapper with reconnection logic and `aria-live` notifications.

## Data Fetching Strategy
- Server Components fetch initial data via fetch helpers (REST endpoints returning JSON).
- Revalidate data on a short interval or on-demand using Next.js caching controls and SSE push updates to reduce manual refresh.
- SSE events trigger client-side state updates for jobs; React Server Components re-fetch on navigation or after job completion events.

## UI State Management
- Job state: Managed in `JobMonitor.tsx` with React state keyed by job ID, derived from SSE events.
- Libraries list: Hydrated via Server Component fetch; optional `use` hook to shared `getLibraries()` helper.
- Error report filters: Local component state (URL query string sync for shareable links).
- Search history: Stored in local storage or server session depending on privacy requirements (default local to avoid server persistence).

## Routing Strategy
- App Router segments per main feature:
  - `/` (dashboard)
  - `/library/[id]` (detail)
  - `/library/[id]/errors` (error report)
  - `/search` (semantic search)
- Use `generateStaticParams` for incremental static generation if library list is stable; fallback to dynamic rendering due to real-time updates.
- Layout includes breadcrumb component driven by segment metadata.

## Frontend Data Flow
```mermaid
graph TD
    UI[Next.js UI] -->|REST fetch| API[FastMCP REST adapters]
    UI -->|SSE subscribe| SSE[Job Progress Stream]
    API -->|JSON| DB[(PostgreSQL)]
    SSE --> UI
```

## Accessibility & UX Alignment
- SSE live regions (`aria-live="polite"`) for job updates.
- Keyboard navigable cards, table rows, filter controls.
- High-contrast palette consistent with front-end spec; status badges combine color + text/icon.
- Ensure Add Library actions remain out-of-scope for MVP UI (read-only monitoring) to match PRD.
