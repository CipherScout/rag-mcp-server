# RAG MCP Server UI/UX Specification

## Introduction
This document defines the user experience goals, information architecture, user flows, and visual design specifications for the RAG MCP Server interface. It anchors the product’s monitoring-first vision—enabling developers to stand up a local documentation index, observe crawl progress in real time, and trust search results—while giving frontend and design teams a cohesive reference for implementation decisions.

### Overall UX Goals & Principles

#### Target User Personas
- **Independent AI Developer:** Works solo on agents or prototypes, wants a frictionless crawl-to-search path with minimal configuration and dependable feedback.
- **Startup AI Team Lead:** Oversees several concurrent libraries, prioritizes situational awareness across jobs, quick surfacing of failures, and confidence that the platform scales with new documentation drops.
- **Platform Integrations Engineer:** Embeds the server inside larger workflows, needs protocol clarity, predictable status signals, and diagnostic depth when something misbehaves.

#### Usability Goals
- “Create library → monitor crawl → verify search” can be completed within 10 minutes on a clean install.
- Dashboards stay scannable with 10+ libraries and multiple active jobs, maintaining a status-at-a-glance mental model.
- Error states (failed URLs, stalled jobs, schema issues) communicate cause, severity, and next steps without consulting raw logs.
- Search feedback (response time, relevance snippets) reassures users that semantic retrieval meets the sub-500 ms p95 latency objective.

#### Design Principles
1. **Operational Clarity First** – Primary screens immediately answer “what is happening right now?” before offering deeper drill-downs.
2. **Progressive Confidence Building** – Reinforce the journey from first crawl through successful search with checkpoints, microcopy, and inline validation.
3. **Accessibility by Default** – WCAG 2.1 AA alignment on contrast, focus order, keyboard interactions, and semantic status cues.
4. **Calibrated Minimalism** – Present dense operational data with restrained styling that matches developer tooling aesthetics.
5. **Explainable Errors** – Every anomaly provides context, impact, and recommended remediation to reduce support escalations.

### Change Log
| Date       | Version | Description                                  | Author       |
|------------|---------|----------------------------------------------|--------------|
| 2025-10-15 | 0.1     | Initial UI/UX specification (YOLO draft)     | Sally (UX)   |

## Information Architecture (IA)

### Site Map / Screen Inventory
```mermaid
graph TD
    A[Dashboard] --> B[Active Job Monitor]
    A --> C[Library Detail]
    A --> D[Semantic Search]
    C --> C1[Version Timeline]
    C --> C2[Crawl Parameters]
    C --> C3[Error Summary]
    C3 --> E[Error Report]
    B --> F[Job History Log]
    B --> G[Live Metrics]
    D --> H[Result Detail Drawer]
```

### Navigation Structure
**Primary Navigation:** Persistent left rail with “Dashboard”, “Search”, and “Settings” (future) entries; dashboard is the home landing view.  
**Secondary Navigation:** Contextual tabs within Library Detail for “Overview”, “Versions”, and “Errors”. Active job monitor appears as a pinned panel atop the dashboard rather than a separate nav item.  
**Breadcrumb Strategy:** `Dashboard / Library Name / Section` shown on drill-in views (Library Detail, Error Report) to reinforce hierarchy and provide one-click escape back to dashboard.

## User Flows

### Crawl a New Library
**User Goal:** Index a new documentation site with minimal configuration and confirm the job has started.  
**Entry Points:** “Add Library” call-to-action on dashboard empty state and floating action button.  
**Success Criteria:** Library card appears with status “Queued/Indexing”, SSE stream confirms job start, and user receives next-step hint for monitoring progress.

#### Flow Diagram
```mermaid
graph TD
    A[Click Add Library] --> B[Enter URL & Metadata]
    B --> C[Submit Form]
    C --> D{Validation Passes?}
    D -- No --> E[Inline Errors + Guidance]
    D -- Yes --> F[Create Job + Library Record]
    F --> G[Show Toast Confirmation]
    G --> H[Dashboard Highlights New Library]
```

#### Edge Cases & Error Handling:
- Invalid URL format → inline error, quick links to docs on supported patterns.
- Duplicate library/version → warning modal offering recrawl option instead.
- Host unreachable at submission → retry suggestion and diagnostic link.

**Notes:** The creation form auto-saves last-used depth/settings for repeat crawls to reduce friction for multi-version indexing.

