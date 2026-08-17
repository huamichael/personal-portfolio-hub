import pytest
import respx
from httpx import Response

from app.github_client import GitHubClientError, fetch_repos, _cache

MOCK_GITHUB_RESPONSE = [
    {
        "name": "cool-project",
        "description": "A cool project",
        "html_url": "https://github.com/testuser/cool-project",
        "language": "Python",
        "stargazers_count": 3,
        "forks_count": 1,
        "updated_at": "2026-01-01T00:00:00Z",
        "fork": False,
        "topics": ["fastapi"],
    }
]


@pytest.fixture(autouse=True)
def clear_cache():
    _cache.clear()
    yield
    _cache.clear()


@pytest.mark.asyncio
@respx.mock
async def test_fetch_repos_success():
    respx.get("https://api.github.com/users/testuser/repos").mock(
        return_value=Response(200, json=MOCK_GITHUB_RESPONSE)
    )

    repos = await fetch_repos("testuser")

    assert len(repos) == 1
    assert repos[0]["name"] == "cool-project"
    assert repos[0]["stars"] == 3


@pytest.mark.asyncio
@respx.mock
async def test_fetch_repos_raises_on_404():
    respx.get("https://api.github.com/users/ghostuser/repos").mock(
        return_value=Response(404, json={"message": "Not Found"})
    )

    with pytest.raises(GitHubClientError):
        await fetch_repos("ghostuser")


@pytest.mark.asyncio
@respx.mock
async def test_fetch_repos_uses_cache_on_second_call():
    route = respx.get("https://api.github.com/users/testuser/repos").mock(
        return_value=Response(200, json=MOCK_GITHUB_RESPONSE)
    )

    await fetch_repos("testuser")
    await fetch_repos("testuser")

    assert route.call_count == 1  # second call served from cache
