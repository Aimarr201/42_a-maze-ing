"""The "42" pattern: fully closed cells drawn in the middle of the maze."""

from collections import deque

from .maze import DIRS, Coord

# "X" = closed cell that belongs to the pattern, "." = normal cell.
# The digits are 3 cells wide, with one free column between them.
DIGIT_4 = ("X.X", "X.X", "XXX", "..X", "..X")
DIGIT_2 = ("XXX", "..X", "XXX", "X..", "XXX")
PATTERN_ROWS = tuple(f"{a}.{b}" for a, b in zip(DIGIT_4, DIGIT_2))
PATTERN_WIDTH = len(PATTERN_ROWS[0])  # 7
PATTERN_HEIGHT = len(PATTERN_ROWS)  # 5


def pattern_42_cells(width: int, height: int) -> set[Coord] | None:
    """Return the cells of the "42" centred in the maze.

    The free column between the 4 and the 2 is placed on the central cell
    (width // 2, height // 2), so the centre of the maze is never closed.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.

    Returns:
        The set of pattern cells, or None if the maze is too small.
    """
    origin_x = width // 2 - PATTERN_WIDTH // 2
    origin_y = height // 2 - PATTERN_HEIGHT // 2
    fits = (
        origin_x >= 0
        and origin_y >= 0
        and origin_x + PATTERN_WIDTH <= width
        and origin_y + PATTERN_HEIGHT <= height
    )
    if not fits:
        return None
    cells: set[Coord] = set()
    for row_index, row in enumerate(PATTERN_ROWS):
        for col_index, char in enumerate(row):
            if char == "X":
                cells.add((origin_x + col_index, origin_y + row_index))
    return cells
