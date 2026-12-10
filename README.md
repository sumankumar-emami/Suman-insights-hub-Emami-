# Emami Insights Hub Mini

## Project goal

Build a small sales analytics web app with dashboards, filters, and charts.
Use synthetic data to practise working with a FastAPI backend and a Next.js frontend.
Learn how to build, test, and safely share a software project one week at a time.

## Prerequisites

- Git
- Visual Studio Code, with its `code` command available in the terminal
- Python 3.11 or newer
- Node.js 20 or newer
- Git Bash on Windows, or Bash on macOS/Linux

## Check your computer

Run the environment checker from the repository root:

```bash
bash scripts/check_env.sh
```

On Windows, open Git Bash first if `bash` in PowerShell starts WSL instead.

## Set up the practice tools

From PowerShell at the repository root, create and activate a private Python
environment, then install the Python test and quality tools:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Install the frontend test and quality tools:

```powershell
npm install --prefix frontend
```

Install the Git commit hook and run the warm-up tests:

```powershell
pre-commit install
pytest
npm --prefix frontend test
```

## Branch and commit rules

- Keep `main` as the stable branch and use `dev` for work being prepared.
- Create a short-lived work branch from `dev` for a task, then open a pull request back into `dev`.
- Use Conventional Commit messages, such as `docs: add project setup guide`.
- Do not commit `.env`, virtual environments, or `node_modules`.
- Complete the Git practice steps in [docs/git-drills.md](docs/git-drills.md) and record your own evidence.

## Project folders

- `backend/` — Python API and backend tests
- `frontend/` — TypeScript web app and frontend tests
- `data_pipeline/` — scripts that prepare synthetic data
- `datasets/` — synthetic datasets only
- `docs/` — project notes and learning exercises
- `scripts/` — helper scripts for developers

## Week 3: Run the sales API

From the repository root, install the API dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start FastAPI from the `backend/` folder:

```powershell
cd backend
python -m uvicorn app.main:app --reload
```

The API is then available at `http://127.0.0.1:8000`. Interactive API
documentation is at `http://127.0.0.1:8000/docs`.

Main endpoints:

- `GET /health`
- `GET /sales`
- `GET /sales/summary`
- `GET /kpis`
- `GET /regions`
- `GET /brands`
- `GET /skus`
- `GET /distributors`

Run API and pipeline tests from the repository root:

```powershell
python -m pytest -q
```

Run the required Python quality checks:

```powershell
ruff check backend
black --check backend
```

Week 3 request examples are in
[docs/api-examples.http](docs/api-examples.http). The generated machine-readable
API definition is in [docs/openapi.json](docs/openapi.json).

## Week 4: PostgreSQL database

Install the pinned API and database packages:

```powershell
python -m pip install -r requirements.txt
```

Install Docker Desktop and start it before continuing. From the repository root,
copy the example environment file once, then use local-only credentials:

```powershell
Copy-Item .env.example .env
```

The `.env` file is private local configuration and is ignored by Git. Never
commit it. Commit only `.env.example`, which contains placeholder values.

Start PostgreSQL 16 and build the database:

```powershell
docker compose up -d
alembic upgrade head
python scripts/seed_db.py
```

The database port is bound to `127.0.0.1`, so it is reachable from this laptop
but not exposed to other devices on the network.

The original Week 2 workbook contains `README` and `Raw Data` but no master
sheets. To provide the five Excel master sheets required for Week 4, the
repository includes
[datasets/week04/week04_sales_masters.xlsx](datasets/week04/week04_sales_masters.xlsx)
with `Regions`, `States`, `Distributors`, `Brands`, and `SKUs` tabs. These
masters were derived from the cleaned project data using the existing Week 2
cleaning rules. The seed script reads those five tabs, then reads sales from
`data_pipeline/output/clean_sales.csv` and maps `dist_code` and `sku_code` to
their database IDs.

The seed command can be run again safely. It updates existing master records
and does not insert a second copy of an invoice.