### Monitor Active Jobs
**User Goal:** Stay informed about crawl progress, throughput, and issues without refreshing the page.  
**Entry Points:** Live job banner on dashboard, “Active Jobs” filter chip.  
**Success Criteria:** SSE feed streams updates; progress bars animate; user can inspect job details or dismiss completed jobs after review.

#### Flow Diagram
```mermaid
graph TD
    A[Dashboard Loads] --> B[Subscribe to SSE Stream]
    B --> C[Receive job_update Event]
    C --> D[Update Job Card + Progress Bar]
    D --> E{Status == Failed?}
    E -- Yes --> F[Highlight in Red + CTA to Errors]
    E -- No --> G{Status == Completed?}
    G -- Yes --> H[Badge switches to Ready + Offer Recrawl button]
    G -- No --> I[Continue Streaming Updates]
```

#### Edge Cases & Error Handling:
- SSE disconnect → auto retry with exponential backoff and connection status pill.
- Job stuck with no updates → detect >5 min silence, show “Potential stall” banner.
- High-volume updates → throttle UI repaint to maintain 60 fps.

**Notes:** Completed jobs collapse into “Recent Jobs” stack; users can expand to verify metrics or trigger recrawl actions later.

### Investigate Crawl Errors
**User Goal:** Review failed URLs, understand root causes, and determine follow-up actions.  
**Entry Points:** “View Errors” link on library card or after a failed job alert.  
**Success Criteria:** Categorized error table, filters for status codes, export option, and recommended remediation guidance.

#### Flow Diagram
```mermaid
graph TD
    A[Click View Errors] --> B[Load Error Report Page]
    B --> C[Fetch error_log Data]
    C --> D[Render Summary Metrics]
    D --> E[Display Categorized Tables]
    E --> F{User Applies Filter?}
    F -- Yes --> G[Update Visible Rows]
    F -- No --> H[Show Default View]
    H --> I[Offer CSV Export + Retry Guidance]
```

#### Edge Cases & Error Handling:
- No errors found → empty state with celebratory message.
- Large error volume → virtualized table keeps scrolling smooth.
- Restricted robots.txt → display compliance reminder instead of retry advice.

**Notes:** Each error row surfaces last attempt timestamp and retry count to aid troubleshooting without diving into logs.

### Perform Semantic Search
**User Goal:** Validate that indexed content is retrievable and evaluate relevance.  
**Entry Points:** Global search entry from top navigation, quick search card on dashboard.  
**Success Criteria:** Search responds under 500 ms p95, surfaces chunk context and metadata, and indicates library/version used.

#### Flow Diagram
```mermaid
graph TD
    A[Enter Query] --> B[Select Library/Version]
    B --> C[Submit Search]
    C --> D[Show Loading Skeleton]
    D --> E{Results Returned?}
    E -- No --> F[Display Helpful Empty State]
    E -- Yes --> G[Render Ranked Results]
    G --> H[User Expands Result for Context]
    H --> I[Optional: Copy Chunk / Open Source URL]
```

#### Edge Cases & Error Handling:
- Missing library selection when required → tooltip prompts user.
- Query timeout → fallback message with suggestion to retry/lower scope.
- Very long snippets → “View more” accordion to preserve layout.

**Notes:** Search history persists per session to accelerate manual validation and regression checks after new crawls.

## Wireframes & Mockups

### Dashboard Overview
**Purpose:** Provide actionable snapshot of libraries, active jobs, and next steps.  
**Key Elements:**
- Status-filter chips (All, Ready, Indexing, Faulted)
- Active job banner with progress bars and SSE status indicator
- Library grid cards with version counts, last update, and quick actions  
**Interaction Notes:** Hover reveals quick actions (View details, View errors, Trigger recrawl); keyboard focus moves between cards with arrow keys.

```
+------------------------------------------------------------------------------+
| RAG MCP Server Dashboard                          [Search □     ][⚙]         |
+------------------------------------------------------------------------------+
| Active Jobs   SSE: ● Connected                                                |
| ┌────────────────────────────┐ ┌────────────────────────────┐                |
| | Python 3.12 Crawl          | | React 19 Crawl             |                |
| | ████████░░ 64%             | | ████░░░░░ 38%             |                |
| | Pages: 420/650             | | Pages: 180/470            |                |
| | Errors: 2 (View)           | | Errors: 0                 |                |
| └────────────────────────────┘ └────────────────────────────┘                |
|                                                                              |
| Libraries (Filter: All ▾)                                                    |
| ┌──────────────┬────────────┬────────────┬────────────┐                      |
| | Python Docs  | Ready      | Versions: 3| Updated: 1h| [View][Errors]       |
| ├──────────────┼────────────┼────────────┼────────────┤                      |
| | React Docs   | Indexing   | Versions: 2| Updated: 3m| [View][Errors]       |
| ├──────────────┼────────────┼────────────┼────────────┤                      |
| | Django Docs  | Faulted    | Versions: 1| Updated: 5m| [Retry][Errors]      |
| └──────────────┴────────────┴────────────┴────────────┘                      |
| [+] Add Library                                                                |
+------------------------------------------------------------------------------+
```

