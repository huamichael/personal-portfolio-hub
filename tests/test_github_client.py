from app.github_client import filter_and_sort_repos

SAMPLE_REPOS = [
    {"name": "alpha", "language": "Python", "stars": 5, "is_fork": False},
    {"name": "beta", "language": "JavaScript", "stars": 12, "is_fork": False},
    {"name": "gamma", "language": "Python", "stars": 1, "is_fork": True},
    {"name": "delta", "language": None, "stars": 0, "is_fork": False},
]


def test_excludes_forks_by_default():
    result = filter_and_sort_repos(SAMPLE_REPOS)
    names = {r["name"] for r in result}
    assert "gamma" not in names


def test_includes_forks_when_requested():
    result = filter_and_sort_repos(SAMPLE_REPOS, include_forks=True)
    names = {r["name"] for r in result}
    assert "gamma" in names


def test_filters_by_language_case_insensitive():
    result = filter_and_sort_repos(SAMPLE_REPOS, language="python")
    names = {r["name"] for r in result}
    assert names == {"alpha"}  # gamma excluded: it's a fork


def test_sort_by_stars_descending():
    result = filter_and_sort_repos(SAMPLE_REPOS, sort_by="stars")
    stars = [r["stars"] for r in result]
    assert stars == sorted(stars, reverse=True)


def test_sort_by_name():
    result = filter_and_sort_repos(SAMPLE_REPOS, sort_by="name")
    names = [r["name"] for r in result]
    assert names == sorted(names)
