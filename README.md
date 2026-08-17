# Dynamic Personal Portfolio Hub

A portfolio site with a Python/FastAPI backend that pulls live repository
data from the GitHub REST API and renders it server-side (with a JSON API
for client-side filtering, no page reload required).

## Features

- **FastAPI backend** serving a server-rendered homepage (Jinja2) plus a
  `/api/repos` JSON endpoint
- **Async GitHub REST API integration** (`httpx`) — fetches, filters
  (by language, forks), and sorts (by recency, stars, name) your public repos
- **5-minute in-memory cache** to stay well under GitHub's rate limits
- **Graceful degradation** — if GitHub is unreachable or rate-limited, the
  page still renders with a clear error instead of crashing
- **Containerized** with Docker, deployable to Render (`render.yaml` included)
- **CI pipeline** (GitHub Actions): lint + test on every push/PR, then a
  Docker build check

## Project structure

```
app/
  main.py            FastAPI app + routes
  github_client.py   Async GitHub API client + pure filter/sort logic
  templates/          Jinja2 templates
  static/              CSS/JS
tests/
  test_github_client.py   Unit tests for filter/sort logic
  test_fetch_repos.py     Async tests with mocked HTTP (respx)
Dockerfile
render.yaml
.github/workflows/ci.yml
```

## Local development

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env             # then edit GITHUB_USERNAME / GITHUB_TOKEN
export $(cat .env | xargs)       # or use a tool like python-dotenv / direnv

uvicorn app.main:app --reload
```

Visit http://127.0.0.1:8000

## Running tests

```bash
pytest -v          # run tests
ruff check app tests   # lint
```