### Active Job Monitor
**Purpose:** Offer deeper insight into running jobs without leaving dashboard.  
**Key Elements:**
- Detailed progress timeline (crawl → chunk → embed → index)
- Metrics mini-cards (pages/min, error count, estimated completion)
- Toast history for significant state changes  
**Interaction Notes:** Jobs auto-expand on warning/error; users can pin a job to keep it visible.

```
+--------------------------------------------------------------+
| Active Job: React 19 Crawl                 Status: Indexing   |
+--------------------------------------------------------------+
| Stage Progress                                              |
| Crawl      ████████░░ 70%   Pages/min: 22                   |
| Chunk      ████░░░░░░ 40%   Chunks: 980                     |
| Embed      ██░░░░░░░░ 18%   Embeds: 350                     |
| Index      ░░░░░░░░░░ 0%    Queue: pending                  |
+--------------------------------------------------------------+
| Recent Events                                               |
| [12:04] Crawled /docs/api/hooks                             |
| [12:03] Chunked sections 450-480                            |
| [12:02] Warning: 429 retry scheduled                        |
+--------------------------------------------------------------+
| Actions: [Pin] [View Library] [View Errors]                 |
+--------------------------------------------------------------+
```

### Library Detail
**Purpose:** Show version history, crawl parameters, and current health for a single library.  
**Key Elements:**
- Tabbed layout (Overview, Versions, Errors)
- Version timeline with status badges
- Parameter drawer listing seed URL, depth, last operator  
**Interaction Notes:** Tabs retain scroll position; timeline supports keyboard navigation with left/right keys.

```
+------------------------------------------------------------------+
| Library: Python Docs                   Status: Ready             |
+------------------------------------------------------------------+
| Tabs: [Overview]*  [Versions]  [Errors]                          |
+------------------------------------------------------------------+
| Overview                                                        |
| Seed URL: docs.python.org/3.12        Crawl Depth: 3             |
| Last Crawl: Oct 14, 2025 21:10 PT     Operator: auto             |
+------------------------------------------------------------------+
| Version Timeline                                                |
| v3.12 ──● Ready  (Docs: 820)   Oct 14                           |
| v3.11 ──● Ready  (Docs: 780)   Sep 20                           |
| v3.10 ──○ Deprecated           Aug 02                           |
+------------------------------------------------------------------+
| Recent Job Summary                                              |
| [View Errors]  Failures: 2 (Timeout)                            |
+------------------------------------------------------------------+
```

### Error Report
**Purpose:** Diagnose failed URLs and plan corrective action.  
**Key Elements:**
- Summary KPIs (total attempted, failures, failure rate)
- Filterable error table grouped by category
- Export to CSV & copy-to-clipboard options  
**Interaction Notes:** Category pills toggle chips; table uses sticky headers and accessible row selection.

```
+----------------------------------------------------------------+
| Error Report – React Docs v19              Failures: 27 (5.4%) |
+----------------------------------------------------------------+
| Filters: [All] [404] [403] [500] [429] [Timeout]   Search: □   |
+----------------------------------------------------------------+
| URL                                      | Code | Attempts | Notes        |
| https://react.dev/experimental/foo       | 404  | 1        | Removed page |
| https://react.dev/api/hooks/useeffect    | 429  | 3        | Retry queued |
| https://react.dev/blog/2025-update       | 500  | 2        | Server error |
+----------------------------------------------------------------+
| Summary                                                                       |
| Pages attempted: 498   Success: 471   Failure rate: 5.4%                       |
| Export: [CSV]   Copy retry CLI command                                         |
+----------------------------------------------------------------+
| Guidance                                                                      |
| - Respect robots.txt for /experimental                                        |
| - Consider increasing crawl delay to 250ms                                    |
+----------------------------------------------------------------+
```

