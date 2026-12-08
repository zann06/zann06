"""Fetch and cache the public GitHub signal used by the profile artwork."""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import requests
from bs4 import BeautifulSoup

USER = os.environ.get("GITHUB_USER", "zann06")
API = "https://api.github.com"
DATA_FILE = Path("data.json")
UA = "zann06-profile-readme/1.0 (+https://github.com/zann06/zann06)"

# This repository is public. Keep only the fields the artwork actually needs so
# that no legal name, city, or email address is ever written to disk.
PUBLIC_USER_FIELDS = (
    "login",
    "html_url",
    "avatar_url",
    "public_repos",
    "public_gists",
    "followers",
    "following",
    "created_at",
)

PUBLIC_REPO_FIELDS = (
    "name",
    "language",
    "stargazers_count",
    "forks_count",
    "html_url",
    "homepage",
    "topics",
    "fork",
    "archived",
    "pushed_at",
    "updated_at",
)

# Repo descriptions are free text and can contain details we deliberately keep
# out of the artwork (a legal name, a city). The card copy is hand-written in
# scripts/build.py, so the raw descriptions are simply not stored.


def _sanitize_user(user: dict[str, Any]) -> dict[str, Any]:
    return {key: user.get(key) for key in PUBLIC_USER_FIELDS if key in user}


def _sanitize_repo(repo: dict[str, Any]) -> dict[str, Any]:
    clean = {key: repo.get(key) for key in PUBLIC_REPO_FIELDS if key in repo}
    owner = repo.get("owner") or {}
    if owner.get("login"):
        clean["owner"] = {"login": owner["login"]}
    return clean


@dataclass
class Profile:
    user: dict[str, Any]
    repos: list[dict[str, Any]]
    contributions: dict[str, int]
    generated_at: str

    @property
    def stars(self) -> int:
        return sum(r.get("stargazers_count", 0) for r in self.repos if not r.get("fork"))

    @property
    def repo_count(self) -> int:
        return int(self.user.get("public_repos", len(self.repos)))

    @property
    def followers(self) -> int:
        return int(self.user.get("followers", 0))

    @property
    def total_contributions(self) -> int:
        return sum(self.contributions.values())

    @property
    def active_days(self) -> int:
        return sum(1 for v in self.contributions.values() if v > 0)

    @property
    def best_day(self) -> int:
        return max(self.contributions.values(), default=0)

    @property
    def longest_streak(self) -> int:
        best = cur = 0
        for value in self.contributions.values():
            if value > 0:
                cur += 1
                best = max(best, cur)
            else:
                cur = 0
        return best

    @property
    def current_streak(self) -> int:
        items = sorted(self.contributions.items())
        if not items:
            return 0
        today = datetime.now(timezone.utc).date().isoformat()
        # If today is already in the calendar but has no contributions yet,
        # the streak from yesterday is still the current one.
        if items[-1][0] == today and items[-1][1] == 0:
            items = items[:-1]
        streak = 0
        for _, value in reversed(items):
            if value > 0:
                streak += 1
            else:
                break
        return streak

    @property
    def recent_values(self) -> list[float]:
        items = sorted(self.contributions.items())[-30:]
        peak = max((v for _, v in items), default=1) or 1
        return [v / peak for _, v in items]

    @property
    def weekly_values(self) -> list[float]:
        items = sorted(self.contributions.items())[-84:]
        weeks = []
        for i in range(0, len(items), 7):
            chunk = items[i : i + 7]
            weeks.append(sum(v for _, v in chunk))
        peak = max(weeks, default=1) or 1
        return [v / peak for v in weeks]

    @property
    def updated_label(self) -> str:
        return self.generated_at[:10].replace("-", ".")


def _headers() -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": UA}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def _get_json(path: str) -> Any:
    response = requests.get(API + path, headers=_headers(), timeout=30)
    response.raise_for_status()
    return response.json()


def _parse_contributions() -> dict[str, int]:
    response = requests.get(
        f"https://github.com/users/{USER}/contributions",
        headers={"User-Agent": UA, "Accept": "text/html"},
        timeout=30,
    )
    response.raise_for_status()
    soup = BeautifulSoup(response.text, "html.parser")
    counts: dict[str, int] = {}
    for cell in soup.select("td.ContributionCalendar-day"):
        date_str = cell.get("data-date")
        if not date_str:
            continue
        cell_id = cell.get("id")
        tooltip = soup.find("tool-tip", {"for": cell_id}) if cell_id else None
        label = tooltip.get_text(" ", strip=True) if tooltip else ""
        match = re.match(r"(No|\d[\d,]*) contributions?", label)
        if match:
            value = 0 if match.group(1) == "No" else int(match.group(1).replace(",", ""))
        else:
            level = int(cell.get("data-level", "0") or 0)
            value = [0, 1, 5, 12, 25][min(level, 4)]
        counts[date_str] = value
    if not counts:
        raise RuntimeError("No contribution cells found")
    return dict(sorted(counts.items()))


def _load_cache() -> dict[str, Any] | None:
    if not DATA_FILE.exists():
        return None
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def refresh() -> Profile:
    cached = _load_cache()
    user: dict[str, Any] | None = None
    repos: list[dict[str, Any]] | None = None
    contributions: dict[str, int] | None = None

    try:
        user = _get_json(f"/users/{USER}")
        repos = _get_json(f"/users/{USER}/repos?per_page=100&sort=updated")
    except Exception as exc:  # noqa: BLE001 - fall back to the last good snapshot
        print(f"GitHub API refresh failed: {exc}")
        if cached:
            user = cached.get("user")
            repos = cached.get("repos")
        if not user or repos is None:
            raise

    try:
        contributions = _parse_contributions()
    except Exception as exc:  # noqa: BLE001
        print(f"Contribution refresh failed: {exc}")
        if cached:
            contributions = cached.get("contributions")
        if not contributions:
            raise

    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    clean_user = _sanitize_user(user)
    clean_repos = [_sanitize_repo(repo) for repo in repos]
    payload = {
        "generated_at": generated,
        "user": clean_user,
        "repos": clean_repos,
        "contributions": contributions,
    }
    DATA_FILE.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return Profile(
        user=clean_user,
        repos=clean_repos,
        contributions=contributions,
        generated_at=generated,
    )


def load() -> Profile:
    """Load the cached snapshot; refresh only when it is missing."""
    cached = _load_cache()
    if cached:
        return Profile(
            user=cached["user"],
            repos=cached["repos"],
            contributions=cached["contributions"],
            generated_at=cached.get("generated_at", datetime.now(timezone.utc).isoformat()),
        )
    return refresh()


def sanitize_cache() -> bool:
    """Strip non-public fields from an existing data.json. Returns True if changed."""
    cached = _load_cache()
    if not cached:
        return False
    clean = {
        "generated_at": cached.get("generated_at"),
        "user": _sanitize_user(cached.get("user") or {}),
        "repos": [_sanitize_repo(repo) for repo in cached.get("repos") or []],
        "contributions": cached.get("contributions") or {},
    }
    if clean == cached:
        return False
    DATA_FILE.write_text(json.dumps(clean, indent=2) + "\n", encoding="utf-8")
    return True


def project(profile: Profile, name: str) -> dict[str, Any]:
    for repo in profile.repos:
        if repo.get("name") == name:
            return repo
    return {
        "name": name,
        "description": "",
        "language": "",
        "stargazers_count": 0,
        "forks_count": 0,
        "html_url": f"https://github.com/{USER}/{name}",
    }
