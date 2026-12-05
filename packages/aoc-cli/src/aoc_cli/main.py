"""`uv run aoc …`: login, new, fetch, open, run, submit."""

import argparse
import sys
import webbrowser
from pathlib import Path
from textwrap import indent

from aoc import runner
from aoc.data import ROOT, day_dir
from aoc_cli import answers, puzzle, scaffold, token
from aoc_cli.client import Client
from aoc_cli.puzzle import YEAR, AocError


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def fetch(day: int, *, force: bool) -> None:
    puzzle.ensure_unlocked(day)
    client = Client(token.get())
    input_path = day_dir(day) / "input.txt"
    input_path.parent.mkdir(parents=True, exist_ok=True)
    if input_path.exists() and not force:
        print(f"{rel(input_path)} already exists (use --force to re-download)")
    else:
        input_path.write_text(client.input(day))
        print(f"wrote {rel(input_path)}")
    fetch_samples(client, day)


def fetch_samples(client: Client, day: int) -> None:
    synced = scaffold.sync_samples(day, puzzle.example_blocks(client.page(day)))
    answers_path = day_dir(day) / "answers.toml"
    for part in (1, 2):
        numbers = list(dict.fromkeys(n for p, n, _ in synced if p == part))
        if numbers and answers.add_placeholders(answers_path, part, numbers):
            print(
                f"listed part {part} samples {numbers} in {rel(answers_path)}: fill in expected values"
            )
    for part, n, is_new in synced:
        if is_new:
            sample = day_dir(day) / "samples" / f"{n}.txt"
            print(f"\nnew {rel(sample)} (part {part}), check it's an input:")
            print(indent(sample.read_text().rstrip("\n"), "  "))


def submit(day: int, part: int, answer: str | None, *, yes: bool) -> None:
    answers_path = day_dir(day) / "answers.toml"
    doc = answers.load(answers_path)
    if (done := answers.accepted(doc, part)) is not None:
        raise AocError(f"day {day} part {part} is already solved: {done}")
    if answer is None:
        result = runner.run(day, parts=(part,))
        if part not in result:
            raise AocError(f"part {part} is not implemented")
        answer = str(result[part])
    if reason := answers.known_wrong(doc, part, answer):
        raise AocError(f"not submitting: {reason}")
    prompt = f"Submit {answer!r} for day {day} part {part}? [y/N] "
    if not yes and input(prompt).strip().lower() != "y":
        print("not submitted")
        return

    puzzle.ensure_unlocked(day)
    client = Client(token.get())
    message = puzzle.article_text(client.submit(day, part, answer))
    print(message)
    if "That's the right answer" in message:
        answers.record_accepted(doc, part, answer)
        answers.save(answers_path, doc)
        print(f"recorded in {rel(answers_path)}")
        if part == 1:
            # Part 2's text, and its examples, only appear once part 1 is solved.
            fetch_samples(client, day)
    elif "That's not the right answer" in message:
        hint = "too_high" if "too high" in message else "too_low" if "too low" in message else None
        answers.record_rejected(doc, part, answer, hint)
        answers.save(answers_path, doc)
    # Anything else (rate limit, wrong level) says nothing about the answer itself.


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="aoc", description=f"Advent of Code {YEAR} helper")
    sub = parser.add_subparsers(dest="cmd", required=True)
    day_help = "defaults to the days/dayNN you're in, else today's puzzle"

    sub.add_parser("login", help="store your session cookie in the macOS keychain")
    sub.add_parser("logout", help="remove the stored session cookie")

    p = sub.add_parser("new", help="create days/dayNN, then fetch its input and samples")
    p.add_argument("day", type=int, nargs="?", help=day_help)
    p.add_argument("--no-fetch", action="store_true", help="don't touch the network")

    p = sub.add_parser("fetch", help="download the input and any new example blocks")
    p.add_argument("day", type=int, nargs="?", help=day_help)
    p.add_argument("--force", action="store_true", help="re-download input.txt")

    p = sub.add_parser("open", help="open the puzzle in the browser")
    p.add_argument("day", type=int, nargs="?", help=day_help)

    p = sub.add_parser("run", help="run a day's solution with timings")
    p.add_argument("day", type=int, nargs="?", help=day_help)
    p.add_argument("--sample", "-s", type=int, help="use samples/N.txt instead of the input")
    p.add_argument("--part", "-p", type=int, choices=(1, 2), help="run only this part")

    p = sub.add_parser("submit", help="submit an answer and record the verdict")
    p.add_argument("part", type=int, choices=(1, 2))
    p.add_argument("answer", nargs="?", help="defaults to running the solution on the input")
    p.add_argument("--day", "-d", type=int, help=day_help)
    p.add_argument("--yes", "-y", action="store_true", help="skip the confirmation prompt")

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)
    try:
        match args.cmd:
            case "login":
                token.store()
            case "logout":
                token.delete()
            case "new":
                day = puzzle.resolve_day(args.day)
                path = scaffold.create_day(day)
                print(f"created {rel(path)}")
                if not args.no_fetch:
                    fetch(day, force=False)
            case "fetch":
                fetch(puzzle.resolve_day(args.day), force=args.force)
            case "open":
                webbrowser.open(
                    f"https://adventofcode.com/{YEAR}/day/{puzzle.resolve_day(args.day)}"
                )
            case "run":
                parts = (args.part,) if args.part else (1, 2)
                runner.run(puzzle.resolve_day(args.day), sample=args.sample, parts=parts)
            case "submit":
                submit(puzzle.resolve_day(args.day), args.part, args.answer, yes=args.yes)
    except (AocError, FileNotFoundError, FileExistsError) as e:
        sys.exit(f"error: {e}")
    except KeyboardInterrupt:
        sys.exit(130)