### Semantic Search
**Purpose:** Validate retrieval quality and expose relevant chunks.  
**Key Elements:**
- Search bar with library/version selectors
- Results list showing relevance score, chunk excerpt, and source link
- Side drawer with document metadata  
**Interaction Notes:** Instant feedback on latency (badge shows ms); keyboard shortcuts for navigating results (J/K).

```
+------------------------------------------------------------+
| Semantic Search                                            |
+------------------------------------------------------------+
| Query: [ how to create async job?              ] [Search]  |
| Library: [Python Docs ▾]   Version: [3.12 ▾]   Latency: 142ms |
+------------------------------------------------------------+
| Result #1  Score: 0.92                                     |
| docs.python.org/3/library/asyncio-task.html                |
| "Use asyncio.TaskGroup to run jobs concurrently..."        |
| [View Source] [Copy Chunk]                                 |
+------------------------------------------------------------+
| Result #2  Score: 0.78                                     |
| docs.python.org/3/library/asyncio-eventloop.html           |
| "The event loop orchestrates task scheduling..."           |
| [View Source] [Copy Chunk]                                 |
+------------------------------------------------------------+
| History: "pgvector index tuning", "job status failed"      |
+------------------------------------------------------------+
```

## Component Library / Design System
**Design System Approach:** Extend TailwindCSS primitives with a lightweight custom “RAG Ops” component set. Components live in `/frontend/components`, documented via Storybook for rapid review; align tokens with existing architecture coding standards.

### Status Badge
**Purpose:** Communicate library/job status at a glance.  
**Variants:** Ready, Indexing, Faulted, Queued, Warning.  
**States:** Default, Hover (shows tooltip with timestamp), Focus (outline), High-contrast mode.  
**Usage Guidelines:** Use within cards, tables, and timeline; pair color with icon + text for non-color cues.

### Progress Bar
**Purpose:** Visualize job completion across pipeline stages.  
**Variants:** Linear (default), Segmented (per stage), Compact (inline).  
**States:** Active (animated), Paused, Failed (striped red), Complete.  
**Usage Guidelines:** Always accompany with percentage + counts; avoid animating more than 60 fps.

### Library Card
**Purpose:** Summarize library metadata and quick actions.  
**Variants:** Dense grid card, List row (for narrow viewports).  
**States:** Ready, Indexing, Faulted, Hover, Focus.  
**Usage Guidelines:** Maintain consistent height; limit quick actions to three to reduce clutter.

### Error Table Row
**Purpose:** Display detailed failure information.  
**Variants:** Category-specific styling (404, Auth, Server, Rate Limit, Timeout).  
**States:** Default, Selected (for bulk actions), Hover (reveals copy icons).  
**Usage Guidelines:** Show HTTP code and timestamp inline; keep descriptions under 120 characters.

### Search Result Card
**Purpose:** Present retrieved chunk with clarity.  
**Variants:** Compact (list), Expanded (with context lines), Preview Drawer.  
**States:** Default, Hover (highlight chunk), Active (focused), Copied (temporary confirmation).  
**Usage Guidelines:** Highlight matched terms, show similarity score, and provide open-in-new window icon.

## Branding & Style Guide

### Visual Identity
**Brand Guidelines:** Internal – extend developer-tooling motif; source-of-truth doc pending branding team handoff.

### Color Palette
| Color Type | Hex Code | Usage |
|------------|----------|-------|
| Primary    | #1F2933  | Headers, key buttons, focus accents |
| Secondary  | #2D3E50  | Secondary text, tab emphasis |
| Accent     | #00B3A6  | Interactive highlights, active filters |
| Success    | #10B981  | Ready status, positive confirmations |
| Warning    | #F59E0B  | Rate limits, cautions |
| Error      | #EF4444  | Failed jobs, destructive actions |
| Neutral    | #F5F7FA / #E4E7EB / #CBD2D9 / #7B8794 | Backgrounds, borders, body text |

### Typography
#### Font Families
- **Primary:** Inter (sans-serif)
- **Secondary:** Source Sans 3 (sans-serif)
- **Monospace:** JetBrains Mono (code snippets, URLs)

#### Type Scale
| Element | Size | Weight | Line Height |
|---------|------|--------|-------------|
| H1      | 32px | 700    | 40px        |
| H2      | 24px | 600    | 32px        |
| H3      | 20px | 600    | 28px        |
| Body    | 16px | 400    | 24px        |
| Small   | 14px | 500    | 20px        |

### Iconography
**Icon Library:** Heroicons (outline + solid) supplemented with Lucide for specialized telemetry icons.  
**Usage Guidelines:** Pair icons with labels; maintain 20 px size baseline; reserve filled variants for critical alerts.

