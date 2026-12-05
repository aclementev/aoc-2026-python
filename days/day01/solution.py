"""https://adventofcode.com/2026/day/1"""

import math
import operator
from collections import Counter


def part1(text: str) -> int:
    c = Counter(text.strip().splitlines())
    return math.prod(int(key) for key, _ in c.most_common(3))


def part2(text: str) -> int:
    c = Counter(text.strip().splitlines())
    least_common = list(sorted(c.items(), key=operator.itemgetter(1)))
    return math.prod(int(key) for key, _ in least_common[:3])


if __name__ == "__main__":
    from aoc.runner import main

    main()
