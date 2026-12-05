# Advent of Code 2026 (Python)

Solutions to [Advent of Code 2026](https://adventofcode.com/2026), managed with
[uv](https://docs.astral.sh/uv/).

## Layout

```
packages/aoc        shared helpers you import from any day (`from aoc.grid import ...`)
packages/aoc-cli    the `aoc` command
days/dayNN/
  solution.py       part1(text) and part2(text)
  answers.toml      expected results; drives the tests
  samples/N.txt     example inputs from the puzzle page
  input.txt         your input (gitignored)
conftest.py         turns every answers.toml into tests
```

The root is a uv workspace whose members are the two packages. Days are plain
folders, not packages: they share the workspace's single `.venv`, so a day that
needs an extra library just gets it with `uv add` at the root.

## Setup

```sh
uv sync
uv run aoc login     # paste the `session` cookie; stored in the macOS keychain
```

The keychain item (service `aoc-cli`, account `session`) is the same one the
Rust CLI uses, so logging in with either works for both, and `logout` removes it
for both. `AOC_SESSION` overrides the keychain. Set `AOC_USER_AGENT` to a repo URL or
contact, as AoC asks of automated tools.

## Daily flow

```sh
uv run aoc new                  # today's day, or `aoc new 7`
```

This creates `days/dayNN/`, downloads the input, saves every example block as
`samples/N.txt` and lists them in `answers.toml`. Fill in the expected values
from the puzzle text:

```toml
[part1.samples]
1 = 1
2 = 5
```

Each entry becomes a test. Then iterate:

```sh
uv run pytest days/day07        # sample tests (unimplemented parts are skipped)
uv run aoc run                  # inside days/day07: both parts on the input, timed
uv run aoc run -s 2 -p 1        # part 1 on samples/2.txt
uv run aoc submit 1             # runs part 1, asks, submits, records the verdict
```

A correct `submit` writes `answer` into `answers.toml`, which turns into a
regression test on your real input, and fetches part 2's new examples. Wrong
answers are recorded too, and "too high"/"too low" responses become bounds, so
`submit` refuses a guess that's already known to be wrong.

Commands that take a day default to the `days/dayNN` you're in, then to today.

## Neovim

`.nvim.lua` (loaded via `exrc`; `:trust` it once) maps these for the day of the
current buffer, each running in a floating terminal (`q` closes it):

| keys               | does                    |
| ------------------ | ----------------------- |
| `<LocalLeader>ar`  | run on the input        |
| `<LocalLeader>as`  | run on a sample (asks)  |
| `<LocalLeader>at`  | test the day            |
| `<LocalLeader>aw`  | watch the day's tests   |
| `<LocalLeader>af`  | fetch input and samples |
| `<LocalLeader>ao`  | open the puzzle         |
| `<LocalLeader>a1`  | submit part 1           |
| `<LocalLeader>a2`  | submit part 2           |

## Checks

```sh
uv run ruff check && uv run ruff format --check
uv run ty check
uv run pytest
```