### Spacing & Layout
**Grid System:** 12-column responsive grid with 72 px gutters on desktop, collapsing to 8-column on tablet and single-column stack on mobile.  
**Spacing Scale:** 4 px base unit → 4, 8, 12, 16, 24, 32, 40, 48, 64, 80.

## Accessibility Requirements

### Compliance Target
**Standard:** WCAG 2.1 AA

### Key Requirements
**Visual:**
- Color contrast ratios: Minimum 4.5:1 for text; 3:1 for non-text UI elements.
- Focus indicators: 2 px high-contrast outline offset by 2 px; persists on keyboard navigation.
- Text sizing: Rem units with 200% zoom support; avoid text set below 14 px.

**Interaction:**
- Keyboard navigation: Logical tab order, skip-to-content link, ARIA landmarks on major regions.
- Screen reader support: Live regions for SSE updates marked `aria-live="polite"`; meaningful labels on status badges.
- Touch targets: Minimum 44 px by 44 px interactive regions even on desktop for accessibility parity.

**Content:**
- Alternative text: Required for icons conveying state; use `aria-label` for inline status indicators.
- Heading structure: Semantic progression H1 → H2 → H3; avoid skipping levels in cards.
- Form labels: Always visible labels (no placeholder-only forms); error messaging tied to inputs via `aria-describedby`.

### Testing Strategy
Automated checks with Axe and Lighthouse in CI, manual screen-reader sweeps (NVDA, VoiceOver) each release, and quarterly accessibility regression audit including keyboard-only walkthrough of core flows.

## Responsiveness Strategy

### Breakpoints
| Breakpoint | Min Width | Max Width | Target Devices |
|------------|-----------|-----------|----------------|
| Mobile     | 320px     | 767px     | Phones, small tablets |
| Tablet     | 768px     | 1023px    | Portrait tablets, small laptops |
| Desktop    | 1024px    | 1439px    | Standard laptops, 13–15″ displays |
| Wide       | 1440px    | –         | Large monitors, multi-column dashboards |

### Adaptation Patterns
**Layout Changes:** Collapse dashboard grid to single-column cards on mobile; convert side-by-side metrics into stacked blocks.  
**Navigation Changes:** Primary nav becomes top hamburger drawer below 1024 px; tabs convert to segmented controls.  
**Content Priority:** Keep active job summary pinned first; hide secondary metrics behind accordions on mobile.  
**Interaction Changes:** Increase tap target padding, simplify hover-dependent cues into explicit buttons on touch devices.

## Animation & Micro-interactions
**Motion Principles:** Purposeful, gentle motion (150–250 ms) reinforcing state changes; avoid gratuitous loops; respect “prefers-reduced-motion”.  

- **Progress Transition:** Progress bar fill animates with 200 ms ease-out when new SSE data arrives (Duration: 0.2 s, Easing: standard).  
- **Card Elevation:** Library card hover/focus lifts by 4 px with shadow fade (Duration: 0.18 s, Easing: ease-in-out).  
- **Status Change Pulse:** Status badge briefly pulses when transitioning states to draw attention without lingering (Duration: 0.3 s, Easing: ease-out).

## Performance Considerations
- **Page Load:** Dashboard interactive within 2 s on 10 Mbps connection with warm cache.  
- **Interaction Response:** SSE updates reflected in UI <100 ms from receipt; filter interactions respond within 200 ms.  
- **Animation FPS:** Maintain ≥60 fps; throttle expensive animations when >5 concurrent jobs render.

**Design Strategies:** Prioritize skeleton loaders for initial data fetch, defer non-critical charts, batch SSE updates to 250 ms intervals, and reuse component instances to limit re-renders.

## Next Steps

### Immediate Actions
1. Review specification with PM, Architect, and Frontend Tech Lead for alignment on scope and constraints.  
2. Create detailed Figma frames per screen outline and annotate component variants.  
3. Sync with Backend team on SSE payload schema to finalize monitoring UI states.  
4. Define testing scripts for accessibility and responsiveness validations prior to alpha release.

### Design Handoff Checklist
- [ ] All user flows documented
- [ ] Component inventory complete
- [ ] Accessibility requirements defined
- [ ] Responsive strategy clear
- [ ] Brand guidelines incorporated
- [ ] Performance goals established

## Checklist Results
No dedicated UX checklist was run yet; schedule a review using the organization’s standard UI readiness checklist once visual mocks are drafted.
