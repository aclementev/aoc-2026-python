"""https://adventofcode.com/2026/day/2"""

from collections import Counter

PATTERN = "roygbv"
N = len(PATTERN)


def distance(a: int, b: int) -> int:
    """Return the distance in PATTERN between indices a -> b, where a -> a is a full lap"""
    return ((N + b - a - 1) % N) + 1


def part1(text: str) -> int:
    total = 0
    cur = 0
    for c in text.strip():
        idx = PATTERN.index(c)
        assert idx is not None
        total += distance(cur, idx)
        cur = idx

    return total


def part2(text: str) -> int:
    OPTIMUM_PATTERN = PATTERN[0] + PATTERN[:0:-1]
    freqs = Counter(text.strip())
    total = 0
    cur = 0
    for target in OPTIMUM_PATTERN:
        if target not in freqs:
            continue

        idx = PATTERN.index(target)
        assert idx is not None
        count = freqs[target]
        total += distance(cur, idx) + (count - 1) * N
        cur = idx

    return total


if __name__ == "__main__":
    from aoc.runner import main

    main()
