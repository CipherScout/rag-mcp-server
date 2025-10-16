# Monitoring and Observability
- **Frontend Monitoring:** Use browser Performance APIs + optional Sentry for error tracking (self-hosted Sentry if privacy needed).
- **Backend Monitoring:** Prometheus exporter (`prometheus_fastapi_instrumentator`), logs to JSON, optional Loki.
- **Error Tracking:** Sentry / OpenTelemetry (self-hosted) capturing stack traces for API failures.
- **Performance Monitoring:** Grafana dashboards for job throughput, search latency; Core Web Vitals via `next/script` analytics (opt-in).

**Key Metrics**
- Frontend: Largest Contentful Paint, SSE latency, error occurrences, user interaction timing.
- Backend: Job completion rate, crawl throughput, embedding latency, database query duration, SSE connection count.
