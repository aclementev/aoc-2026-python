"""https://adventofcode.com/2026/day/3"""


def count_squares(grid: list[list[bool]]) -> int:
    """Go through the grid looking for top left corners, when we find one,
    check the same row for top right corner, and then the rest
    """
    n_rows = len(grid)
    n_cols = len(grid[0])

    squares = 0
    for j in range(n_rows):
        for i in range(n_cols):
            if grid[j][i]:
                # Found a potential top left corner, check to see if we find the rest of the corners
                for top_right_i in range(i + 1, n_cols):
                    size = top_right_i - i
                    bot_j = j + size
                    if (
                        grid[j][top_right_i]
                        and bot_j < n_rows
                        and grid[bot_j][i]
                        and grid[bot_j][top_right_i]
                    ):
                        squares += 1
    return squares


def count_squares_rotated(grid: list[list[bool]]) -> int:
    """Go through the grid looking for top left corners, when we find one,
    check all the cells to the right and below for a (potentially rotated) top
    right corner, and then check perpendicularly for the other two
    """
    n_rows = len(grid)
    n_cols = len(grid[0])

    squares = 0
    for j in range(n_rows):
        for i in range(n_cols):
            if grid[j][i]:
                # Found a potential top left corner, explore the right and bottom for
                # potentially rotated top right corner
                for top_right_j in range(j, n_rows):
                    for top_right_i in range(i + 1, n_cols):
                        if grid[top_right_j][top_right_i]:
                            # Found a top right corner, check perpendicularly for the other
                            # two corners
                            top_right_vector = (top_right_i - i, top_right_j - j)
                            normal_vector = (-top_right_vector[1], top_right_vector[0])
                            bot_left_corner = (i + normal_vector[0], j + normal_vector[1])
                            bot_right_corner = (
                                top_right_i + normal_vector[0],
                                top_right_j + normal_vector[1],
                            )
                            if (
                                0 <= bot_left_corner[0] < n_cols
                                and 0 <= bot_left_corner[1] < n_rows
                                and grid[bot_left_corner[1]][bot_left_corner[0]]
                                and 0 <= bot_right_corner[0] < n_cols
                                and 0 <= bot_right_corner[1] < n_rows
                                and grid[bot_right_corner[1]][bot_right_corner[0]]
                            ):
                                squares += 1
    return squares


def part1(text: str) -> int:
    grid = [[c == "#" for c in line.strip()] for line in text.strip().splitlines()]
    return count_squares(grid)


def part2(text: str) -> int:
    grid = [[c == "#" for c in line.strip()] for line in text.strip().splitlines()]
    return count_squares_rotated(grid)


if __name__ == "__main__":
    from aoc.runner import main

    main()
