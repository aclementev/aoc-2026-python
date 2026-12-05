"""Calendar rules and scraping the bits we need out of puzzle pages."""

import html
import re
from datetime import UTC, datetime, timedelta
from pathlib import Path

from aoc.data import day_from_path

YEAR = 2026

# Puzzles unlock at midnight US Eastern, and December is always EST, so a
# fixed UTC-5 is exact without a tz database.
_AOC_OFFSET = timedelta(hours=-5)


class AocError(Exception):
    """An expected failure, shown to the user without a traceback."""


def resolve_day(day: int | None) -> int:
    """An explicit day, else the `days/dayNN` we're in, else today's puzzle."""
    if day is None:
        day = day_from_path(Path.cwd())
    if day is None:
        today = datetime.now(UTC) + _AOC_OFFSET
        if (today.year, today.month) != (YEAR, 12):
            raise AocError(f"not December {YEAR} in AoC time and not in a day folder; pass a day")
        day = today.day
    if not 1 <= day <= 25:
        raise AocError(f"day must be between 1 and 25, got {day}")
    return day


def ensure_unlocked(day: int) -> None:
    """AoC asks tools not to hit endpoints before the puzzle is out."""
    unlock = datetime(YEAR, 12, day, tzinfo=UTC) - _AOC_OFFSET
    remaining = unlock - datetime.now(UTC)
    if remaining > timedelta(0):
        secs = int(remaining.total_seconds())
        raise AocError(
            f"day {day} unlocks in {secs // 3600}h {secs // 60 % 60:02}m {secs % 60:02}s"
        )


def _strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def example_blocks(page: str) -> list[tuple[int, str]]:
    """Every `<pre><code>` block on the page, tagged with the part it's under.

    Most are example inputs, but some are output or diagrams, so the caller
    shows new ones for a quick check.
    """
    split = page.find('id="part2"')
    blocks = []
    for m in re.finditer(r"<pre><code>(.*?)</code></pre>", page, re.DOTALL):
        part = 2 if split != -1 and m.start() > split else 1
        blocks.append((part, _strip_tags(m[1])))
    return blocks


def article_text(page: str) -> str:
    """The message in the `<article>` of a response page, as plain text."""
    m = re.search(r"<article>(.*?)</article>", page, re.DOTALL)
    text = _strip_tags(m[1] if m else page)
    return re.sub(r"\s+", " ", text).strip()