The expected row counts printed by the seed command are regions 4, states 12,
distributors 24, brands 8, SKUs 23, and sales 5,418. The sales totals should be
net value `60984552.24` and 78 returns.

To run the same Week 3 API tests using PostgreSQL, first make sure Docker is
running, migrations are applied, and the database is seeded. In PowerShell,
from the repository root:

```powershell
$env:REPOSITORY = "postgres"
python -m pytest -q
```

To start the API using PostgreSQL, from the repository root:

```powershell
$env:REPOSITORY = "postgres"
Set-Location backend
python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the endpoints. Stop the server with
`Ctrl+C` in its terminal when you are finished.

The Week 3 tests remain unchanged. Two additional tests verify that PostgreSQL
rejects a return with positive quantity and a sale that references a missing
SKU. To use the original CSV-backed API again in that terminal:

```powershell
$env:REPOSITORY = "file"
```

To verify migrations can be rolled back and reapplied, run this only against
your local practice database:

```powershell
alembic downgrade base
alembic upgrade head
python scripts/seed_db.py
```

**Important:** downgrading to `base` removes the database tables and their data.
Run the seed script again after upgrading to restore the sales records.

The captured before/after query plans and their interpretation are in
[docs/week04-explain.md](docs/week04-explain.md). PostgreSQL used a sequential
scan for this full-table summary both before and after the index migration,
which is a valid planner choice for this small dataset.

Useful Week 4 references:

- [Database relationship diagram](docs/erd.md)
- [Index query plan notes](docs/week04-explain.md)

## Week 5: Frontend

The frontend uses Node.js 20.9 or newer. Start the API in one terminal from the
repository root. For the file-backed API:

```powershell
python -m pip install -r requirements.txt
$env:REPOSITORY = "file"
Set-Location backend
python -m uvicorn app.main:app --reload
```

For PostgreSQL instead, start and seed the database using the Week 4 steps, then
set `$env:REPOSITORY = "postgres"` before starting Uvicorn. The API listens at
`http://127.0.0.1:8000`.

In a second terminal from the repository root, start the frontend:

```powershell
Set-Location frontend
Copy-Item .env.example .env.local
npm install
npm run dev
```

Open `http://localhost:3000/sales`. The example environment file points the
browser app to the local API; keep any machine-specific values in `.env.local`.
The backend permits the `http://localhost:3000` browser origin.

Run frontend checks from `frontend/`:

```powershell
npm test
npm run lint
npm run typecheck
npm run build
```

OpenAPI TypeScript types are generated from
[docs/openapi.json](docs/openapi.json) with `npm run typegen`.

Responsive screenshots and the Lighthouse accessibility result are recorded in
[docs/week05/accessibility.md](docs/week05/accessibility.md).

## Week 6: Sales dashboard

Week 6 adds a manager-focused dashboard at `http://localhost:3000/dashboard`.
Start the CSV-backed API in one PowerShell terminal from the repository root:

```powershell
$env:REPOSITORY = "file"
Set-Location backend
python -m uvicorn app.main:app --reload
```

In a second PowerShell terminal, start the frontend:

```powershell
Set-Location frontend
npm run dev
```

Keep both terminals running while using the app. The dashboard reads its
filters from the URL, then requests KPI totals and four summaries in parallel:
monthly sales, sales by region, top 10 SKUs, and sales by brand. Selecting a
filter updates all five requests together. Each chart has a data-table view
that can be used without relying on colour or chart shapes.

Run Week 6 checks from the repository root:

```powershell
$env:REPOSITORY = "file"
.\.venv\Scripts\python.exe -m pytest backend\tests -q
Set-Location frontend
npm test
npm run lint
npm run typecheck
npm run build
```

The Week 6 beginner explanation is in
[docs/week06-beginner-guide.md](docs/week06-beginner-guide.md). The reflection
deliverable is
[docs/midpoint-reflection.md](docs/midpoint-reflection.md); personalize its
draft before submitting it. Dashboard captures at phone, tablet, and desktop
widths are in [docs/week06/screenshots.md](docs/week06/screenshots.md).
