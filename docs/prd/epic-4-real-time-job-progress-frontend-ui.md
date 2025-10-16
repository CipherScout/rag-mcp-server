# Epic 4: Real-Time Job Progress & Frontend UI

**Goal:** Build a Next.js 15.5 frontend application using App Router with React Server Components for static content and Client Components for real-time updates via Server-Sent Events (SSE). The UI displays the library dashboard with versions, job status monitoring with live progress bars, error reporting with categorized failed URLs, and a clean, developer-focused design using TailwindCSS. Implement FastAPI SSE endpoint on the MCP server to broadcast job status updates.

## Story 4.1: Create FastAPI SSE Endpoint for Job Progress Broadcasting

**As a** developer,
**I want** a Server-Sent Events endpoint in the MCP server that broadcasts job progress updates,
**so that** the frontend can receive real-time updates without polling.

**Acceptance Criteria:**

1. FastAPI router added to MCP server exposing `/api/sse/job-progress` endpoint with SSE response type (`EventSourceResponse` or equivalent)
2. SSE endpoint implementation: maintain list of connected clients, send initial connection confirmation event, keep connection alive with periodic heartbeat (every 30 seconds)
3. Job progress publisher implemented: when job status or progress updates occur (in job worker), publish event to all connected SSE clients
4. SSE event format: `event: job_update\ndata: {JSON payload}\n\n` with payload containing job_id, library_version_id, status, progress (pages_crawled, chunks_generated, embeddings_created), timestamp
5. Connection management: handle client disconnects gracefully, remove from client list, log connection/disconnection events
6. CORS configuration added to allow Next.js frontend origin (configurable via environment variable FRONTEND_URL)
7. Integration tests verify SSE connection establishment, event broadcasting to multiple clients, heartbeat mechanism, and graceful disconnect handling

## Story 4.2: Initialize Next.js 15.5 Frontend with App Router and TailwindCSS

**As a** developer,
**I want** Next.js 15.5 project initialized with App Router and TailwindCSS,
**so that** I have the foundation for building the frontend UI with modern React patterns.

**Acceptance Criteria:**

1. Next.js 15.5 project created in `/frontend` directory using `create-next-app` with TypeScript, App Router, and TailwindCSS enabled
2. Project structure organized: `/app` (routes and layouts), `/components` (reusable UI components), `/lib` (utilities, API clients), `/types` (TypeScript interfaces)
3. TailwindCSS configured with custom theme: monospace font for technical data, semantic colors for status badges (green, blue, red, yellow, gray), high contrast settings
4. Environment variables configured: `NEXT_PUBLIC_MCP_API_URL` for MCP server endpoint, loaded from `.env.local`
5. API client utility created in `/lib/api.ts` for fetching data from MCP server (fetch wrapper with error handling)
6. Root layout created with basic styling, header with project title "RAG MCP Server Dashboard", and footer with version info
7. Development server runs with `npm run dev`, builds successfully with `npm run build`, and serves production build with `npm start`

## Story 4.3: Build Library Dashboard with React Server Components

**As a** user,
**I want** to see a dashboard listing all libraries with versions and status,
**so that** I can quickly understand what documentation is available and its current state.

**Acceptance Criteria:**

1. Library list page created as React Server Component at `/app/page.tsx` fetching library data from `list_libraries` MCP tool via server-side fetch
2. Library data fetched on server during page render, transforming MCP tool response into component props
3. Library card component created displaying: library name, created date, version count, expandable section for version list
4. Version list within each library card shows: version string, status badge (color-coded: green=ready, blue=indexing, red=faulted, gray=queued), document count, last crawled timestamp
5. Status badges implemented as reusable component with icon + text (not just color for accessibility)
6. Responsive grid layout: 1 column mobile (<768px), 2 columns tablet (768-1279px), 3 columns desktop (1280px+)
7. Empty state handled: when no libraries exist, display helpful message with instructions to create first library via MCP client
8. Loading state during server data fetch (Next.js built-in loading.tsx for streaming)
9. Error boundary implemented to catch and display server fetch errors gracefully

## Story 4.4: Implement Real-Time Job Status Client Component with SSE

**As a** user,
**I want** to see real-time progress of active indexing jobs,
**so that** I can monitor crawling operations and understand when libraries will be ready.

**Acceptance Criteria:**

