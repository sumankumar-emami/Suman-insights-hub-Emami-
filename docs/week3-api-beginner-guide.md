# Week 3: Sales API Beginner Guide

This guide explains the Week 3 implementation from beginning to end.

## 1. What an API is

**Definition:** An API is a defined way for one program to request information
from another program.

**How it works:** The browser or test client sends an HTTP request to an address
such as `/health`. FastAPI receives it, runs Python code, and sends a JSON
response.

**Why it is needed:** The frontend needs a stable way to obtain sales data
without knowing how the CSV or pandas code works.

## 2. FastAPI

**Definition:** FastAPI is a Python framework for building web APIs.

**How it works:** Functions with decorators such as `@app.get("/health")`
become HTTP endpoints.

**Why it is needed:** FastAPI handles routing, query parameters, validation,
JSON, documentation, and testing support.

## 3. Uvicorn

**Definition:** Uvicorn is the web server that runs an ASGI application.

**How it works:** This command loads `app.main:app` and accepts browser
requests:

```powershell
cd backend
python -m uvicorn app.main:app --reload
```

**Why it is needed:** Python code does not become an accessible website until
a server runs it.

## 4. Project structure

The new structure is:

- `backend/app/main.py`: application startup, middleware, and health endpoint;
- `config.py`: file paths and CORS settings;
- `routers/`: URL endpoints;
- `services/`: application decisions and repository coordination;
- `repositories/`: CSV loading and pandas operations;
- `schemas/`: Pydantic request and response models;
- `backend/tests/`: API and pipeline tests.

**Why it is needed:** separation keeps URL code, validation, business logic,
and data access from becoming one confusing large file.

## 5. Pinned dependencies

**Definition:** A pinned dependency names one exact package version.

The repository's `requirements.txt` pins FastAPI, Uvicorn, Pydantic, pandas,
and HTTPX.

**How it works:** `pip install -r requirements.txt` installs exactly the listed
versions.

**Why it is needed:** repeatable environments behave consistently across
different computers.

## 6. CSV repository

**Definition:** `SalesRepository` is the only Week 3 class that reads pandas
data or performs pandas filtering.

**How it works:** It loads `clean_sales.csv` in its constructor and stores the
table once. `filter(...)` applies filters and pagination.
`aggregate(...)` calculates totals and optional groups.

**Why it is needed:** every endpoint uses the same data rules and routers never
need to understand pandas.

This separation means:

```text
CSV -> Repository -> Service -> Router -> HTTP response
```

## 7. Pandas

**Definition:** pandas is a Python package for working with rows and columns.

**How it works:** The repository loads the CSV into a pandas `DataFrame`, then
uses row masks, sums, grouping, and sorting.

**Why it is needed:** pandas is useful for tabular filtering and calculations
on 5,418 cleaned rows.

## 8. Pydantic models

**Definition:** Pydantic is a Python package that validates values and converts
them into typed objects.

**How it works:** Query parameters are attached to `SalesFilters`,
`SummaryFilters`, or `PaginationParams`. Pydantic converts dates and numbers
and rejects invalid values.

**Why it is needed:** invalid input should fail early with a clear 422 response
instead of reaching calculations.

## 9. Enum

**Definition:** An Enum restricts a field to a named list of valid values.

Week 3 uses enums for:

- regions: North, South, East, West;
- channels: Chemist, General Trade, Modern Trade;
- summary groups: region, state, brand, sku, channel, month.

**How it works:** FastAPI reads the Enum choices and rejects values such as
`region=Mars`.

**Why it is needed:** a closed list prevents spelling mistakes and unknown
categories.

## 10. Dates

**Definition:** Week 3 dates use Pydantic's `date` type and the `YYYY-MM-DD`
format.

**How it works:** `date_from` keeps rows on or after that date.
`date_to` keeps rows on or before that date.

**Why it is needed:** text dates such as `2025-13-01` must not reach pandas,
and `date_to` must include the entire ending date.

## 11. Pagination

**Definition:** Pagination divides a large result into numbered pages.

**How it works:** `page=2&page_size=50` skips the first 50 rows and returns
the next 50.

**Why it is needed:** sending all 5,418 rows in one response is slow and
unfriendly to the frontend.

Rules:

- `page` starts at 1;
- `page_size` starts at 50;
- `page_size` cannot exceed 200.

## 12. The health endpoint

**Definition:** A health endpoint reports whether the API process is running.

**How it works:** `GET /health` returns `{"status":"ok"}`.

**Why it is needed:** deployment tools and developers can quickly check whether
the service is alive.

## 13. The sales endpoint

`GET /sales` supports region, state, brand, SKU, channel, date range, and
return filters plus pagination.

**How it works:** Pydantic validates parameters. The service calls the
repository. The repository filters pandas and returns the page plus the full
matched row count.

**Why it is needed:** the frontend needs lists of data for tables and filters.

The response shape is:

```json
{
  "items": [],
  "page": 1,
  "page_size": 50,
  "total": 5418
}
```

## 14. The summary endpoint

`GET /sales/summary` calculates:

- `net_value`: sum of sales and return values;
- `quantity`: sum of quantities;
- `row_count`: number of accepted records.

**How it works:** the repository filters the same DataFrame, sums columns, and
optionally uses `groupby` to create groups.

**Why it is needed:** dashboards need totals and grouped chart data.

## 15. Master-list endpoints

**Definition:** A master list contains the distinct available values for a
filter.

The API provides:

- `/regions`;
- `/brands`;
- `/skus`;
- `/distributors`.

**How it works:** the repository gets unique values from pandas and sorts them.

**Why it is needed:** dropdown filters should come from real data, not from
hard-coded guesses.

## 16. Common errors

**Definition:** A common error shape means every API error uses the same outer
structure.

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input."
  }
}
```

**How it works:** FastAPI validation handlers and HTTP exception handlers build
this shape.

**Why it is needed:** frontend code can handle `response.error.code` without
supporting a different format for every endpoint.

Invalid input is 422. Unknown SKU is 404.

## 17. CORS

**Definition:** CORS is a browser security rule determining which website
origin may call an API.

**How it works:** FastAPI adds a CORS middleware and allows only
`http://localhost:3000`.

**Why it is needed:** the frontend runs on port 3000 while the API runs on port
8000. Without CORS, the browser may block that request.

## 18. OpenAPI and Swagger

**Definition:** OpenAPI is a machine-readable description of an API.

**How it works:** FastAPI creates it from endpoint functions and Pydantic
models. It is saved to `docs/openapi.json`.

**Why it is needed:** `/docs` displays an interactive page and developers or
other tools can understand the API format.

## 19. Tests

**Definition:** A test is an automatic check of an expected result.

**How it works:** `pytest` runs test functions. `TestClient` sends in-process
HTTP requests to FastAPI.

**Why it is needed:** tests catch regressions without manually opening every
endpoint.

The API test suite contains health, summary, filter, pagination, invalid
input, unknown-SKU, master-list, and CORS cases.

## 20. Final verification commands

```powershell
cd backend
python -m uvicorn app.main:app --reload
```

In another terminal:

```powershell
python -m pytest -q
ruff check backend
black --check backend
```

Success means all tests pass, lint passes, `/docs` lists every endpoint,
acceptance totals match, invalid input returns 422, unknown SKU returns 404,
and CORS allows only `http://localhost:3000`.
