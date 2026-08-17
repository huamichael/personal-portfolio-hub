import os

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.github_client import GitHubClientError, fetch_repos, filter_and_sort_repos

GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "huamichael")
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")  # optional, raises rate limit if set

app = FastAPI(title="Dynamic Personal Portfolio Hub")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the portfolio homepage with live repo data baked in server-side."""
    try:
        repos = await fetch_repos(GITHUB_USERNAME, token=GITHUB_TOKEN)
        repos = filter_and_sort_repos(repos, include_forks=False, sort_by="updated")
        error = None
    except GitHubClientError as exc:
        repos = []
        error = str(exc)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "username": GITHUB_USERNAME,
            "repos": repos,
            "error": error,
        },
    )


@app.get("/api/repos")
async def api_repos(
    language: str | None = Query(default=None, description="Filter by primary language"),
    include_forks: bool = Query(default=False),
    sort_by: str = Query(default="updated", pattern="^(updated|stars|name)$"),
):
    """
    JSON endpoint used by the frontend's live filter controls
    (avoids a full page reload when the user changes the filter dropdown).
    """
    try:
        repos = await fetch_repos(GITHUB_USERNAME, token=GITHUB_TOKEN)
    except GitHubClientError as exc:
        return JSONResponse(status_code=502, content={"error": str(exc)})

    filtered = filter_and_sort_repos(
        repos, language=language, include_forks=include_forks, sort_by=sort_by
    )
    return {"count": len(filtered), "repos": filtered}


@app.get("/healthz")
async def healthz():
    """Basic liveness endpoint — useful for Render/Docker health checks."""
    return {"status": "ok"}
