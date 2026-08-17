"""
Async client for pulling repository metrics from the GitHub REST API.

Why this file is separate from main.py:
- Keeps HTTP/networking concerns out of the route handlers
- Makes it easy to unit test with a mocked httpx client
- Adds a tiny in-memory cache so we don't hammer GitHub's rate limit
  (60 req/hr unauthenticated, 5000/hr with a token) every time someone
  loads the homepage.
"""
from __future__ import annotations

import time
from typing import Any

import httpx

GITHUB_API_BASE = "https://api.github.com"

# Simple TTL cache: {username: (timestamp, data)}
_cache: dict[str, tuple[float, list[dict[str, Any]]]] = {}
CACHE_TTL_SECONDS = 300  # 5 minutes


class GitHubClientError(Exception):
    """Raised when the GitHub API can't be reached or returns an error."""


async def fetch_repos(
    username: str,
    token: str | None = None,
    per_page: int = 30,
) -> list[dict[str, Any]]:
    """
    Fetch a user's public repos, sorted by most recently updated.

    Returns a cached copy if we fetched within the last CACHE_TTL_SECONDS,
    to stay well under GitHub's rate limits.
    """
    now = time.time()
    cached = _cache.get(username)
    if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
        return cached[1]

    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    url = f"{GITHUB_API_BASE}/users/{username}/repos"
    params = {"sort": "updated", "per_page": per_page, "type": "owner"}

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise GitHubClientError(
                f"GitHub API returned {exc.response.status_code} for user '{username}'"
            ) from exc
        except httpx.RequestError as exc:
            raise GitHubClientError(f"Network error contacting GitHub: {exc}") from exc

    raw_repos = response.json()

    repos = [
        {
            "name": r["name"],
            "description": r.get("description") or "",
            "url": r["html_url"],
            "language": r.get("language"),
            "stars": r.get("stargazers_count", 0),
            "forks": r.get("forks_count", 0),
            "updated_at": r.get("updated_at"),
            "is_fork": r.get("fork", False),
            "topics": r.get("topics", []),
        }
        for r in raw_repos
    ]

    _cache[username] = (now, repos)
    return repos


def filter_and_sort_repos(
    repos: list[dict[str, Any]],
    language: str | None = None,
    include_forks: bool = False,
    sort_by: str = "updated",
) -> list[dict[str, Any]]:
    """Pure function (no I/O) so it's trivial to unit test."""
    result = repos

    if not include_forks:
        result = [r for r in result if not r["is_fork"]]

    if language:
        result = [r for r in result if (r["language"] or "").lower() == language.lower()]

    if sort_by == "stars":
        result = sorted(result, key=lambda r: r["stars"], reverse=True)
    elif sort_by == "name":
        result = sorted(result, key=lambda r: r["name"].lower())
    # "updated" is already the default order from the API

    return result
