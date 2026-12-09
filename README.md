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
