"""Private denylist loader shared by the builder and the privacy gate.

The list of terms that must never be published does **not** live in this
repository. Locally it is read from `privacy-denylist.txt` (git-ignored); in
CI it comes from the `PRIVACY_DENYLIST` Actions secret. This module only
contains generic patterns that are safe to disclose.

Entry syntax (one per line):

    name              matches anywhere in a shipped text file
    text:5.39         matches only in *visible* rendered text

The `text:` prefix exists for numeric fragments such as coordinates, which
would otherwise collide with SVG path data and icon geometry.

Leak reports are redacted as "private term #N" so a failing CI log can never
print the very term it is protecting.
"""
from __future__ import annotations

import os
import re
from functools import lru_cache
from pathlib import Path

DENYLIST_FILE = Path("privacy-denylist.txt")
ENV_VAR = "PRIVACY_DENYLIST"
VISIBLE_ONLY_PREFIX = "text:"

# Shapes that are safe to describe publicly. These catch generic leaks even
# when the private denylist is not configured (for example on a fork PR).
# The scheme is assembled at runtime so this module never matches itself.
MAILTO_SCHEME = "mail" + "to:"
GENERIC_PATTERNS = (
    (re.compile(re.escape(MAILTO_SCHEME), re.IGNORECASE), "mailto link"),
    (re.compile(r"linkedin\.com/in", re.IGNORECASE), "LinkedIn profile"),
    (
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "email address",
    ),
)


def _split(raw: str) -> list[tuple[str, bool]]:
    """Parse the denylist into ``(term, visible_only)`` pairs.

    Comment lines and fragments shorter than three characters are ignored: a
    two-letter token would match nearly every file and make the gate useless.
    """
    entries: list[tuple[str, bool]] = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        for item in re.split(r"[,\t]", line):
            item = item.strip()
            if not item:
                continue
            visible_only = item.lower().startswith(VISIBLE_ONLY_PREFIX)
            if visible_only:
                item = item[len(VISIBLE_ONLY_PREFIX) :].strip()
            term = item.lower()
            if len(term) >= 3:
                entries.append((term, visible_only))
    return entries


@lru_cache(maxsize=1)
def _entries() -> tuple[tuple[str, bool], ...]:
    values: list[tuple[str, bool]] = []
    if DENYLIST_FILE.exists():
        values += _split(DENYLIST_FILE.read_text(encoding="utf-8"))
    values += _split(os.environ.get(ENV_VAR, ""))

    seen: set[str] = set()
    unique: list[tuple[str, bool]] = []
    for term, visible_only in values:
        if term not in seen:
            seen.add(term)
            unique.append((term, visible_only))
    return tuple(unique)


def find_leaks(text: str, *, visible: bool = False) -> list[str]:
    """Return redacted descriptions of leaks found in *text*.

    ``visible=True`` scans rendered text only (SVG text nodes, page copy) and
    also applies the ``text:``-prefixed terms. ``visible=False`` scans a whole
    source file and skips terms that are known to collide with markup numbers.
    """
    lowered = text.lower()
    leaks: list[str] = []
    for index, (term, visible_only) in enumerate(_entries(), 1):
        if visible_only and not visible:
            continue
        if term in lowered:
            leaks.append(f"private term #{index}")
    leaks += [
        f"generic {label}"
        for pattern, label in GENERIC_PATTERNS
        if pattern.search(text)
    ]
    return leaks


def has_private_denylist() -> bool:
    return bool(_entries())
