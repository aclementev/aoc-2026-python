"""https://adventofcode.com/2026/day/4"""

import itertools
from collections import deque

COLORS = "roygbv"


def check_barcode(candidate: str, target: str) -> bool:
    return all(c_target == "?" or c_cand == c_target for c_cand, c_target in zip(candidate, target))


def minimum_instructions_bfs(barcode: str) -> int:
    """Check if the barcode can be built by repeating a set of colors (last iteration may be terminated early)"""

    candidates: deque[str] = deque()
    candidates.append(barcode[0])

    while candidates:
        prefix = candidates.popleft()
        idx = prefix.find("?")
        if idx != -1:
            for color in COLORS:
                new_prefix = prefix[:idx] + color + prefix[idx + 1 :]
                candidates.append(new_prefix)
        else:
            n, rem = divmod(len(barcode), len(prefix))
            if check_barcode(prefix * n + prefix[:rem], barcode):
                return len(prefix)
            else:
                # Continue exploring longer prefixes
                # NOTE: We shoud never trigger the index out of bounds read since
                # at the end the worst case is where prefix = barcode
                candidates.append(prefix + barcode[len(prefix)])
    assert False, "unreachable"


def minimum_instructions_groups(barcode: str) -> int:
    """Check if the barcode can be built by repeating a set of colors (last iteration may be terminated early)
    For this we can split the barcode in to `length` sized groups (1st element of each group, 2nd, etc.) and
    see if the elements of that group are all compatible (either the same color or a '?')
    """

    for length in range(1, len(barcode)):
        if all(
            (group_chars := set(barcode[i::length]))
            and (len(group_chars) == 1 or len(group_chars) == 2 and "?" in group_chars)
            for i in range(length)
        ):
            return length
    return len(barcode)


def part1(text: str) -> int:
    barcodes = [line.strip() for line in text.strip().splitlines()]
    return sum(minimum_instructions_groups(barcode) for barcode in barcodes)


def part2(text: str) -> int:
    barcode = "".join([line.strip() for line in text.strip().splitlines()])
    return minimum_instructions_groups(barcode)


if __name__ == "__main__":
    from aoc.runner import main

    main()
