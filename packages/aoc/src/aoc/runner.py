"""Loading a day's solution module and running its parts."""

import argparse
import importlib
import sys
from collections.abc import Iterable
from time import perf_counter
from types import ModuleType

from aoc.data import ROOT, day_from_path, read_input, read_sample

type Answer = int | str


def load_solution(day: int) -> ModuleType:
    # Imported by dotted name (rather than from a file path) so the CLI, the
    # test collector and hand-written tests all share one module object.
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    return importlib.import_module(f"days.day{day:02}.solution")


def solve(module: ModuleType, part: int, text: str) -> Answer:
    return getattr(module, f"part{part}")(text)


def format_duration(seconds: float) -> str:
    if seconds < 1e-3:
        return f"{seconds * 1e6:.0f}µs"
    if seconds < 1:
        return f"{seconds * 1e3:.2f}ms"
    return f"{seconds:.2f}s"


def run(
    day: int,
    *,
    sample: int | None = None,
    parts: Iterable[int] = (1, 2),
    module: ModuleType | None = None,
) -> dict[int, Answer]:
    """Prints each part's answer with its timing; returns the answers it got."""
    module = module or load_solution(day)
    text = read_sample(day, sample) if sample else read_input(day)
    source = f"sample {sample}" if sample else "input"
    print(f"day {day} · {source}")

    answers: dict[int, Answer] = {}
    for part in parts:
        start = perf_counter()
        try:
            answer = solve(module, part, text)
        except NotImplementedError:
            print(f"  part {part}: not implemented")
            continue
        elapsed = perf_counter() - start
        print(f"  part {part}: {answer}  ({format_duration(elapsed)})")
        answers[part] = answer
    return answers


def main() -> None:
    """Entry point for `python days/dayNN/solution.py [--sample N] [--part P]`."""
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--sample", "-s", type=int, help="run on samples/N.txt instead of the input"
    )
    parser.add_argument("--part", "-p", type=int, choices=(1, 2), help="run only this part")
    args = parser.parse_args()

    day = day_from_path(sys.argv[0])
    if day is None:
        sys.exit(f"{sys.argv[0]} is not inside days/dayNN/")
    # The script is already loaded as __main__; reuse it instead of importing a second copy.
    run(
        day,
        sample=args.sample,
        parts=(args.part,) if args.part else (1, 2),
        module=sys.modules["__main__"],
    )
