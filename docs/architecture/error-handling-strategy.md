# Error Handling Strategy

## Error Flow
```mermaid
sequenceDiagram
    participant UI
    participant API as FastMCP API
    participant Service as Job Service
    participant DB

    UI->>API: Request data / action
    API->>Service: Execute logic
    Service->>DB: Query/update
    DB-->>Service: Result / error
    Service-->>API: Result / domain error
    API-->>UI: Success or ApiError JSON
    UI->>UI: Display toast/banner + log
```

## Frontend Error Handling
```typescript
export function handleApiError(error: ApiError): void {
  console.error("API error", error);
  const { code, message, details } = error.error;
  showToast({
    title: `Request failed (${code})`,
    description: details?.hint ?? message,
    variant: code === "RATE_LIMIT" ? "warning" : "destructive",
  });
}
```

## Backend Error Handling
```python
class ApiError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}

def map_exception(exc: Exception) -> ApiError:
    if isinstance(exc, ApiError):
        return exc
    if isinstance(exc, ValidationError):
        return ApiError("INVALID_INPUT", "Invalid request parameters", {"errors": exc.errors()})
    return ApiError("INTERNAL_ERROR", "Unexpected server error")
```
