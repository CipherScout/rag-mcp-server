# Testing Architecture

## Test Pyramid
```
        ▲
        │  End-to-end (Playwright)
        │─────────────────────────
        │ Integration (pytest + testcontainers)
        │─────────────────────────
        │ Unit (pytest, vitest)
        ▼
```

## Test Organization
**Frontend Tests**
```
/frontend
  /__tests__          # Vitest/Jest unit specs (run via pnpm test:unit)
  /playwright         # UI flows scoped to frontend components (pnpm exec playwright test)
  /__mocks__
```

**Backend Tests**
```
/server/tests
  /unit               # pytest unit suites (uv run pytest tests/unit)
  /integration        # testcontainers-backed integration suites
  conftest.py
```

**E2E Tests**
```
/e2e
  playwright.config.ts
  specs/
    crawl-flow.spec.ts
    search.spec.ts
```

## Test Examples
**Frontend Component Test**
```typescript
import { render, screen } from "@testing-library/react";
import JobCard from "@/components/JobCard";

test("renders progress with status badge", () => {
  render(<JobCard job={{ id: "1", status: "running", progress: 0.42 }} />);
  expect(screen.getByText("42%")).toBeInTheDocument();
  expect(screen.getByRole("status")).toHaveTextContent("Indexing");
});
```

**Backend API Test**
```python
async def test_list_libraries_returns_versions(client, seed_library):
    response = await client.get("/api/libraries")
    assert response.status_code == 200
    data = response.json()
    assert data["libraries"][0]["name"] == seed_library.name
```

**E2E Test**
```typescript
test("library crawl lifecycle", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByText("Python Docs")).toBeVisible();
  await page.getByRole("button", { name: "View Details" }).click();
  await expect(page.getByText("Status: Ready")).toBeVisible();
});
```
