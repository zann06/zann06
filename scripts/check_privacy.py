"""Fail if private details leak into the published profile files.

This repository is public and its artwork is committed on a schedule, so the
check is deliberately conservative: it scans the generated SVGs, the README,
the cached data snapshot, and the preview page for anything that should never
be published (legal name, city, coordinates, personal email, social profiles).

The actual list of private terms is **not** in this file. It comes from
`privacy-denylist.txt` (git-ignored) or the `PRIVACY_DENYLIST` environment
variable / Actions secret, so the public repository never spells out the
details it protects. See `scripts/privacy.py`.

Run locally with `python scripts/check_privacy.py`; CI runs it before commit.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from privacy import ENV_VAR, find_leaks, has_private_denylist

# Files whose *visible* content must be clean.
TEXT_TARGETS = (
    "README.md",
    "preview.html",
    "SETUP.md",
    "SECURITY.md",
    "LICENSE",
)

# Everything the build ships, minus generated preview screenshots.
SCAN_SUFFIXES = {".svg", ".md", ".html", ".py", ".json", ".yml", ".yaml", ".txt"}
SKIP_DIRS = {".git", "assets/preview", "assets/fonts/src", "__pycache__", ".venv", "venv"}

SVG_TARGETS = tuple(sorted(Path("assets").glob("*.svg")))

# data.json is sanitized down to an allow-list, so it is scanned in full.
DATA_TARGET = Path("data.json")
ALLOWED_USER_FIELDS = {
    "login",
    "html_url",
    "avatar_url",
    "public_repos",
    "public_gists",
    "followers",
    "following",
    "created_at",
}

TAG_RE = re.compile(r">([^<>]+)<")
WS_RE = re.compile(r"\s+")


def visible_text(markup: str) -> str:
    """Only text nodes, so SVG path numbers cannot trigger false positives."""
    return WS_RE.sub(" ", " ".join(TAG_RE.findall(markup)))


def scan(label: str, text: str, *, visible: bool = False) -> list[str]:
    return [f"{label}: {leak}" for leak in find_leaks(text, visible=visible)]


def iter_source_files():
    for path in sorted(Path(".").rglob("*")):
        if not path.is_file() or path.suffix.lower() not in SCAN_SUFFIXES:
            continue
        posix = path.as_posix()
        if any(skip in posix for skip in SKIP_DIRS):
            continue
        # The denylist itself obviously contains the terms; never scan it.
        if path.name.startswith("privacy-denylist"):
            continue
        yield path


def main() -> int:
    problems: list[str] = []

    if not has_private_denylist():
        print(
            "warning: no private denylist configured; only generic patterns "
            "and the data allow-list are enforced. Add privacy-denylist.txt "
            "locally or set the PRIVACY_DENYLIST secret in CI.",
            file=sys.stderr,
        )

    for name in TEXT_TARGETS:
        path = Path(name)
        if path.exists():
            problems += scan(name, path.read_text(encoding="utf-8"))

    for path in SVG_TARGETS:
        problems += scan(path.name, visible_text(path.read_text(encoding="utf-8")), visible=True)

    if DATA_TARGET.exists():
        data = json.loads(DATA_TARGET.read_text(encoding="utf-8"))
        user = data.get("user") or {}
        extra = sorted(set(user) - ALLOWED_USER_FIELDS)
        if extra:
            problems.append(f"data.json: user object still has {extra}")
        # Repo descriptions are dropped by the sanitizer, so the whole snapshot
        # should be clean of private needles.
        problems += scan("data.json", json.dumps(data))
        for repo in data.get("repos") or []:
            owner = repo.get("owner") or {}
            if owner.get("email"):
                problems.append(f"data.json: repo {repo.get('name')} exposes an owner email")

    # Belt and braces: every shipped text file, so a stray note or script
    # cannot smuggle a private detail into the repository.
    for path in iter_source_files():
        problems += scan(path.as_posix(), path.read_text(encoding="utf-8", errors="ignore"))

    if problems:
        # De-duplicate while keeping order; reports are already redacted.
        unique = list(dict.fromkeys(problems))
        print("Privacy check failed:", file=sys.stderr)
        for problem in unique:
            print(f"  - {problem}", file=sys.stderr)
        return 1

    print(f"Privacy check passed ({len(SVG_TARGETS)} SVGs, {len(TEXT_TARGETS)} pages).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