1. Job status Client Component created (`"use client"` directive) in `/components/JobStatusMonitor.tsx` using EventSource API to connect to SSE endpoint
2. SSE connection established on component mount, event listener registered for `job_update` events, connection closed on component unmount
3. Component state manages active jobs map (keyed by job_id) with current status and progress data
4. UI displays list of active jobs (status=running) with: library name + version, progress bar showing percentage complete (based on expected vs actual pages), pages crawled count, chunks generated count, embeddings created count
5. Progress bar implemented with smooth animation, color indicating status (blue for running, green for completed, red for failed)
6. Completed jobs removed from display after 5 seconds with fade-out animation
7. Automatic reconnection logic: if SSE connection drops, retry with exponential backoff (1s, 2s, 4s, max 30s)
8. Error handling: display connection status indicator (connected/disconnected), show error message if SSE endpoint unreachable
9. Integration with library dashboard: job status component embedded in main dashboard layout showing active jobs at top of page

## Story 4.5: Build Error Report View with Failed URL Details

**As a** user,
**I want** to view detailed error reports for failed crawling operations,
**so that** I can understand why certain pages failed and decide on corrective actions.

**Acceptance Criteria:**

1. Error report page created at `/app/library/[id]/errors` accepting library_version_id as route parameter
2. Error data fetched from database (jobs.error_log jsonb field) for the specified library version
3. Failed URLs displayed in categorized sections: 404/410 (Not Found), 403/401 (Access Denied), 500/502/503 (Server Errors), 429 (Rate Limited), Timeout, Other
4. Each failed URL entry shows: full URL, error type, HTTP status code (if available), error message, retry attempt count, timestamp of last attempt
5. Summary statistics displayed at top: total pages attempted, successful pages, failed pages, failure rate percentage
6. Filtering controls: filter by error type (dropdown), search URLs (text input with client-side filtering)
7. Export functionality: "Export to CSV" button downloads error report as CSV file with all fields
8. Back navigation: link back to library dashboard with clear breadcrumb navigation
9. Empty state: if no errors for the library version, display success message "All pages crawled successfully!"

## Story 4.6: Implement Library Detail View with Version History

**As a** user,
**I want** a detailed view of a specific library showing version history and crawl parameters,
**so that** I can understand the full context of a library and its evolution over time.

**Acceptance Criteria:**

1. Library detail page created at `/app/library/[id]` accepting library_id as route parameter, implemented as React Server Component
2. Page displays library metadata: name, creation date, total versions, total documents across all versions
3. Version history table shows all versions with columns: version string, status, document count, chunk count, crawl parameters (URL, depth), last crawled date, actions
4. Crawl parameters displayed as expandable detail: original URL, crawl depth used, date of initial crawl
5. Actions column includes links: "View Errors" (links to error report if job failed), "View Documents" (future feature - placeholder)
6. Version status timeline visualization: simple list with status badges showing progression (queued → indexing → ready/faulted)
7. Document count trends: if multiple versions exist, show simple comparison (e.g., "v3.12 has 15% more documents than v3.11")
8. Responsive layout: table switches to card layout on mobile (<768px) for better readability
9. Navigation: breadcrumb showing "Dashboard > [Library Name]", back button to dashboard

## Story 4.7: Polish UI, Add Loading States, and Implement Final Styling

**As a** user,
**I want** a polished, professional interface with smooth loading states and consistent design,
**so that** the application feels complete and provides a good user experience.

**Acceptance Criteria:**

1. Loading skeletons implemented for Server Components using Next.js `loading.tsx` pattern showing placeholder cards while data fetches
2. Loading spinners added to Client Components during data mutations or SSE reconnection attempts
3. Consistent spacing and typography applied throughout: 16px base font, 1.5 line height, consistent heading hierarchy (h1/h2/h3 with defined sizes)
4. Color scheme finalized: neutral gray background (#f5f5f5), white cards with subtle shadow, semantic status colors consistent across all components
5. Animations added: smooth transitions for expandable sections (200ms ease), fade-in for new job status updates, progress bar fill animation
6. Accessibility improvements: all interactive elements keyboard navigable (tab order), focus indicators visible, ARIA labels on status badges, sufficient color contrast (WCAG AA 4.5:1)
7. Error states styled consistently: error messages in red with icon, warning messages in yellow, success messages in green
8. Responsive design verified on multiple viewports: mobile (375px), tablet (768px), desktop (1280px, 1920px)
9. Dark mode support (optional enhancement): if time permits, add dark mode toggle with system preference detection
10. Final documentation: README.md in `/frontend` with development instructions, build process, environment variables, and deployment notes

---
