"""Creating a day's folder and keeping its data files in sync with the site."""

from pathlib import Path

from aoc.data import day_dir
from aoc_cli import answers

SOLUTION_TEMPLATE = '''\
"""https://adventofcode.com/2026/day/{day}"""


def part1(text: str) -> int:
    raise NotImplementedError


def part2(text: str) -> int:
    raise NotImplementedError


if __name__ == "__main__":
    from aoc.runner import main

    main()
'''


def create_day(day: int) -> Path:
    """Refuses an existing folder so a stray `new` never clobbers a solution."""
    path = day_dir(day)
    if (path / "solution.py").exists():
        raise FileExistsError(f"{path / 'solution.py'} already exists")
    (path / "samples").mkdir(parents=True, exist_ok=True)
    (path / "solution.py").write_text(SOLUTION_TEMPLATE.format(day=day))
    answers_path = path / "answers.toml"
    if not answers_path.exists():
        answers_path.write_text(answers.SKELETON)
    return path


def sync_samples(day: int, blocks: list[tuple[int, str]]) -> list[tuple[int, int, bool]]:
    """Writes each example block to `samples/N.txt`, reusing identical files.

    Puzzles often repeat a part 1 example in part 2, so a block that already
    exists keeps its number instead of becoming a duplicate. Existing files
    are never rewritten: you may have fixed one by hand.

    Returns `(part, n, is_new)` per block, in page order.
    """
    samples_dir = day_dir(day) / "samples"
    samples_dir.mkdir(parents=True, exist_ok=True)
    existing = {p.read_text(): int(p.stem) for p in samples_dir.glob("*.txt") if p.stem.isdigit()}
    next_n = max(existing.values(), default=0) + 1

    result = []
    for part, text in blocks:
        if text in existing:
            result.append((part, existing[text], False))
            continue
        (samples_dir / f"{next_n}.txt").write_text(text)
        existing[text] = next_n
        result.append((part, next_n, True))
        next_n += 1
    return result
