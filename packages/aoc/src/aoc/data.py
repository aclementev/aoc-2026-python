"""Locating and reading each day's files."""

import re
from pathlib import Path

# The workspace installs this package in editable mode, so __file__ is the
# source file and the repo root is a fixed number of levels up. That keeps
# lookups independent of the current directory.
ROOT = Path(__file__).resolve().parents[4]
DAYS = ROOT / "days"

_DAY_DIR = re.compile(r"day(\d{2})")


def day_dir(day: int) -> Path:
    return DAYS / f"day{day:02}"


def day_from_path(path: str | Path) -> int | None:
    """The day a path belongs to, if it's inside some `days/dayNN/`."""
    for part in reversed(Path(path).resolve().parts):
        if m := _DAY_DIR.fullmatch(part):
            return int(m[1])
    return None


def _read(day: int, path: Path) -> str:
    try:
        return path.read_text()
    except FileNotFoundError:
        raise FileNotFoundError(
            f"{path.relative_to(ROOT)} is missing (try `uv run aoc fetch {day}`)"
        ) from None


def read_input(day: int) -> str:
    return _read(day, day_dir(day) / "input.txt")


def read_sample(day: int, n: int = 1) -> str:
    return _read(day, day_dir(day) / "samples" / f"{n}.txt")
